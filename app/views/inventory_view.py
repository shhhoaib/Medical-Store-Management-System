from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QComboBox, QWidget, QScrollArea, QSizePolicy, QDialog,
    QTableWidget, QTableWidgetItem, QHeaderView
)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QFont

from app.views.components.tables import DataTable
from app.views.components.dialogs import MessageDialog


class InventoryView(QFrame):
    def __init__(self, medicine_controller, batch_controller=None, parent=None):
        super().__init__(parent)
        self.medicine_controller = medicine_controller
        self.batch_controller = batch_controller
        self.is_dark = False
        self.build_ui()

    def build_ui(self):
        self.setObjectName("inventoryView")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        header = QHBoxLayout()
        title = QLabel("Inventory Management")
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
        self.search_input.setPlaceholderText("🔍 Search medicines...")
        self.search_input.setFixedHeight(38)
        self.search_input.setMinimumWidth(250)
        self.search_input.textChanged.connect(self._on_search)
        toolbar.addWidget(self.search_input)

        self.filter_combo = QComboBox()
        self.filter_combo.setObjectName("filterCombo")
        self.filter_combo.addItems(["All", "Low Stock", "Out of Stock", "Expired", "Expiring Soon"])
        self.filter_combo.setFixedHeight(38)
        self.filter_combo.currentTextChanged.connect(self._on_filter)
        toolbar.addWidget(self.filter_combo)

        toolbar.addStretch()

        self.batch_btn = QPushButton("📦 View Batches")
        self.batch_btn.setObjectName("secondaryBtn")
        self.batch_btn.setFixedHeight(38)
        self.batch_btn.setCursor(Qt.PointingHandCursor)
        self.batch_btn.clicked.connect(self._view_batches)
        toolbar.addWidget(self.batch_btn)

        layout.addLayout(toolbar)

        headers = ["Name", "Category", "Qty", "Min Stock", "Sale Price", "Expiry", "Status"]
        self.table = DataTable(headers)

        summary_row = QHBoxLayout()
        summary_row.setSpacing(16)
        self.total_label = QLabel("Total Items: 0")
        self.total_label.setObjectName("summaryLabel")
        summary_row.addWidget(self.total_label)
        self.low_stock_label = QLabel("Low Stock: 0")
        self.low_stock_label.setObjectName("summaryLabel")
        summary_row.addWidget(self.low_stock_label)
        self.out_label = QLabel("Out of Stock: 0")
        self.out_label.setObjectName("summaryLabel")
        summary_row.addWidget(self.out_label)
        self.expired_label = QLabel("Expired: 0")
        self.expired_label.setObjectName("summaryLabel")
        summary_row.addWidget(self.expired_label)
        summary_row.addStretch()
        layout.addLayout(summary_row)

        layout.addWidget(self.table, 1)
        self.apply_styles()

    def _view_batches(self):
        from datetime import datetime
        rows = []
        if self.batch_controller:
            rows = self.batch_controller.get_batches_with_medicine()
        dialog = BatchDialog(rows, self)
        dialog.exec()

    def load_data(self):
        if not self.medicine_controller:
            return
        medicines = self.medicine_controller.get_all_medicines()
        self._all_medicines = medicines
        self._populate_table(medicines)
        self._update_summary(medicines)

    def _populate_table(self, medicines):
        if not medicines:
            self.table.clear_data()
            return
        rows = []
        for m in medicines:
            status = "In Stock"
            if m.quantity <= 0:
                status = "Out of Stock"
            elif m.quantity <= (m.min_stock_level or 10):
                status = "Low Stock"
            if m.expiry_date and m.expiry_date < QDate.currentDate().toPython():
                status = "Expired"
            expiry_str = m.expiry_date.strftime("%Y-%m-%d") if m.expiry_date else ""
            rows.append([
                m.name,
                m.category or "",
                str(m.quantity),
                str(m.min_stock_level or 10),
                f"Rs. {m.sale_price:.2f}" if m.sale_price else "",
                expiry_str,
                status,
            ])
        self.table.set_data(rows)

    def _update_summary(self, medicines):
        total = len(medicines)
        low = sum(1 for m in medicines if 0 < m.quantity <= (m.min_stock_level or 10))
        out = sum(1 for m in medicines if m.quantity <= 0)
        expired = sum(1 for m in medicines if m.expiry_date and m.expiry_date < QDate.currentDate().toPython())
        self.total_label.setText(f"Total Items: {total}")
        self.low_stock_label.setText(f"Low Stock: {low}")
        self.out_label.setText(f"Out of Stock: {out}")
        self.expired_label.setText(f"Expired: {expired}")

    def _on_search(self, text):
        if not hasattr(self, '_all_medicines') or not text.strip():
            self.load_data()
            return
        filtered = [m for m in self._all_medicines
                     if text.lower() in m.name.lower()
                     or (m.category and text.lower() in m.category.lower())
                     or (m.brand and text.lower() in m.brand.lower())]
        self._populate_table(filtered)

    def _on_filter(self, filter_text):
        if not hasattr(self, '_all_medicines'):
            self.load_data()
            return
        if filter_text == "All":
            self._populate_table(self._all_medicines)
            return
        today = QDate.currentDate().toPython()
        from datetime import timedelta
        if filter_text == "Low Stock":
            filtered = [m for m in self._all_medicines if 0 < m.quantity <= (m.min_stock_level or 10)]
        elif filter_text == "Out of Stock":
            filtered = [m for m in self._all_medicines if m.quantity <= 0]
        elif filter_text == "Expired":
            filtered = [m for m in self._all_medicines if m.expiry_date and m.expiry_date < today]
        elif filter_text == "Expiring Soon":
            cutoff = today + timedelta(days=30)
            filtered = [m for m in self._all_medicines if m.expiry_date and today <= m.expiry_date <= cutoff]
        else:
            filtered = self._all_medicines
        self._populate_table(filtered)

    def refresh(self):
        self.load_data()

    def apply_styles(self):
        from app.views.components.styles import theme_colors, secondary_button, secondary_button_hover, input_style, input_focus
        c = theme_colors(getattr(self, "is_dark", False))
        self.setStyleSheet(f"""
            QFrame#inventoryView {{ background-color: {c['bg']}; }}
            QLabel#pageTitle {{ color: {c['text']}; font-size: 22px; font-weight: bold; background: transparent; }}
            QLineEdit#toolSearch {{
                {input_style(c, radius=8)}
            }}
            QLineEdit#toolSearch:focus {{ {input_focus(c)} }}
            QComboBox#filterCombo {{
                background-color: {c['input_bg']}; color: {c['input_text']}; border: 1px solid {c['border']};
                border-radius: 8px; padding: 6px 10px; font-size: 11px; min-width: 140px;
            }}
            QLabel#summaryLabel {{
                color: {c['text_muted']}; font-size: 12px; font-weight: bold; background: transparent;
                padding: 6px 12px; border: 1px solid {c['border']}; border-radius: 8px;
            }}
            QPushButton#secondaryBtn {{
                {secondary_button(c, radius=8)}
            }}
            QPushButton#secondaryBtn:hover {{ {secondary_button_hover(c)} }}
        """)

    def update_theme(self, is_dark):
        self.is_dark = is_dark
        self.apply_styles()
        self.table.update_theme(is_dark)


class BatchDialog(QDialog):
    def __init__(self, rows, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Medicine Batches & Expiry")
        self.setModal(True)
        self.resize(720, 480)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.rows = rows
        self.is_dark = getattr(parent, "is_dark", False) if parent else False
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        title = QLabel("Batch-Level Stock & Expiry (SKU level)")
        tf = QFont()
        tf.setPointSize(14)
        tf.setBold(True)
        title.setFont(tf)
        layout.addWidget(title)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "Medicine", "Batch #", "Expiry", "Days Left", "Qty", "Status"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table, 1)

        self._populate()

        bottom = QHBoxLayout()
        bottom.addStretch()
        close_btn = QPushButton("Close")
        close_btn.setFixedHeight(34)
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.clicked.connect(self.accept)
        bottom.addWidget(close_btn)
        layout.addLayout(bottom)
        self.apply_styles()

    def _populate(self):
        from datetime import date
        today = date.today()
        self.table.setRowCount(len(self.rows))
        for r, row in enumerate(self.rows):
            expiry = row.get("expiry_date")
            if expiry:
                days_left = (expiry - today).days
                expiry_str = expiry.strftime("%Y-%m-%d")
            else:
                days_left = ""
                expiry_str = ""
            qty = row.get("quantity") or 0
            if expiry and expiry < today:
                status = "Expired"
            elif isinstance(days_left, int) and days_left <= 30:
                status = "Expiring Soon"
            elif qty <= 0:
                status = "Depleted"
            else:
                status = "OK"
            for c, val in enumerate([
                row.get("medicine_name", ""),
                row.get("batch_number", ""),
                expiry_str,
                str(days_left) if isinstance(days_left, int) else "",
                str(qty),
                status,
            ]):
                item = QTableWidgetItem(str(val))
                if c == 5:
                    if status == "Expired":
                        item.setForeground(Qt.darkRed)
                    elif status == "Expiring Soon":
                        item.setForeground(Qt.darkYellow)
                    elif status == "OK":
                        item.setForeground(Qt.darkGreen)
                self.table.setItem(r, c, item)

    def apply_styles(self):
        from app.views.components.styles import theme_colors
        c = theme_colors(getattr(self, "is_dark", False))
        self.setStyleSheet(f"""
            QDialog {{ background-color: {c['bg']}; }}
            QLabel {{ color: {c['text']}; background: transparent; }}
            QTableWidget {{
                background-color: {c['surface']}; color: {c['text']};
                border: 1px solid {c['border']}; border-radius: 8px;
                gridline-color: {c['border']};
            }}
            QTableWidget::item {{ color: {c['text']}; }}
            QHeaderView::section {{
                background-color: {c['hover']}; color: {c['text']};
                border: none; border-bottom: 1px solid {c['border']};
                padding: 6px; font-weight: bold;
            }}
            QPushButton {{
                background-color: {c['p']}; color: white; border: none;
                border-radius: 8px; font-weight: bold;
            }}
            QPushButton:hover {{ background-color: {c['p_light']}; }}
        """)