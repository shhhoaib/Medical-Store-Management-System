import logging
from datetime import datetime, date, timedelta

from sqlalchemy import func, extract
from sqlalchemy.orm import joinedload

from app.database.models import Sale, SaleItem, Medicine, Customer
from app.database.connection import DatabaseManager
from app.controllers.batch_controller import BatchController
from app.utils.helpers import generate_invoice_number, parse_int, parse_float

logger = logging.getLogger(__name__)


class SaleController:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def create_sale(self, sale_data: dict, items: list[dict]) -> tuple:
        if not items:
            return False, "Sale must have at least one item", None

        session = self.db.get_session()
        try:
            invoice_number = generate_invoice_number()

            subtotal = 0.0
            total_item_discount = 0.0

            sale_items = []
            for item in items:
                medicine = session.query(Medicine).filter(Medicine.medicine_id == item["medicine_id"]).first()
                if not medicine:
                    return False, f"Medicine ID {item['medicine_id']} not found", None

                quantity = parse_int(item.get("quantity", 1))
                if quantity <= 0:
                    return False, f"Invalid quantity for {medicine.name}", None

                if medicine.quantity < quantity:
                    return False, f"Insufficient stock for {medicine.name}. Available: {medicine.quantity}", None

                unit_price = parse_float(item.get("unit_price", medicine.sale_price))
                item_discount = parse_float(item.get("discount", 0))
                item_subtotal = unit_price * quantity
                item_total_price = item_subtotal - item_discount

                sale_item = SaleItem(
                    medicine_id=medicine.medicine_id,
                    quantity=quantity,
                    unit_price=unit_price,
                    discount=item_discount,
                    total_price=item_total_price
                )
                sale_items.append(sale_item)

                subtotal += item_subtotal
                total_item_discount += item_discount

                medicine.quantity -= quantity
                batch_controller = BatchController(self.db)
                batch_controller.deduct_fifo(session, medicine, quantity)

            sale_discount = parse_float(sale_data.get("discount_amount", 0))
            tax_percentage = parse_float(sale_data.get("tax_percentage", 0))
            total_discount = total_item_discount + sale_discount
            total_before_tax = subtotal - total_discount
            tax_amount = total_before_tax * (tax_percentage / 100)
            total_amount = total_before_tax + tax_amount
            amount_paid = parse_float(sale_data.get("amount_paid", total_amount))
            change_amount = max(0, amount_paid - total_amount)

            sale = Sale(
                invoice_number=invoice_number,
                customer_id=sale_data.get("customer_id"),
                user_id=sale_data.get("user_id"),
                subtotal=subtotal,
                discount_amount=total_discount,
                tax_percentage=tax_percentage,
                tax_amount=tax_amount,
                total_amount=total_amount,
                amount_paid=amount_paid,
                change_amount=change_amount,
                payment_method=sale_data.get("payment_method", "cash"),
                status="Completed" if amount_paid >= total_amount else "Partial",
                notes=sale_data.get("notes", ""),
                sale_date=datetime.now()
            )
            sale.items = sale_items
            session.add(sale)
            session.flush()

            customer_id = sale_data.get("customer_id")
            if customer_id:
                customer = session.query(Customer).filter(Customer.customer_id == customer_id).first()
                if customer:
                    loyalty_points = int(total_amount // 100)
                    if loyalty_points > 0:
                        customer.loyalty_points = (customer.loyalty_points or 0) + loyalty_points

            session.commit()
            logger.info(
                f"Sale created: {invoice_number} | Items: {len(items)} | Total: {total_amount:.2f}"
            )
            return True, f"Sale completed. Invoice: {invoice_number}", {"invoice_number": sale.invoice_number, "sale_date": sale.sale_date, "sale_id": sale.sale_id}
        except Exception as e:
            session.rollback()
            logger.error(f"Create sale error: {e}")
            return False, f"An error occurred: {e}", None
        finally:
            self.db.close_session(session)

    def get_sale(self, sale_id: int) -> Sale or None:
        session = self.db.get_session()
        try:
            return session.query(Sale).options(
                joinedload(Sale.customer),
                joinedload(Sale.items).joinedload(SaleItem.medicine)
            ).filter(Sale.sale_id == sale_id).first()
        except Exception as e:
            logger.error(f"Get sale error: {e}")
            return None
        finally:
            self.db.close_session(session)

    def get_sale_by_invoice(self, invoice_number: str) -> Sale or None:
        session = self.db.get_session()
        try:
            return session.query(Sale).options(
                joinedload(Sale.customer),
                joinedload(Sale.items).joinedload(SaleItem.medicine)
            ).filter(Sale.invoice_number == invoice_number).first()
        except Exception as e:
            logger.error(f"Get sale by invoice error: {e}")
            return None
        finally:
            self.db.close_session(session)

    def get_today_sales(self) -> list:
        session = self.db.get_session()
        try:
            today = date.today()
            return session.query(Sale).filter(
                func.date(Sale.sale_date) == today
            ).order_by(Sale.sale_date.desc()).all()
        except Exception as e:
            logger.error(f"Get today sales error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def get_sales_by_date_range(self, start_date, end_date) -> list:
        session = self.db.get_session()
        try:
            return session.query(Sale).options(
                joinedload(Sale.customer),
                joinedload(Sale.user),
                joinedload(Sale.items).joinedload(SaleItem.medicine)
            ).filter(
                func.date(Sale.sale_date).between(start_date, end_date)
            ).order_by(Sale.sale_date.desc()).all()
        except Exception as e:
            logger.error(f"Get sales by date range error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def get_daily_sales_total(self) -> float:
        session = self.db.get_session()
        try:
            today = date.today()
            result = session.query(
                func.coalesce(func.sum(Sale.total_amount), 0)
            ).filter(
                func.date(Sale.sale_date) == today,
                Sale.status.in_(["Completed", "Partial"])
            ).scalar()
            return float(result or 0)
        except Exception as e:
            logger.error(f"Get daily sales total error: {e}")
            return 0.0
        finally:
            self.db.close_session(session)

    def get_monthly_sales_total(self) -> float:
        session = self.db.get_session()
        try:
            now = datetime.now()
            result = session.query(
                func.coalesce(func.sum(Sale.total_amount), 0)
            ).filter(
                extract("month", Sale.sale_date) == now.month,
                extract("year", Sale.sale_date) == now.year,
                Sale.status.in_(["Completed", "Partial"])
            ).scalar()
            return float(result or 0)
        except Exception as e:
            logger.error(f"Get monthly sales total error: {e}")
            return 0.0
        finally:
            self.db.close_session(session)

    def get_sales_stats(self, period: str = "monthly") -> dict:
        session = self.db.get_session()
        try:
            now = datetime.now()
            dates = []
            amounts = []
            counts = []

            if period == "daily":
                for i in range(30):
                    day = now - timedelta(days=i)
                    result = session.query(
                        func.coalesce(func.sum(Sale.total_amount), 0),
                        func.count(Sale.sale_id)
                    ).filter(
                        func.date(Sale.sale_date) == day.date(),
                        Sale.status.in_(["Completed", "Partial"])
                    ).first()
                    dates.append(day.strftime("%Y-%m-%d"))
                    amounts.append(float(result[0] or 0))
                    counts.append(result[1] or 0)
                dates.reverse()
                amounts.reverse()
                counts.reverse()
            elif period == "monthly":
                for i in range(12):
                    month = now.month - i
                    year = now.year
                    if month <= 0:
                        month += 12
                        year -= 1
                    result = session.query(
                        func.coalesce(func.sum(Sale.total_amount), 0),
                        func.count(Sale.sale_id)
                    ).filter(
                        extract("month", Sale.sale_date) == month,
                        extract("year", Sale.sale_date) == year,
                        Sale.status.in_(["Completed", "Partial"])
                    ).first()
                    dates.append(f"{year}-{month:02d}")
                    amounts.append(float(result[0] or 0))
                    counts.append(result[1] or 0)
                dates.reverse()
                amounts.reverse()
                counts.reverse()
            elif period == "yearly":
                for i in range(5):
                    year = now.year - i
                    result = session.query(
                        func.coalesce(func.sum(Sale.total_amount), 0),
                        func.count(Sale.sale_id)
                    ).filter(
                        extract("year", Sale.sale_date) == year,
                        Sale.status.in_(["Completed", "Partial"])
                    ).first()
                    dates.append(str(year))
                    amounts.append(float(result[0] or 0))
                    counts.append(result[1] or 0)
                dates.reverse()
                amounts.reverse()
                counts.reverse()

            return {"dates": dates, "amounts": amounts, "counts": counts}
        except Exception as e:
            logger.error(f"Get sales stats error: {e}")
            return {"dates": [], "amounts": [], "counts": []}
        finally:
            self.db.close_session(session)

    def get_top_selling_medicines(self, limit: int = 10) -> list:
        session = self.db.get_session()
        try:
            results = session.query(
                Medicine.medicine_id,
                Medicine.name,
                Medicine.brand,
                func.coalesce(func.sum(SaleItem.quantity), 0).label("total_qty"),
                func.coalesce(func.sum(SaleItem.total_price), 0).label("total_revenue")
            ).join(
                SaleItem, SaleItem.medicine_id == Medicine.medicine_id
            ).join(
                Sale, Sale.sale_id == SaleItem.sale_id
            ).filter(
                Sale.status.in_(["Completed", "Partial"])
            ).group_by(
                Medicine.medicine_id, Medicine.name, Medicine.brand
            ).order_by(
                desc("total_qty")
            ).limit(limit).all()
            return results
        except Exception as e:
            logger.error(f"Get top selling medicines error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def void_sale(self, sale_id: int, reason: str = "") -> tuple:
        session = self.db.get_session()
        try:
            sale = session.query(Sale).filter(Sale.sale_id == sale_id).first()
            if not sale:
                return False, "Sale not found"
            if sale.status == "Voided":
                return False, "Sale is already voided"

            for item in sale.items:
                medicine = session.query(Medicine).filter(Medicine.medicine_id == item.medicine_id).first()
                if medicine:
                    medicine.quantity += item.quantity
                    batch_controller = BatchController(self.db)
                    batch_controller.restore_to_batch(session, medicine, item.quantity)

            sale.status = "Voided"
            sale.notes = f"{sale.notes or ''} | Voided: {reason}".strip()
            session.commit()
            logger.info(f"Sale voided: {sale.invoice_number} (reason: {reason})")
            return True, f"Sale {sale.invoice_number} has been voided"
        except Exception as e:
            session.rollback()
            logger.error(f"Void sale error: {e}")
            return False, f"An error occurred: {e}"
        finally:
            self.db.close_session(session)

    def get_total_revenue(self, start_date=None, end_date=None) -> float:
        session = self.db.get_session()
        try:
            query = session.query(func.coalesce(func.sum(Sale.total_amount), 0)).filter(
                Sale.status.in_(["Completed", "Partial"])
            )
            if start_date:
                query = query.filter(Sale.sale_date >= start_date)
            if end_date:
                query = query.filter(Sale.sale_date <= end_date)
            return float(query.scalar() or 0)
        except Exception as e:
            logger.error(f"Get total revenue error: {e}")
            return 0.0
        finally:
            self.db.close_session(session)

    def get_total_profit(self, start_date=None, end_date=None) -> float:
        session = self.db.get_session()
        try:
            query = session.query(
                func.coalesce(func.sum(SaleItem.total_price - (SaleItem.quantity * Medicine.purchase_price)), 0)
            ).join(
                Medicine, Medicine.medicine_id == SaleItem.medicine_id
            ).join(
                Sale, Sale.sale_id == SaleItem.sale_id
            ).filter(
                Sale.status.in_(["Completed", "Partial"])
            )
            if start_date:
                query = query.filter(Sale.sale_date >= start_date)
            if end_date:
                query = query.filter(Sale.sale_date <= end_date)
            return float(query.scalar() or 0)
        except Exception as e:
            logger.error(f"Get total profit error: {e}")
            return 0.0
        finally:
            self.db.close_session(session)

    def get_sales_count(self, start_date=None, end_date=None) -> int:
        session = self.db.get_session()
        try:
            query = session.query(func.count(Sale.sale_id)).filter(
                Sale.status.in_(["Completed", "Partial"])
            )
            if start_date:
                query = query.filter(Sale.sale_date >= start_date)
            if end_date:
                query = query.filter(Sale.sale_date <= end_date)
            return query.scalar() or 0
        except Exception as e:
            logger.error(f"Get sales count error: {e}")
            return 0
        finally:
            self.db.close_session(session)

    def get_recent_sales(self, days: int = 7) -> list:
        session = self.db.get_session()
        try:
            cutoff = datetime.now() - timedelta(days=days)
            sales = session.query(Sale).filter(
                Sale.sale_date >= cutoff
            ).order_by(Sale.sale_date.desc()).all()
            result = []
            for s in sales:
                items_list = []
                for si in s.items:
                    items_list.append({
                        "medicine_id": si.medicine_id,
                        "name": si.medicine.name if si.medicine else "Unknown",
                        "quantity": si.quantity,
                        "unit_price": si.unit_price,
                        "total_price": si.total_price,
                    })
                result.append({
                    "sale_id": s.sale_id,
                    "invoice_number": s.invoice_number,
                    "sale_date": s.sale_date,
                    "customer_name": s.customer.name if s.customer else "Walk-in",
                    "total_amount": s.total_amount,
                    "status": s.status,
                    "items": items_list,
                })
            return result
        except Exception as e:
            logger.error(f"Get recent sales error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def get_sale_with_items(self, invoice_number: str) -> dict:
        session = self.db.get_session()
        try:
            sale = session.query(Sale).filter(Sale.invoice_number == invoice_number).first()
            if not sale:
                return None
            items_list = []
            for si in sale.items:
                items_list.append({
                    "medicine_id": si.medicine_id,
                    "name": si.medicine.name if si.medicine else "Unknown",
                    "quantity": si.quantity,
                    "unit_price": si.unit_price,
                    "total_price": si.total_price,
                })
            return {
                "sale_id": sale.sale_id,
                "invoice_number": sale.invoice_number,
                "sale_date": sale.sale_date,
                "customer_id": sale.customer_id,
                "customer_name": sale.customer.name if sale.customer else "Walk-in",
                "subtotal": sale.subtotal,
                "discount_amount": sale.discount_amount,
                "tax_percentage": sale.tax_percentage,
                "tax_amount": sale.tax_amount,
                "total_amount": sale.total_amount,
                "amount_paid": sale.amount_paid,
                "change_amount": sale.change_amount,
                "payment_method": sale.payment_method,
                "status": sale.status,
                "items": items_list,
            }
        except Exception as e:
            logger.error(f"Get sale with items error: {e}")
            return None
        finally:
            self.db.close_session(session)

    def update_sale(self, invoice_number: str, sale_data: dict, items: list[dict]) -> tuple:
        if not items:
            return False, "Sale must have at least one item", None

        session = self.db.get_session()
        try:
            sale = session.query(Sale).filter(Sale.invoice_number == invoice_number).first()
            if not sale:
                return False, "Sale not found", None
            if sale.status in ("Voided", "Returned"):
                return False, "Cannot edit a voided or returned sale", None

            for old_item in sale.items:
                medicine = session.query(Medicine).filter(Medicine.medicine_id == old_item.medicine_id).first()
                if medicine:
                    medicine.quantity += old_item.quantity
                    batch_controller = BatchController(self.db)
                    batch_controller.restore_to_batch(session, medicine, old_item.quantity)
                session.delete(old_item)

            subtotal = 0.0
            total_item_discount = 0.0
            sale_items = []
            for item in items:
                medicine = session.query(Medicine).filter(Medicine.medicine_id == item["medicine_id"]).first()
                if not medicine:
                    return False, f"Medicine ID {item['medicine_id']} not found", None

                quantity = parse_int(item.get("quantity", 1))
                if quantity <= 0:
                    return False, f"Invalid quantity for {medicine.name}", None
                if medicine.quantity < quantity:
                    return False, f"Insufficient stock for {medicine.name}. Available: {medicine.quantity}", None

                unit_price = parse_float(item.get("unit_price", medicine.sale_price))
                item_discount = parse_float(item.get("discount", 0))
                item_subtotal = unit_price * quantity
                item_total_price = item_subtotal - item_discount

                sale_item = SaleItem(
                    medicine_id=medicine.medicine_id,
                    quantity=quantity,
                    unit_price=unit_price,
                    discount=item_discount,
                    total_price=item_total_price
                )
                sale_items.append(sale_item)
                subtotal += item_subtotal
                total_item_discount += item_discount
                medicine.quantity -= quantity
                batch_controller = BatchController(self.db)
                batch_controller.deduct_fifo(session, medicine, quantity)

            sale_discount = parse_float(sale_data.get("discount_amount", 0))
            tax_percentage = parse_float(sale_data.get("tax_percentage", 0))
            total_discount = total_item_discount + sale_discount
            total_before_tax = subtotal - total_discount
            tax_amount = total_before_tax * (tax_percentage / 100)
            total_amount = total_before_tax + tax_amount
            amount_paid = parse_float(sale_data.get("amount_paid", total_amount))
            payment_method = sale_data.get("payment_method", sale.payment_method or "cash")

            sale.subtotal = subtotal
            sale.discount_amount = sale_discount
            sale.tax_percentage = tax_percentage
            sale.tax_amount = tax_amount
            sale.total_amount = total_amount
            sale.amount_paid = amount_paid
            sale.change_amount = max(0, amount_paid - total_amount)
            sale.payment_method = payment_method
            sale.customer_id = sale_data.get("customer_id", sale.customer_id)
            sale.status = "Partial" if amount_paid < total_amount else "Completed"
            sale.items = sale_items
            session.commit()

            logger.info(f"Sale updated: {sale.invoice_number} | Total: {total_amount:.2f}")
            sale_copy = {
                "sale_id": sale.sale_id,
                "invoice_number": sale.invoice_number,
                "sale_date": sale.sale_date,
            }
            return True, "Sale updated successfully", sale_copy
        except Exception as e:
            session.rollback()
            logger.error(f"Update sale error: {e}")
            return False, f"An error occurred: {e}", None
        finally:
            self.db.close_session(session)

    def process_return(self, invoice_number: str, return_items: list, reason: str = "") -> tuple:
        from app.database.models import Return, ReturnItem
        session = self.db.get_session()
        try:
            sale = session.query(Sale).options(
                joinedload(Sale.items)
            ).filter(Sale.invoice_number == invoice_number).first()
            if not sale:
                return False, "Sale not found", None
            if sale.status == "Voided":
                return False, "Sale is already voided/returned", None

            total_refund = 0.0
            return_item_objs = []
            for ri in return_items:
                medicine = session.query(Medicine).filter(Medicine.medicine_id == ri["medicine_id"]).first()
                if not medicine:
                    return False, f"Medicine ID {ri['medicine_id']} not found", None
                qty = int(ri.get("quantity", 0))
                if qty <= 0:
                    continue
                unit_price = float(ri.get("unit_price", 0))
                refund = unit_price * qty
                total_refund += refund
                medicine.quantity += qty
                batch_controller = BatchController(self.db)
                batch_controller.restore_to_batch(session, medicine, qty)
                return_item_objs.append(ReturnItem(
                    medicine_id=ri["medicine_id"],
                    quantity=qty,
                    unit_price=unit_price,
                    total_refund=refund,
                ))

            if not return_item_objs:
                return False, "No valid items to return", None

            return_obj = Return(
                original_sale_id=sale.sale_id,
                total_refund=total_refund,
                reason=reason,
            )
            return_obj.items = return_item_objs
            session.add(return_obj)
            sale.status = "Returned"
            sale.notes = (sale.notes or "") + f" | Returned: {reason}" if reason else (sale.notes or "") + " | Returned"
            session.commit()
            logger.info(f"Return processed: {invoice_number} | Refund: {total_refund:.2f}")
            return True, f"Return processed. Refund: Rs. {total_refund:.2f}", return_obj
        except Exception as e:
            session.rollback()
            logger.error(f"Process return error: {e}")
            return False, f"An error occurred: {e}", None
        finally:
            self.db.close_session(session)
