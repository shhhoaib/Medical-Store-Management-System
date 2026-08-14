from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QComboBox, QDateEdit, QWidget, QScrollArea, QSizePolicy, QStackedWidget,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView
)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QFont

from app.views.components.tables import DataTable
from app.views.components.charts import SalesChart, BarChart
from app.views.components.dialogs import MessageDialog


class ReportView(QFrame):
    def __init__(self, report_controller, medicine_controller=None, sale_controller=None, supplier_controller=None, parent=None):
        super().__init__(parent)
        self.report_controller = report_controller
        self.medicine_controller = medicine_controller
        self.sale_controller = sale_controller
        self.supplier_controller = supplier_controller
        self.is_dark = False
        self.build_ui()

    def build_ui(self):
        self.setObjectName("reportView")

        main = QHBoxLayout(self)
        main.setContentsMargins(0, 0, 0, 0)
        main.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("reportSidebar")
        sidebar.setFixedWidth(220)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(12, 24, 12, 24)
        sidebar_layout.setSpacing(4)

        sidebar_title = QLabel("Report Types")
        sidebar_title.setObjectName("sidebarTitle")
        stf = QFont()
        stf.setPointSize(12)
        stf.setBold(True)
        sidebar_title.setFont(stf)
        sidebar_layout.addWidget(sidebar_title)

        sidebar_layout.addSpacing(8)

        self.report_buttons = {}
        report_types = [
            ("sales", "📊 Sales Report"),
            ("inventory", "📦 Inventory Report"),
            ("financial", "💰 Financial Report"),
            ("supplier", "🚚 Supplier Report"),
        ]
        self.active_report = None

        for key, label in report_types:
            btn = QPushButton(label)
            btn.setObjectName("reportTypeBtn")
            btn.setCheckable(True)
            btn.setFixedHeight(44)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda checked, k=key: self._switch_report(k))
            sidebar_layout.addWidget(btn)
            self.report_buttons[key] = btn

        sidebar_layout.addStretch()
        main.addWidget(sidebar)

        content_area = QFrame()
        content_area.setObjectName("reportContent")
        content_layout = QVBoxLayout(content_area)
        content_layout.setContentsMargins(24, 24, 24, 24)
        content_layout.setSpacing(16)

        self.stack = QStackedWidget()
        self.stack.setObjectName("reportStack")

        self.sales_page = self._build_sales_page()
        self.inventory_page = self._build_inventory_page()
        self.financial_page = self._build_financial_page()
        self.supplier_page = self._build_supplier_page()

        self.stack.addWidget(self.sales_page)
        self.stack.addWidget(self.inventory_page)
        self.stack.addWidget(self.financial_page)
        self.stack.addWidget(self.supplier_page)

        content_layout.addWidget(self.stack)
        main.addWidget(content_area, 1)

        self.apply_styles()
        self._switch_report("sales")

    def _build_sales_page(self):
        page = QFrame()
        page.setObjectName("reportPage")
        layout = QVBoxLayout(page)
        layout.setSpacing(16)

        title = QLabel("Sales Report")
        title.setObjectName("pageTitle")
        tf = QFont()
        tf.setPointSize(20)
        tf.setBold(True)
        title.setFont(tf)
        layout.addWidget(title)

        controls = QHBoxLayout()
        controls.setSpacing(12)

        controls.addWidget(QLabel("Period:"))
        self.sales_period = QComboBox()
        self.sales_period.setObjectName("reportCombo")
        self.sales_period.addItems(["Daily", "Weekly", "Monthly", "Yearly", "Custom"])
        self.sales_period.currentTextChanged.connect(self._on_sales_period)
        controls.addWidget(self.sales_period)

        controls.addWidget(QLabel("From:"))
        self.sales_from = QDateEdit()
        self.sales_from.setDate(QDate.currentDate().addDays(-30))
        self.sales_from.setCalendarPopup(True)
        self.sales_from.setObjectName("reportDate")
        controls.addWidget(self.sales_from)

        controls.addWidget(QLabel("To:"))
        self.sales_to = QDateEdit()
        self.sales_to.setDate(QDate.currentDate())
        self.sales_to.setCalendarPopup(True)
        self.sales_to.setObjectName("reportDate")
        controls.addWidget(self.sales_to)

        self.sales_from.setVisible(False)
        self.sales_to.setVisible(False)

        generate_btn = QPushButton("📊 Generate")
        generate_btn.setObjectName("primaryBtn")
        generate_btn.setFixedHeight(36)
        generate_btn.setCursor(Qt.PointingHandCursor)
        generate_btn.clicked.connect(self._generate_sales_report)
        controls.addWidget(generate_btn)

        controls.addStretch()
        layout.addLayout(controls)

        self.sales_chart = SalesChart()
        self.sales_chart.setMinimumHeight(250)
        layout.addWidget(self.sales_chart)

        self.sales_table = DataTable(
            ["Invoice #", "Date", "Customer", "Items", "Subtotal", "Discount", "Tax", "Total", "Status"]
        )
        layout.addWidget(self.sales_table, 1)

        export_row = QHBoxLayout()
        export_row.addStretch()

        pdf_btn = QPushButton("📄 Export PDF")
        pdf_btn.setObjectName("secondaryBtn")
        pdf_btn.setFixedHeight(36)
        pdf_btn.setCursor(Qt.PointingHandCursor)
        pdf_btn.clicked.connect(lambda: self._export_sales("pdf"))
        export_row.addWidget(pdf_btn)

        excel_btn = QPushButton("📗 Export Excel")
        excel_btn.setObjectName("secondaryBtn")
        excel_btn.setFixedHeight(36)
        excel_btn.setCursor(Qt.PointingHandCursor)
        excel_btn.clicked.connect(lambda: self._export_sales("excel"))
        export_row.addWidget(excel_btn)

        csv_btn = QPushButton("📃 Export CSV")
        csv_btn.setObjectName("secondaryBtn")
        csv_btn.setFixedHeight(36)
        csv_btn.setCursor(Qt.PointingHandCursor)
        csv_btn.clicked.connect(lambda: self._export_sales("csv"))
        export_row.addWidget(csv_btn)

        layout.addLayout(export_row)
        return page

    def _build_inventory_page(self):
        page = QFrame()
        page.setObjectName("reportPage")
        layout = QVBoxLayout(page)
        layout.setSpacing(16)

        title = QLabel("Inventory Report")
        title.setObjectName("pageTitle")
        tf = QFont()
        tf.setPointSize(20)
        tf.setBold(True)
        title.setFont(tf)
        layout.addWidget(title)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        current_btn = QPushButton("📋 Current Inventory")
        current_btn.setObjectName("primaryBtn")
        current_btn.setFixedHeight(38)
        current_btn.setCursor(Qt.PointingHandCursor)
        current_btn.clicked.connect(lambda: self._generate_inventory("current"))
        btn_row.addWidget(current_btn)

        low_stock_btn = QPushButton("⚠️ Low Stock Report")
        low_stock_btn.setObjectName("warningBtn")
        low_stock_btn.setFixedHeight(38)
        low_stock_btn.setCursor(Qt.PointingHandCursor)
        low_stock_btn.clicked.connect(lambda: self._generate_inventory("low_stock"))
        btn_row.addWidget(low_stock_btn)

        expiry_btn = QPushButton("📅 Expiry Report")
        expiry_btn.setObjectName("secondaryBtn")
        expiry_btn.setFixedHeight(38)
        expiry_btn.setCursor(Qt.PointingHandCursor)
        expiry_btn.clicked.connect(lambda: self._generate_inventory("expiry"))
        btn_row.addWidget(expiry_btn)

        btn_row.addStretch()
        layout.addLayout(btn_row)

        self.inventory_table = DataTable(
            ["Name", "Brand", "Category", "Qty", "Min Stock", "Unit Price", "Selling Price", "Expiry", "Status"]
        )
        layout.addWidget(self.inventory_table, 1)

        export_row = QHBoxLayout()
        export_row.addStretch()
        pdf_btn = QPushButton("📄 Export PDF")
        pdf_btn.setObjectName("secondaryBtn")
        pdf_btn.setFixedHeight(36)
        pdf_btn.setCursor(Qt.PointingHandCursor)
        pdf_btn.clicked.connect(lambda: self._export_inventory("pdf"))
        export_row.addWidget(pdf_btn)
        csv_btn = QPushButton("📃 Export CSV")
        csv_btn.setObjectName("secondaryBtn")
        csv_btn.setFixedHeight(36)
        csv_btn.setCursor(Qt.PointingHandCursor)
        csv_btn.clicked.connect(lambda: self._export_inventory("csv"))
        export_row.addWidget(csv_btn)
        layout.addLayout(export_row)

        return page

    def _build_financial_page(self):
        page = QFrame()
        page.setObjectName("reportPage")
        layout = QVBoxLayout(page)
        layout.setSpacing(16)

        title = QLabel("Financial Report")
        title.setObjectName("pageTitle")
        tf = QFont()
        tf.setPointSize(20)
        tf.setBold(True)
        title.setFont(tf)
        layout.addWidget(title)

        controls = QHBoxLayout()
        controls.setSpacing(12)

        controls.addWidget(QLabel("From:"))
        self.fin_from = QDateEdit()
        self.fin_from.setDate(QDate.currentDate().addDays(-30))
        self.fin_from.setCalendarPopup(True)
        self.fin_from.setObjectName("reportDate")
        controls.addWidget(self.fin_from)

        controls.addWidget(QLabel("To:"))
        self.fin_to = QDateEdit()
        self.fin_to.setDate(QDate.currentDate())
        self.fin_to.setCalendarPopup(True)
        self.fin_to.setObjectName("reportDate")
        controls.addWidget(self.fin_to)

        gen_btn = QPushButton("💰 Generate Report")
        gen_btn.setObjectName("primaryBtn")
        gen_btn.setFixedHeight(36)
        gen_btn.setCursor(Qt.PointingHandCursor)
        gen_btn.clicked.connect(self._generate_financial)
        controls.addWidget(gen_btn)

        controls.addStretch()
        layout.addLayout(controls)

        summary_row = QHBoxLayout()
        summary_row.setSpacing(16)

        self.revenue_card = self._make_summary_card("Total Revenue", "Rs. 0.00", "#10B981")
        self.profit_card = self._make_summary_card("Gross Profit", "Rs. 0.00", "#2563EB")
        self.margin_card = self._make_summary_card("Profit Margin", "0%", "#8B5CF6")
        self.expense_card = self._make_summary_card("Total Purchases", "Rs. 0.00", "#F59E0B")

        summary_row.addWidget(self.revenue_card)
        summary_row.addWidget(self.profit_card)
        summary_row.addWidget(self.margin_card)
        summary_row.addWidget(self.expense_card)
        layout.addLayout(summary_row)

        self.fin_chart = BarChart()
        self.fin_chart.setMinimumHeight(250)
        layout.addWidget(self.fin_chart)

        self.fin_table = DataTable(["Metric", "Value"])
        layout.addWidget(self.fin_table, 1)

        export_row = QHBoxLayout()
        export_row.addStretch()
        pdf_btn = QPushButton("📄 Export PDF")
        pdf_btn.setObjectName("secondaryBtn")
        pdf_btn.setFixedHeight(36)
        pdf_btn.setCursor(Qt.PointingHandCursor)
        pdf_btn.clicked.connect(lambda: self._export_financial("pdf"))
        export_row.addWidget(pdf_btn)
        csv_btn = QPushButton("📃 Export CSV")
        csv_btn.setObjectName("secondaryBtn")
        csv_btn.setFixedHeight(36)
        csv_btn.setCursor(Qt.PointingHandCursor)
        csv_btn.clicked.connect(lambda: self._export_financial("csv"))
        export_row.addWidget(csv_btn)
        layout.addLayout(export_row)

        return page

    def _build_supplier_page(self):
        page = QFrame()
        page.setObjectName("reportPage")
        layout = QVBoxLayout(page)
        layout.setSpacing(16)

        title = QLabel("Supplier Report")
        title.setObjectName("pageTitle")
        tf = QFont()
        tf.setPointSize(20)
        tf.setBold(True)
        title.setFont(tf)
        layout.addWidget(title)

        btn_row = QHBoxLayout()
        gen_btn = QPushButton("📊 Generate Supplier Report")
        gen_btn.setObjectName("primaryBtn")
        gen_btn.setFixedHeight(38)
        gen_btn.setCursor(Qt.PointingHandCursor)
        gen_btn.clicked.connect(self._generate_supplier)
        btn_row.addWidget(gen_btn)

        btn_row.addStretch()
        layout.addLayout(btn_row)

        self.supplier_table = DataTable(
            ["Name", "Contact", "Email", "Phone", "City", "Total Purchases", "Total Amount", "Last Purchase"]
        )
        layout.addWidget(self.supplier_table, 1)

        export_row = QHBoxLayout()
        export_row.addStretch()
        pdf_btn = QPushButton("📄 Export PDF")
        pdf_btn.setObjectName("secondaryBtn")
        pdf_btn.setFixedHeight(36)
        pdf_btn.setCursor(Qt.PointingHandCursor)
        pdf_btn.clicked.connect(lambda: self._export_supplier("pdf"))
        export_row.addWidget(pdf_btn)
        csv_btn = QPushButton("📃 Export CSV")
        csv_btn.setObjectName("secondaryBtn")
        csv_btn.setFixedHeight(36)
        csv_btn.setCursor(Qt.PointingHandCursor)
        csv_btn.clicked.connect(lambda: self._export_supplier("csv"))
        export_row.addWidget(csv_btn)
        layout.addLayout(export_row)

        return page

    def _make_summary_card(self, title, value, color):
        card = QFrame()
        card.setObjectName("summaryCard")
        card.setFixedSize(200, 100)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(6)

        lbl = QLabel(title)
        lbl.setObjectName("cardTitle")
        lf = QFont()
        lf.setPointSize(10)
        lbl.setFont(lf)
        layout.addWidget(lbl)

        val = QLabel(value)
        val.setObjectName("cardValue")
        vf = QFont()
        vf.setPointSize(18)
        vf.setBold(True)
        val.setFont(vf)
        val.setStyleSheet(f"color: {color}; font-size: 18px; font-weight: bold; background: transparent;")
        layout.addWidget(val)

        card.setStyleSheet(f"""
            QFrame#summaryCard {{
                background-color: #FFFFFF; border: 1px solid #E2E8F0;
                border-radius: 12px; border-left: 4px solid {color};
            }}
            QLabel#cardTitle {{ color: #64748B; font-size: 10px; background: transparent; }}
        """)
        return card

    def load_data(self):
        pass

    def _switch_report(self, key):
        if self.active_report:
            btn = self.report_buttons.get(self.active_report)
            if btn:
                btn.setChecked(False)
        self.active_report = key
        btn = self.report_buttons.get(key)
        if btn:
            btn.setChecked(True)
        pages = {"sales": 0, "inventory": 1, "financial": 2, "supplier": 3}
        self.stack.setCurrentIndex(pages.get(key, 0))

    def _on_sales_period(self, period):
        is_custom = period == "Custom"
        self.sales_from.setVisible(is_custom)
        self.sales_to.setVisible(is_custom)

    def _generate_sales_report(self):
        period = self.sales_period.currentText().lower()
        rtype = {"daily": "daily", "weekly": "weekly", "monthly": "monthly", "yearly": "yearly"}.get(period, "daily")
        if not self.report_controller:
            return
        from datetime import datetime, timedelta
        if period == "custom":
            from_date = self.sales_from.date().toPython()
            to_date = self.sales_to.date().toPython()
        else:
            to_date = datetime.now()
            if rtype == "daily":
                from_date = to_date - timedelta(days=1)
            elif rtype == "weekly":
                from_date = to_date - timedelta(days=7)
            elif rtype == "monthly":
                from_date = to_date - timedelta(days=30)
            else:
                from_date = to_date - timedelta(days=365)

        sales = self.sale_controller.get_sales_by_date_range(from_date, to_date) if hasattr(self, 'sale_controller') and self.sale_controller else []
        if sales:
            from app.controllers.sale_controller import SaleController
            sale_contr = SaleController.__new__(SaleController)
            sale_contr.db = self.report_controller.db if hasattr(self.report_controller, 'db') else None
        stats = self.report_controller.get_dashboard_stats() if hasattr(self.report_controller, 'get_dashboard_stats') else {}
        chart_data = stats.get("sales_chart_data", {})
        if chart_data:
            chart_items = [
                {"label": d, "value": a}
                for d, a in zip(chart_data.get("dates", []), chart_data.get("amounts", []))
            ]
            self.sales_chart.update_chart(chart_items, rtype)

        sales_from_db = []
        if hasattr(self, 'sale_controller') and self.sale_controller:
            sales_from_db = self.sale_controller.get_sales_by_date_range(from_date, to_date) if hasattr(self.sale_controller, 'get_sales_by_date_range') else []
        rows = []
        for s in sales_from_db:
            customer_name = s.customer.name if s.customer else "Walk-in"
            date_str = s.sale_date.strftime("%Y-%m-%d %H:%M") if s.sale_date else ""
            items_count = len(s.items) if hasattr(s, "items") and s.items else 0
            rows.append([
                s.invoice_number or "",
                date_str,
                customer_name,
                str(items_count),
                f"Rs. {s.subtotal:.2f}" if s.subtotal else "",
                f"Rs. {s.discount_amount:.2f}" if s.discount_amount else "",
                f"Rs. {s.tax_amount:.2f}" if s.tax_amount else "",
                f"Rs. {s.total_amount:.2f}" if s.total_amount else "",
                s.status or "",
            ])
        if rows:
            self.sales_table.set_data(rows)
        else:
            self.sales_table.clear_data()

    def _export_sales(self, fmt):
        if self.report_controller:
            period = self.sales_period.currentText().lower()
            rtype = {"daily": "daily", "weekly": "weekly", "monthly": "monthly", "yearly": "yearly"}.get(period, "daily")
            self.report_controller.generate_sales_report(rtype, fmt)
            MessageDialog("Export", f"Sales report exported as {fmt.upper()}", "success", self).exec()

    def _generate_inventory(self, rtype):
        if not self.report_controller or not self.medicine_controller:
            return
        from datetime import datetime, timedelta
        medicines = self.medicine_controller.get_all_medicines()
        if rtype == "low_stock":
            filtered = [m for m in medicines if 0 < m.quantity <= (m.min_stock_level or 10)]
        elif rtype == "expiry":
            cutoff = datetime.now().date() + timedelta(days=30)
            filtered = [m for m in medicines if m.expiry_date and m.expiry_date <= cutoff]
        else:
            filtered = medicines
        rows = []
        for m in filtered:
            status = "In Stock"
            if m.quantity <= 0:
                status = "Out of Stock"
            elif m.quantity <= (m.min_stock_level or 10):
                status = "Low Stock"
            if m.expiry_date and m.expiry_date < datetime.now().date():
                status = "Expired"
            expiry_str = m.expiry_date.strftime("%Y-%m-%d") if m.expiry_date else ""
            rows.append([
                m.name, m.brand or "", m.category or "", str(m.quantity),
                str(m.min_stock_level or 10),
                f"Rs. {m.purchase_price:.2f}" if m.purchase_price else "",
                f"Rs. {m.sale_price:.2f}" if m.sale_price else "",
                expiry_str, status,
            ])
        if rows:
            self.inventory_table.set_data(rows)
        else:
            self.inventory_table.clear_data()

    def _export_inventory(self, fmt):
        if self.report_controller:
            self.report_controller.generate_inventory_report()
            MessageDialog("Export", f"Inventory report exported as {fmt.upper()}", "success", self).exec()

    def _generate_financial(self):
        if not self.report_controller:
            return
        from_date = self.fin_from.date().toPython()
        to_date = self.fin_to.date().toPython()
        result = self.report_controller.generate_profit_loss(from_date, to_date)
        if result:
            self.revenue_card.findChild(QLabel, "cardValue").setText(
                f"Rs. {result.get('total_revenue', 0):,.2f}"
            )
            self.profit_card.findChild(QLabel, "cardValue").setText(
                f"Rs. {result.get('gross_profit', 0):,.2f}"
            )
            self.margin_card.findChild(QLabel, "cardValue").setText(
                f"{result.get('profit_margin', 0):.1f}%"
            )
            self.expense_card.findChild(QLabel, "cardValue").setText(
                f"Rs. {result.get('total_purchases', 0):,.2f}"
            )
            self.fin_table.set_data([
                ["Total Revenue", f"Rs. {result.get('total_revenue', 0):,.2f}"],
                ["Gross Profit", f"Rs. {result.get('gross_profit', 0):,.2f}"],
                ["Profit Margin", f"{result.get('profit_margin', 0):.1f}%"],
                ["Total Purchases", f"Rs. {result.get('total_purchases', 0):,.2f}"],
                ["Total Sales", f"Rs. {result.get('total_sales', 0):,.2f}"],
                ["Total Discounts", f"Rs. {result.get('total_discounts', 0):,.2f}"],
                ["Total Taxes", f"Rs. {result.get('total_taxes', 0):,.2f}"],
            ])

    def _export_financial(self, fmt):
        if self.report_controller:
            from_date = self.fin_from.date().toPython()
            to_date = self.fin_to.date().toPython()
            self.report_controller.generate_financial_report(from_date, to_date)
            MessageDialog("Export", f"Financial report exported as {fmt.upper()}", "success", self).exec()

    def _generate_supplier(self):
        if not self.report_controller or not self.supplier_controller:
            return
        suppliers = self.supplier_controller.get_all_suppliers()
        rows = []
        for s in suppliers:
            total_purchases = 0
            total_amount = 0.0
            last_purchase = ""
            if hasattr(s, "purchases"):
                total_purchases = len(s.purchases)
                total_amount = sum(p.total_amount or 0 for p in s.purchases)
                if s.purchases:
                    dates = [p.order_date for p in s.purchases if p.order_date]
                    if dates:
                        last_purchase = max(dates).strftime("%Y-%m-%d")
            rows.append([
                s.name,
                s.contact_number or "",
                s.email or "",
                s.contact_number or "",
                "",
                str(total_purchases),
                f"Rs. {total_amount:.2f}",
                last_purchase,
            ])
        if rows:
            self.supplier_table.set_data(rows)
        else:
            self.supplier_table.clear_data()

    def _export_supplier(self, fmt):
        if self.report_controller:
            self.report_controller.generate_supplier_report()
            MessageDialog("Export", f"Supplier report exported as {fmt.upper()}", "success", self).exec()

    def generate_report(self):
        pass

    def preview(self):
        pass

    def export(self):
        pass

    def refresh(self):
        pass

    def apply_styles(self):
        from app.views.components.styles import theme_colors, primary_3d_button, primary_3d_button_hover, primary_3d_button_pressed, secondary_button, secondary_button_hover, menu_style, menu_item_selected
        c = theme_colors(getattr(self, "is_dark", False))
        p = c["p"]
        self.setStyleSheet(f"""
            QFrame#reportView {{ background-color: {c['bg']}; }}
            QFrame#reportSidebar {{
                background-color: {c['surface']}; border-right: 1px solid {c['border']};
            }}
            QLabel#sidebarTitle {{
                color: {c['text']}; font-size: 12px; font-weight: bold; background: transparent;
                padding: 0px 8px;
            }}
            QPushButton#reportTypeBtn {{
                background-color: transparent; color: {c['text_muted']}; border: none;
                border-radius: 8px; padding: 8px 16px; font-size: 12px; text-align: left;
            }}
            QPushButton#reportTypeBtn:hover {{
                background-color: {c['hover']}; color: {c['text']};
            }}
            QPushButton#reportTypeBtn:checked {{
                background-color: {c['hover']}; color: {p}; font-weight: bold;
            }}
            QFrame#reportContent {{ background-color: {c['bg']}; }}
            QFrame#reportPage {{ background-color: transparent; }}
            QLabel#pageTitle {{ color: {c['text']}; font-size: 20px; font-weight: bold; background: transparent; }}
            QComboBox#reportCombo {{
                background-color: {c['input_bg']}; color: {c['input_text']}; border: 1px solid {c['border']};
                border-radius: 8px; padding: 6px 12px; font-size: 11px;
            }}
            QComboBox#reportCombo:focus {{ border: 2px solid {p}; }}
            QDateEdit#reportDate {{
                background-color: {c['input_bg']}; color: {c['input_text']}; border: 1px solid {c['border']};
                border-radius: 8px; padding: 4px 8px; font-size: 11px;
            }}
            QDateEdit#reportDate:focus {{ border: 2px solid {p}; }}
            QPushButton#primaryBtn {{
                {primary_3d_button(p, c['p_light'], c['p_dark'], radius=8)}
            }}
            QPushButton#primaryBtn:hover {{ {primary_3d_button_hover(c['p_light'], p)} }}
            QPushButton#primaryBtn:pressed {{ {primary_3d_button_pressed(c['p_dark'])} }}
            QPushButton#secondaryBtn {{
                {secondary_button(c, radius=8)}
            }}
            QPushButton#secondaryBtn:hover {{ {secondary_button_hover(c)} }}
            QPushButton#warningBtn {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #FBBF24, stop:0.3 #F59E0B, stop:1 #D97706);
                color: #FFFFFF; border: none;
                border-top: 1px solid #FCD34D;
                border-radius: 8px; padding: 8px 16px; font-size: 12px; font-weight: bold;
            }}
            QPushButton#warningBtn:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #FCD34D, stop:0.3 #FBBF24, stop:1 #F59E0B);
            }}
            QPushButton#warningBtn:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #D97706, stop:1 #B45309);
                padding-top: 2px;
            }}
        """)

    def update_theme(self, is_dark):
        self.is_dark = is_dark
        self.apply_styles()
        for t in [self.sales_table, self.inventory_table, self.fin_table, self.supplier_table]:
            t.update_theme(is_dark)
