import csv
import logging
import os
from datetime import datetime, date, timedelta
from io import BytesIO

from sqlalchemy import func, extract, desc

from app.database.models import (
    Medicine, Supplier, Customer, Sale, SaleItem,
    Purchase, PurchaseItem
)
from app.database.connection import DatabaseManager
from app.utils.helpers import format_currency

logger = logging.getLogger(__name__)


class ReportController:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def get_dashboard_stats(self) -> dict:
        session = self.db.get_session()
        try:
            today = date.today()
            now = datetime.now()

            today_sales = session.query(
                func.coalesce(func.sum(Sale.total_amount), 0)
            ).filter(
                func.date(Sale.sale_date) == today,
                Sale.status.in_(["Completed", "Partial"])
            ).scalar() or 0

            monthly_sales = session.query(
                func.coalesce(func.sum(Sale.total_amount), 0)
            ).filter(
                extract("month", Sale.sale_date) == now.month,
                extract("year", Sale.sale_date) == now.year,
                Sale.status.in_(["Completed", "Partial"])
            ).scalar() or 0

            total_medicines = session.query(func.count(Medicine.medicine_id)).scalar() or 0
            low_stock = session.query(func.count(Medicine.medicine_id)).filter(
                Medicine.quantity <= Medicine.min_stock_level,
                Medicine.quantity > 0
            ).scalar() or 0

            out_of_stock = session.query(func.count(Medicine.medicine_id)).filter(
                Medicine.quantity == 0
            ).scalar() or 0

            expired = session.query(func.count(Medicine.medicine_id)).filter(
                Medicine.expiry_date < today
            ).scalar() or 0

            expiring_soon = session.query(func.count(Medicine.medicine_id)).filter(
                Medicine.expiry_date.between(today + timedelta(days=1), today + timedelta(days=30))
            ).scalar() or 0

            total_suppliers = session.query(func.count(Supplier.supplier_id)).scalar() or 0
            total_customers = session.query(func.count(Customer.customer_id)).scalar() or 0

            today_transactions = session.query(func.count(Sale.sale_id)).filter(
                func.date(Sale.sale_date) == today,
                Sale.status.in_(["Completed", "Partial"])
            ).scalar() or 0

            today_profit = session.query(
                func.coalesce(func.sum(SaleItem.total_price - (SaleItem.quantity * Medicine.purchase_price)), 0)
            ).join(
                Medicine, Medicine.medicine_id == SaleItem.medicine_id
            ).join(
                Sale, Sale.sale_id == SaleItem.sale_id
            ).filter(
                func.date(Sale.sale_date) == today,
                Sale.status.in_(["Completed", "Partial"])
            ).scalar() or 0

            sales_chart_data = self._get_sales_chart_data(session)
            category_distribution = self._get_category_distribution(session)
            top_selling = self._get_top_selling_data(session)

            return {
                "today_sales": float(today_sales),
                "monthly_sales": float(monthly_sales),
                "total_medicines": total_medicines,
                "low_stock": low_stock,
                "out_of_stock": out_of_stock,
                "expired": expired,
                "expiring_soon": expiring_soon,
                "total_suppliers": total_suppliers,
                "total_customers": total_customers,
                "today_transactions": today_transactions,
                "today_profit": float(today_profit),
                "sales_chart_data": sales_chart_data,
                "category_distribution": category_distribution,
                "top_selling": top_selling
            }
        except Exception as e:
            logger.error(f"Get dashboard stats error: {e}")
            return {}
        finally:
            self.db.close_session(session)

    def _get_sales_chart_data(self, session):
        now = datetime.now()
        dates = []
        amounts = []
        for i in range(7):
            day = now - timedelta(days=i)
            result = session.query(
                func.coalesce(func.sum(Sale.total_amount), 0)
            ).filter(
                func.date(Sale.sale_date) == day.date(),
                Sale.status.in_(["Completed", "Partial"])
            ).scalar() or 0
            dates.append(day.strftime("%a"))
            amounts.append(float(result))
        dates.reverse()
        amounts.reverse()
        return {"dates": dates, "amounts": amounts}

    def _get_category_distribution(self, session):
        results = session.query(
            Medicine.category,
            func.count(Medicine.medicine_id)
        ).filter(
            Medicine.category.isnot(None),
            Medicine.category != ""
        ).group_by(Medicine.category).order_by(desc(func.count(Medicine.medicine_id))).all()
        return [{"name": r[0], "count": r[1]} for r in results]

    def _get_top_selling_data(self, session):
        results = session.query(
            Medicine.name,
            func.coalesce(func.sum(SaleItem.quantity), 0).label("total_qty")
        ).join(
            SaleItem, SaleItem.medicine_id == Medicine.medicine_id
        ).join(
            Sale, Sale.sale_id == SaleItem.sale_id
        ).filter(
            Sale.status.in_(["Completed", "Partial"])
        ).group_by(Medicine.name).order_by(desc("total_qty")).limit(10).all()
        return [{"name": r[0], "quantity": r[1]} for r in results]

    def generate_sales_report(self, report_type: str = "daily", export_format: str = "pdf") -> str:
        session = self.db.get_session()
        try:
            now = datetime.now()
            if report_type == "daily":
                start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
                end_date = now
                title = f"Daily Sales Report - {now.strftime('%Y-%m-%d')}"
            elif report_type == "weekly":
                start_date = now - timedelta(days=now.weekday())
                start_date = start_date.replace(hour=0, minute=0, second=0, microsecond=0)
                end_date = now
                title = f"Weekly Sales Report - {start_date.strftime('%Y-%m-%d')} to {now.strftime('%Y-%m-%d')}"
            elif report_type == "monthly":
                start_date = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
                end_date = now
                title = f"Monthly Sales Report - {now.strftime('%Y-%m')}"
            elif report_type == "yearly":
                start_date = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
                end_date = now
                title = f"Yearly Sales Report - {now.strftime('%Y')}"
            else:
                start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
                end_date = now
                title = "Sales Report"

            sales = session.query(Sale).filter(
                Sale.sale_date.between(start_date, end_date),
                Sale.status.in_(["Completed", "Partial"])
            ).order_by(Sale.sale_date.desc()).all()

            columns = [
                "Invoice #", "Date", "Customer", "Items", "Subtotal",
                "Discount", "Tax", "Total", "Paid", "Change", "Status"
            ]
            data = []
            for sale in sales:
                customer_name = ""
                if sale.customer_id:
                    customer = session.query(Customer).filter(Customer.customer_id == sale.customer_id).first()
                    if customer:
                        customer_name = customer.name

                data.append([
                    sale.invoice_number,
                    sale.sale_date.strftime("%Y-%m-%d %H:%M"),
                    customer_name,
                    len(sale.items) if sale.items else 0,
                    format_currency(sale.subtotal),
                    format_currency(sale.discount_amount),
                    format_currency(sale.tax_amount),
                    format_currency(sale.total_amount),
                    format_currency(sale.amount_paid),
                    format_currency(sale.change_amount),
                    sale.status
                ])

            filename = f"sales_report_{now.strftime('%Y%m%d_%H%M%S')}"
            return self._export(title, columns, data, filename, export_format)
        except Exception as e:
            logger.error(f"Generate sales report error: {e}")
            return ""
        finally:
            self.db.close_session(session)

    def generate_inventory_report(self) -> str:
        session = self.db.get_session()
        try:
            medicines = session.query(Medicine).order_by(Medicine.name).all()
            columns = [
                "Name", "Generic Name", "Brand", "Category", "Barcode",
                "Batch #", "Quantity", "Min Stock", "Sale Price",
                "Stock Value", "Expiry Date", "Status"
            ]
            data = []
            today = date.today()
            for m in medicines:
                if m.expiry_date and m.expiry_date < today:
                    status = "Expired"
                elif m.quantity == 0:
                    status = "Out of Stock"
                elif m.quantity <= m.min_stock_level:
                    status = "Low Stock"
                else:
                    status = "In Stock"

                data.append([
                    m.name, m.generic_name or "", m.brand or "", m.category or "",
                    m.barcode or "", m.batch_number or "", m.quantity, m.min_stock_level,
                    format_currency(m.sale_price),
                    format_currency(m.quantity * (m.purchase_price or 0)),
                    m.expiry_date.strftime("%Y-%m-%d") if m.expiry_date else "N/A",
                    status
                ])

            filename = f"inventory_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            return self._export("Inventory Report", columns, data, filename, "csv")
        except Exception as e:
            logger.error(f"Generate inventory report error: {e}")
            return ""
        finally:
            self.db.close_session(session)

    def generate_low_stock_report(self) -> str:
        session = self.db.get_session()
        try:
            medicines = session.query(Medicine).filter(
                Medicine.quantity <= Medicine.min_stock_level
            ).order_by(Medicine.quantity).all()

            columns = ["Name", "Brand", "Category", "Quantity", "Min Stock Level", "Status"]
            data = []
            for m in medicines:
                status = "Out of Stock" if m.quantity == 0 else "Low Stock"
                data.append([
                    m.name, m.brand or "", m.category or "",
                    m.quantity, m.min_stock_level, status
                ])

            filename = f"low_stock_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            return self._export("Low Stock Report", columns, data, filename, "csv")
        except Exception as e:
            logger.error(f"Generate low stock report error: {e}")
            return ""
        finally:
            self.db.close_session(session)

    def generate_expiry_report(self) -> str:
        session = self.db.get_session()
        try:
            today = date.today()
            three_months = today + timedelta(days=90)

            medicines = session.query(Medicine).filter(
                Medicine.expiry_date <= three_months
            ).order_by(Medicine.expiry_date).all()

            columns = ["Name", "Brand", "Batch #", "Quantity", "Expiry Date", "Days Remaining"]
            data = []
            today_dt = date.today()
            for m in medicines:
                if m.expiry_date:
                    days_remaining = (m.expiry_date - today_dt).days
                    data.append([
                        m.name, m.brand or "", m.batch_number or "",
                        m.quantity, m.expiry_date.strftime("%Y-%m-%d"), days_remaining
                    ])

            filename = f"expiry_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            return self._export("Expiry Report", columns, data, filename, "csv")
        except Exception as e:
            logger.error(f"Generate expiry report error: {e}")
            return ""
        finally:
            self.db.close_session(session)

    def generate_financial_report(self, start_date, end_date) -> str:
        session = self.db.get_session()
        try:
            sales = session.query(Sale).filter(
                Sale.sale_date.between(start_date, end_date),
                Sale.status.in_(["Completed", "Partial"])
            ).all()

            purchases = session.query(Purchase).filter(
                Purchase.order_date.between(start_date, end_date),
                Purchase.status == "Received"
            ).all()

            total_revenue = sum(s.total_amount for s in sales)
            total_purchases = sum(p.total_amount for p in purchases)
            gross_profit = total_revenue - total_purchases
            profit_margin = (gross_profit / total_revenue * 100) if total_revenue > 0 else 0

            columns = ["Metric", "Value"]
            data = [
                ["Total Revenue", format_currency(total_revenue)],
                ["Total Purchases", format_currency(total_purchases)],
                ["Gross Profit", format_currency(gross_profit)],
                ["Profit Margin", f"{profit_margin:.2f}%"],
                ["Sales Count", str(len(sales))],
                ["Purchase Count", str(len(purchases))]
            ]

            filename = f"financial_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            return self._export("Financial Report", columns, data, filename, "csv")
        except Exception as e:
            logger.error(f"Generate financial report error: {e}")
            return ""
        finally:
            self.db.close_session(session)

    def generate_profit_loss(self, start_date, end_date) -> dict:
        session = self.db.get_session()
        try:
            total_revenue = session.query(
                func.coalesce(func.sum(Sale.total_amount), 0)
            ).filter(
                Sale.sale_date.between(start_date, end_date),
                Sale.status.in_(["Completed", "Partial"])
            ).scalar() or 0

            cost_of_goods = session.query(
                func.coalesce(func.sum(SaleItem.quantity * Medicine.purchase_price), 0)
            ).join(
                Medicine, Medicine.medicine_id == SaleItem.medicine_id
            ).join(
                Sale, Sale.sale_id == SaleItem.sale_id
            ).filter(
                Sale.sale_date.between(start_date, end_date),
                Sale.status.in_(["Completed", "Partial"])
            ).scalar() or 0

            total_purchases = session.query(
                func.coalesce(func.sum(Purchase.total_amount), 0)
            ).filter(
                Purchase.order_date.between(start_date, end_date),
                Purchase.status == "Received"
            ).scalar() or 0

            gross_profit = float(total_revenue) - float(cost_of_goods)
            net_profit = gross_profit

            return {
                "start_date": start_date,
                "end_date": end_date,
                "total_revenue": float(total_revenue),
                "cost_of_goods_sold": float(cost_of_goods),
                "gross_profit": gross_profit,
                "total_purchases": float(total_purchases),
                "net_profit": net_profit,
                "profit_margin": (gross_profit / float(total_revenue) * 100) if float(total_revenue) > 0 else 0
            }
        except Exception as e:
            logger.error(f"Generate profit loss error: {e}")
            return {}
        finally:
            self.db.close_session(session)

    def generate_supplier_report(self, supplier_id: int = None) -> str:
        session = self.db.get_session()
        try:
            if supplier_id:
                suppliers = session.query(Supplier).filter(Supplier.supplier_id == supplier_id).all()
            else:
                suppliers = session.query(Supplier).order_by(Supplier.name).all()

            columns = [
                "Name", "Contact Number", "Email",
                "Total Purchases", "Total Amount", "Last Purchase"
            ]
            data = []
            for s in suppliers:
                ledger = session.query(
                    func.count(Purchase.purchase_id),
                    func.coalesce(func.sum(Purchase.total_amount), 0)
                ).filter(Purchase.supplier_id == s.supplier_id).first()

                last_purchase = session.query(Purchase).filter(
                    Purchase.supplier_id == s.supplier_id
                ).order_by(Purchase.order_date.desc()).first()

                data.append([
                    s.name, s.contact_number or "", s.email or "",
                    ledger[0] or 0, format_currency(ledger[1] or 0),
                    last_purchase.order_date.strftime("%Y-%m-%d") if last_purchase else "N/A"
                ])

            filename = f"supplier_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            return self._export("Supplier Report", columns, data, filename, "csv")
        except Exception as e:
            logger.error(f"Generate supplier report error: {e}")
            return ""
        finally:
            self.db.close_session(session)

    def _export(self, title: str, columns: list, data: list, filename: str, export_format: str) -> str:
        if export_format == "csv":
            return self.export_to_csv(columns, data, filename)
        elif export_format == "excel":
            return self.export_to_excel(title, columns, data, filename)
        else:
            return self.export_to_pdf(title, columns, data, filename)

    def export_to_pdf(self, title: str, columns: list, data: list, filename: str) -> str:
        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import landscape, A4, letter
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.platypus import (
                SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
            )

            reports_dir = self._get_reports_dir()
            filepath = os.path.join(reports_dir, f"{filename}.pdf")

            doc = SimpleDocTemplate(filepath, pagesize=landscape(A4))
            styles = getSampleStyleSheet()

            elements = []
            elements.append(Paragraph(title, styles["Title"]))
            elements.append(Spacer(1, 12))

            header_row = [Paragraph(col, styles["Heading6"]) for col in columns]
            table_data = [header_row]
            for row in data:
                table_data.append([Paragraph(str(cell), styles["Normal"]) for cell in row])

            table = Table(table_data, repeatRows=1)
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2c3e50")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("FONTSIZE", (0, 0), (-1, 0), 10),
                ("FONTSIZE", (0, 1), (-1, -1), 8),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f5f6fa")])
            ]))
            elements.append(table)

            doc.build(elements)
            logger.info(f"PDF exported: {filepath}")
            return filepath
        except ImportError:
            logger.warning("ReportLab not installed. Falling back to CSV export.")
            return self.export_to_csv(columns, data, filename)
        except Exception as e:
            logger.error(f"Export to PDF error: {e}")
            return ""

    def export_to_excel(self, title: str, columns: list, data: list, filename: str) -> str:
        try:
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

            reports_dir = self._get_reports_dir()
            filepath = os.path.join(reports_dir, f"{filename}.xlsx")

            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = title[:31]

            header_font = Font(bold=True, color="FFFFFF", size=11)
            header_fill = PatternFill(start_color="2c3e50", end_color="2c3e50", fill_type="solid")
            header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            thin_border = Border(
                left=Side(style="thin"),
                right=Side(style="thin"),
                top=Side(style="thin"),
                bottom=Side(style="thin")
            )

            for col_idx, col_name in enumerate(columns, 1):
                cell = ws.cell(row=1, column=col_idx, value=col_name)
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = header_alignment
                cell.border = thin_border

            for row_idx, row_data in enumerate(data, 2):
                for col_idx, value in enumerate(row_data, 1):
                    cell = ws.cell(row=row_idx, column=col_idx, value=value)
                    cell.border = thin_border
                    cell.alignment = Alignment(horizontal="center")

            for col_idx in range(1, len(columns) + 1):
                ws.column_dimensions[openpyxl.utils.get_column_letter(col_idx)].width = 20

            wb.save(filepath)
            logger.info(f"Excel exported: {filepath}")
            return filepath
        except ImportError:
            logger.warning("openpyxl not installed. Falling back to CSV export.")
            return self.export_to_csv(columns, data, filename)
        except Exception as e:
            logger.error(f"Export to Excel error: {e}")
            return ""

    def export_to_csv(self, columns: list, data: list, filename: str) -> str:
        reports_dir = self._get_reports_dir()
        filepath = os.path.join(reports_dir, f"{filename}.csv")

        try:
            with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(columns)
                writer.writerows(data)

            logger.info(f"CSV exported: {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"Export to CSV error: {e}")
            return ""

    def _get_reports_dir(self) -> str:
        reports_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reports")
        os.makedirs(reports_dir, exist_ok=True)
        return reports_dir

    def generate_barcode(self, medicine_id: int) -> str:
        session = self.db.get_session()
        try:
            medicine = session.query(Medicine).filter(Medicine.medicine_id == medicine_id).first()
            if not medicine:
                return ""

            barcode_data = medicine.barcode or str(medicine.medicine_id).zfill(8)
            barcodes_dir = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "barcodes"
            )
            os.makedirs(barcodes_dir, exist_ok=True)
            filepath = os.path.join(barcodes_dir, f"barcode_{medicine_id}.png")

            try:
                from barcode import Code128
                from barcode.writer import ImageWriter

                code = Code128(barcode_data, writer=ImageWriter())
                code.save(filepath.replace(".png", ""))
                logger.info(f"Barcode generated for medicine ID {medicine_id}: {filepath}")
                return filepath
            except ImportError:
                logger.warning("python-barcode not installed. Skipping barcode generation.")
                return ""
        except Exception as e:
            logger.error(f"Generate barcode error: {e}")
            return ""
        finally:
            self.db.close_session(session)

    def generate_qr_code(self, data: str) -> str:
        try:
            import qrcode

            qr_dir = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "qrcodes"
            )
            os.makedirs(qr_dir, exist_ok=True)
            filename = f"qr_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            filepath = os.path.join(qr_dir, filename)

            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_H,
                box_size=10,
                border=4
            )
            qr.add_data(data)
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")
            img.save(filepath)
            logger.info(f"QR code generated: {filepath}")
            return filepath
        except ImportError:
            logger.warning("qrcode not installed. Skipping QR generation.")
            return ""
        except Exception as e:
            logger.error(f"Generate QR code error: {e}")
            return ""
