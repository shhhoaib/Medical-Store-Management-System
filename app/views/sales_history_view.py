from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QDateEdit, QWidget
)
from PySide6.QtCore import Qt, QDate, Signal
from PySide6.QtGui import QFont

from app.views.components.tables import DataTable
from app.views.components.dialogs import MessageDialog


class SalesHistoryView(QFrame):
    invoice_edit_requested = Signal(str)

    def __init__(self, sale_controller, parent=None):
        super().__init__(parent)
        self.sale_controller = sale_controller
        self.is_dark = False
        self.build_ui()

    def build_ui(self):
        self.setObjectName("salesHistoryView")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        header = QHBoxLayout()
        title = QLabel("Sales History")
        title.setObjectName("pageTitle")
        tf = QFont()
        tf.setPointSize(22)
        tf.setBold(True)
        title.setFont(tf)
        header.addWidget(title)
        header.addStretch()

        self.refresh_btn = QPushButton("🔄 Refresh")
        self.refresh_btn.setObjectName("secondaryBtn")
        self.refresh_btn.setFixedHeight(38)
        self.refresh_btn.setCursor(Qt.PointingHandCursor)
        self.refresh_btn.clicked.connect(self.load_data)
        header.addWidget(self.refresh_btn)
        layout.addLayout(header)

        toolbar = QHBoxLayout()
        toolbar.setSpacing(12)

        self.search_input = QLineEdit()
        self.search_input.setObjectName("toolSearch")
        self.search_input.setPlaceholderText("🔍 Search invoice, customer, cashier, item...")
        self.search_input.setFixedHeight(38)
        self.search_input.setMinimumWidth(220)
        self.search_input.textChanged.connect(self._on_search)
        toolbar.addWidget(self.search_input)

        self.from_date = QDateEdit()
        self.from_date.setObjectName("dateFilter")
        self.from_date.setCalendarPopup(True)
        self.from_date.setDate(QDate.currentDate().addDays(-30))
        self.from_date.setFixedHeight(38)
        toolbar.addWidget(QLabel("From:"))
        toolbar.addWidget(self.from_date)

        self.to_date = QDateEdit()
        self.to_date.setObjectName("dateFilter")
        self.to_date.setCalendarPopup(True)
        self.to_date.setDate(QDate.currentDate())
        self.to_date.setFixedHeight(38)
        toolbar.addWidget(QLabel("To:"))
        toolbar.addWidget(self.to_date)

        filter_btn = QPushButton("Filter")
        filter_btn.setObjectName("primaryBtn")
        filter_btn.setFixedHeight(38)
        filter_btn.setCursor(Qt.PointingHandCursor)
        filter_btn.clicked.connect(self._filter_by_date)
        toolbar.addWidget(filter_btn)

        toolbar.addStretch()
        layout.addLayout(toolbar)

        headers = ["Invoice #", "Day", "Date", "Time", "Customer", "Cashier", "Items", "Subtotal", "Discount", "Tax", "Total", "Payment", "Status"]
        self.table = DataTable(headers)

        summary_row = QHBoxLayout()
        summary_row.setSpacing(16)
        self.total_sales_label = QLabel("Total Sales: 0")
        self.total_sales_label.setObjectName("summaryLabel")
        summary_row.addWidget(self.total_sales_label)
        self.total_revenue_label = QLabel("Total Revenue: Rs. 0.00")
        self.total_revenue_label.setObjectName("summaryLabel")
        summary_row.addWidget(self.total_revenue_label)
        summary_row.addStretch()
        layout.addLayout(summary_row)

        layout.addWidget(self.table, 1)
        self.table.table.cellDoubleClicked.connect(self._on_row_double_click)
        self.apply_styles()

    def _on_row_double_click(self, row, col):
        if 0 <= row < self.table.table.rowCount():
            item = self.table.table.item(row, 0)
            if item and item.text():
                self.invoice_edit_requested.emit(item.text())

    def load_data(self):
        if not self.sale_controller:
            return
        from datetime import datetime, timedelta
        start = datetime.now() - timedelta(days=365)
        end = datetime.now()
        sales = self.sale_controller.get_sales_by_date_range(start, end)
        self._all_sales = sales
        self._populate_table(sales)
        self._update_summary(sales)

    def _populate_table(self, sales):
        if not sales:
            self.table.clear_data()
            return
        rows = []
        for s in sales:
            customer_name = s.customer.name if s.customer else "Walk-in"
            cashier = ""
            if s.user:
                cashier = s.user.full_name or s.user.username
            day_str = ""
            date_str = ""
            time_str = ""
            if s.sale_date:
                date_str = s.sale_date.strftime("%Y-%m-%d")
                time_str = s.sale_date.strftime("%H:%M")
                day_str = s.sale_date.strftime("%A")
            items_text = ""
            if hasattr(s, "items") and s.items:
                items_text = ", ".join(
                    f"{it.medicine.name} x{it.quantity}" if it.medicine else f"(item {it.medicine_id}) x{it.quantity}"
                    for it in s.items
                )
            items_count = len(s.items) if hasattr(s, "items") and s.items else 0
            rows.append([
                s.invoice_number or "",
                day_str,
                date_str,
                time_str,
                customer_name,
                cashier,
                items_text,
                f"Rs. {s.subtotal:.2f}" if s.subtotal else "Rs. 0.00",
                f"({s.discount_amount:.2f})" if s.discount_amount else "0.00",
                f"Rs. {s.tax_amount:.2f}" if s.tax_amount else "Rs. 0.00",
                f"Rs. {s.total_amount:.2f}" if s.total_amount else "Rs. 0.00",
                (s.payment_method or "").title(),
                s.status or "",
            ])
        self.table.set_data(rows)
        widths = [110, 90, 100, 70, 160, 120, 320, 100, 90, 100, 100, 100, 90]
        for i, w in enumerate(widths):
            self.table.set_column_width(i, w)

    def _update_summary(self, sales):
        total = len(sales)
        revenue = sum(s.total_amount or 0 for s in sales)
        self.total_sales_label.setText(f"Total Sales: {total}")
        self.total_revenue_label.setText(f"Total Revenue: Rs. {revenue:,.2f}")

    def _on_search(self, text):
        if not hasattr(self, '_all_sales') or not text.strip():
            self.load_data()
            return
        q = text.lower()
        filtered = []
        for s in self._all_sales:
            haystack = " ".join([
                s.invoice_number or "",
                s.customer.name if s.customer else "Walk-in",
                (s.user.full_name or s.user.username) if s.user else "",
                " ".join(f"{it.medicine.name}" for it in (s.items or []) if it.medicine),
            ]).lower()
            if q in haystack:
                filtered.append(s)
        self._populate_table(filtered)

    def _filter_by_date(self):
        if not hasattr(self, '_all_sales'):
            self.load_data()
            return
        from_date = self.from_date.date().toPython()
        to_date = self.to_date.date().toPython()
        filtered = [s for s in self._all_sales
                     if s.sale_date and from_date <= s.sale_date.date() <= to_date]
        self._populate_table(filtered)

    def refresh(self):
        self.load_data()

    def apply_styles(self):
        from app.views.components.styles import theme_colors, primary_3d_button, primary_3d_button_hover, primary_3d_button_pressed, secondary_button, secondary_button_hover, input_style, input_focus
        c = theme_colors(getattr(self, "is_dark", False))
        p = c["p"]
        self.setStyleSheet(f"""
            QFrame#salesHistoryView {{ background-color: {c['bg']}; }}
            QLabel#pageTitle {{ color: {c['text']}; font-size: 22px; font-weight: bold; background: transparent; }}
            QLineEdit#toolSearch {{
                {input_style(c, radius=8)}
            }}
            QLineEdit#toolSearch:focus {{ {input_focus(c)} }}
            QDateEdit#dateFilter {{
                background-color: {c['input_bg']}; color: {c['input_text']}; border: 1px solid {c['border']};
                border-radius: 8px; padding: 6px 10px; font-size: 11px;
            }}
            QDateEdit#dateFilter:focus {{ {input_focus(c)} }}
            QLabel#summaryLabel {{
                color: {c['text_muted']}; font-size: 12px; font-weight: bold; background: transparent;
                padding: 6px 12px; border: 1px solid {c['border']}; border-radius: 8px;
            }}
            QPushButton#secondaryBtn {{
                {secondary_button(c, radius=8)}
            }}
            QPushButton#secondaryBtn:hover {{ {secondary_button_hover(c)} }}
            QPushButton#primaryBtn {{
                {primary_3d_button(p, c['p_light'], c['p_dark'], radius=8)}
            }}
            QPushButton#primaryBtn:hover {{ {primary_3d_button_hover(c['p_light'], p)} }}
            QPushButton#primaryBtn:pressed {{ {primary_3d_button_pressed(c['p_dark'])} }}
        """)

    def update_theme(self, is_dark):
        self.is_dark = is_dark
        self.apply_styles()
        self.table.update_theme(is_dark)