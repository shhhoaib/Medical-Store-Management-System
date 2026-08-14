from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QComboBox, QMenu, QSizePolicy, QHeaderView, QAbstractItemView
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QAction, QColor

from app.views.components.tables import DataTable
from app.views.components.dialogs import MedicineFormDialog, ConfirmDialog


class MedicineView(QFrame):
    def __init__(self, medicine_controller, parent=None):
        super().__init__(parent)
        self.medicine_controller = medicine_controller
        self.is_dark = False
        self.build_ui()

    def build_ui(self):
        self.setObjectName("medicineView")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        header = QHBoxLayout()
        title = QLabel("Medicines")
        title.setObjectName("pageTitle")
        tf = QFont()
        tf.setPointSize(22)
        tf.setBold(True)
        title.setFont(tf)
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)

        toolbar = QHBoxLayout()
        toolbar.setSpacing(12)

        self.search_input = QLineEdit()
        self.search_input.setObjectName("toolSearch")
        self.search_input.setPlaceholderText("🔍 Search by name, brand, barcode...")
        self.search_input.setFixedHeight(38)
        self.search_input.setMinimumWidth(280)
        self.search_input.textChanged.connect(self._on_search)
        toolbar.addWidget(self.search_input)

        self.category_filter = QComboBox()
        self.category_filter.setObjectName("categoryFilter")
        self.category_filter.setFixedHeight(38)
        self.category_filter.setMinimumWidth(160)
        self.category_filter.addItem("All Categories")
        self.category_filter.currentTextChanged.connect(self._on_category_change)
        toolbar.addWidget(self.category_filter)

        toolbar.addStretch()

        self.add_btn = QPushButton("➕ Add Medicine")
        self.add_btn.setObjectName("primaryBtn")
        self.add_btn.setFixedHeight(38)
        self.add_btn.setCursor(Qt.PointingHandCursor)
        self.add_btn.clicked.connect(self.add_medicine)
        toolbar.addWidget(self.add_btn)

        self.export_btn = QPushButton("📥 Export")
        self.export_btn.setObjectName("secondaryBtn")
        self.export_btn.setFixedHeight(38)
        self.export_btn.setCursor(Qt.PointingHandCursor)
        self.export_btn.clicked.connect(self.export_medicines)
        toolbar.addWidget(self.export_btn)

        layout.addLayout(toolbar)

        headers = [
            "ID", "Name", "Category", "Company", "Dosage", "Strength",
            "Qty", "Unit Price", "Pack Price",
            "Sale Price", "Expiry", "Status"
        ]
        self.table = DataTable(headers)
        self.table.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.table.customContextMenuRequested.connect(self._show_context_menu)
        layout.addWidget(self.table, 1)

        self.status_bar = QLabel("Total: 0 medicines")
        self.status_bar.setObjectName("statusBar")
        layout.addWidget(self.status_bar)

        self.apply_styles()

    def load_data(self):
        self.load_categories()
        self.load_medicines()

    def load_categories(self):
        if not self.medicine_controller:
            return
        current = self.category_filter.currentText()
        self.category_filter.blockSignals(True)
        self.category_filter.clear()
        self.category_filter.addItem("All Categories")
        cats = self.medicine_controller.get_categories()
        for c in cats:
            self.category_filter.addItem(c)
        idx = self.category_filter.findText(current)
        if idx >= 0:
            self.category_filter.setCurrentIndex(idx)
        self.category_filter.blockSignals(False)

    def load_medicines(self):
        if not self.medicine_controller:
            return
        medicines = self.medicine_controller.get_all_medicines()
        self._populate_table(medicines)

    def _populate_table(self, medicines):
        if not medicines:
            self.table.clear_data()
            self.status_bar.setText("Total: 0 medicines")
            return

        rows = []
        for m in medicines:
            expiry = m.expiry_date.strftime("%Y-%m-%d") if m.expiry_date else "N/A"
            qty = m.quantity or 0
            if qty == 0:
                status = "Out of Stock"
            elif qty <= (m.min_stock_level or 0):
                status = "Low Stock"
            else:
                status = "In Stock"
            rows.append([
                m.medicine_id, m.name, m.category or "", m.company or "",
                m.dosage_form or "", m.strength or "",
                qty, m.price_per_unit or 0, m.price_per_pack or 0,
                m.sale_price or 0, expiry, status
            ])

        self.table.set_data(rows)
        self.table.filter_input.hide()
        self.table.export_btn.hide()
        self.status_bar.setText(f"Total: {len(rows)} medicines")

    def search_medicines(self, text):
        if not self.medicine_controller or not text.strip():
            self.load_medicines()
            return
        results = self.medicine_controller.search_medicines(text)
        self._populate_table(results)

    def filter_by_category(self, category):
        if not self.medicine_controller:
            return
        if category == "All Categories":
            self.load_medicines()
            return
        results = self.medicine_controller.filter_by_category(category)
        self._populate_table(results)

    def _on_search(self, text):
        self.search_medicines(text)

    def _on_category_change(self, category):
        self.filter_by_category(category)

    def add_medicine(self):
        dialog = MedicineFormDialog(parent=self)
        if dialog.exec():
            data = dialog.get_data()
            if self.medicine_controller:
                mapped = {
                    "name": data.get("name"),
                    "category": data.get("category"),
                    "generic_name": data.get("generic_name"),
                    "brand": data.get("brand"),
                    "company": data.get("company"),
                    "manufacturer": data.get("manufacturer"),
                    "dosage_form": data.get("dosage_form"),
                    "strength": data.get("strength"),
                    "unit_type": data.get("unit_type"),
                    "pack_size": data.get("pack_size") or 1,
                    "price_per_unit": data.get("price_per_unit"),
                    "price_per_pack": data.get("price_per_pack"),
                    "purchase_price": data.get("purchase_price"),
                    "sale_price": data.get("sale_price"),
                    "min_stock_level": data.get("min_stock_level"),
                    "quantity": data.get("quantity") or 0,
                    "batch_number": data.get("batch_number"),
                    "barcode": data.get("barcode"),
                    "storage_instructions": data.get("storage_instructions"),
                    "manufacturing_date": data.get("manufacturing_date"),
                    "expiry_date": data.get("expiry_date"),
                }
                self.medicine_controller.add_medicine(mapped)
            self.load_medicines()
            self.load_categories()

    def edit_medicine(self):
        row = self.table.get_selected_row()
        if not row:
            return
        mid = row.get("ID")
        if not mid:
            return
        med = self.medicine_controller.get_medicine(int(mid)) if self.medicine_controller else None
        if not med:
            return
        dialog = MedicineFormDialog(
            {
                "name": med.name,
                "generic_name": med.generic_name or "",
                "brand": med.brand or "",
                "category": med.category or "",
                "company": med.company or "",
                "manufacturer": med.manufacturer or "",
                "dosage_form": med.dosage_form or "",
                "strength": med.strength or "",
                "unit_type": med.unit_type or "",
                "pack_size": str(med.pack_size or ""),
                "price_per_unit": str(med.price_per_unit or ""),
                "price_per_pack": str(med.price_per_pack or ""),
                "purchase_price": str(med.purchase_price or ""),
                "sale_price": str(med.sale_price or ""),
                "min_stock_level": str(med.min_stock_level or ""),
                "quantity": str(med.quantity or ""),
                "batch_number": med.batch_number or "",
                "barcode": med.barcode or "",
                "storage_instructions": med.storage_instructions or "",
                "manufacturing_date": med.manufacturing_date.strftime("%Y-%m-%d") if med.manufacturing_date else "",
                "expiry_date": med.expiry_date.strftime("%Y-%m-%d") if med.expiry_date else "",
            },
            parent=self
        )
        if dialog.exec():
            data = dialog.get_data()
            mapped = {
                "name": data.get("name"),
                "generic_name": data.get("generic_name"),
                "brand": data.get("brand"),
                "category": data.get("category"),
                "company": data.get("company"),
                "manufacturer": data.get("manufacturer"),
                "dosage_form": data.get("dosage_form"),
                "strength": data.get("strength"),
                "unit_type": data.get("unit_type"),
                "pack_size": data.get("pack_size") or 1,
                "price_per_unit": data.get("price_per_unit"),
                "price_per_pack": data.get("price_per_pack"),
                "purchase_price": data.get("purchase_price"),
                "sale_price": data.get("sale_price"),
                "min_stock_level": data.get("min_stock_level"),
                "quantity": data.get("quantity"),
                "batch_number": data.get("batch_number"),
                "barcode": data.get("barcode"),
                "storage_instructions": data.get("storage_instructions"),
                "manufacturing_date": data.get("manufacturing_date"),
                "expiry_date": data.get("expiry_date"),
            }
            self.medicine_controller.update_medicine(int(mid), mapped)
            self.load_medicines()

    def delete_medicine(self):
        row = self.table.get_selected_row()
        if not row:
            return
        mid = row.get("ID")
        name = row.get("Name", "")
        if not mid:
            return
        confirmed = ConfirmDialog.show_confirm(
            "Delete Medicine",
            f"Are you sure you want to delete '{name}'?",
            "danger",
            self
        )
        if confirmed and self.medicine_controller:
            self.medicine_controller.delete_medicine(int(mid))
            self.load_medicines()

    def export_medicines(self):
        self.table._export_csv()

    def _show_context_menu(self, pos):
        item = self.table.table.itemAt(pos)
        if not item:
            return
        menu = QMenu(self)
        menu.setObjectName("contextMenu")

        edit_action = QAction("✏️ Edit", self)
        edit_action.triggered.connect(self.edit_medicine)
        menu.addAction(edit_action)

        delete_action = QAction("🗑️ Delete", self)
        delete_action.triggered.connect(self.delete_medicine)
        menu.addAction(delete_action)

        menu.exec(self.table.table.viewport().mapToGlobal(pos))

    def refresh(self):
        self.load_data()

    def apply_styles(self):
        from app.views.components.styles import theme_colors, primary_3d_button, primary_3d_button_hover, primary_3d_button_pressed, secondary_button, secondary_button_hover, input_style, input_focus, menu_style, menu_item_selected
        c = theme_colors(getattr(self, "is_dark", False))
        p = c["p"]
        self.setStyleSheet(f"""
            QFrame#medicineView {{ background-color: {c['bg']}; }}
            QLabel#pageTitle {{ color: {c['text']}; font-size: 24px; font-weight: bold; background: transparent; }}
            QLineEdit#toolSearch {{
                {input_style(c)}
            }}
            QLineEdit#toolSearch:focus {{ {input_focus(c)} }}
            QComboBox#categoryFilter {{
                background-color: {c['input_bg']}; color: {c['input_text']}; border: 1px solid {c['border']};
                border-radius: 10px; padding: 6px 14px; font-size: 12px; min-height: 24px;
            }}
            QComboBox#categoryFilter:focus {{ {input_focus(c)} }}
            QComboBox#categoryFilter::drop-down {{ border: none; width: 28px; }}
            QPushButton#primaryBtn {{
                {primary_3d_button(p, c['p_light'], c['p_dark'], radius=10, padding="8px 20px", font_size=13)}
            }}
            QPushButton#primaryBtn:hover {{ {primary_3d_button_hover(c['p_light'], p)} }}
            QPushButton#primaryBtn:pressed {{ {primary_3d_button_pressed(c['p_dark'])} }}
            QPushButton#secondaryBtn {{
                {secondary_button(c, radius=10, padding="8px 20px", font_size=13)}
            }}
            QPushButton#secondaryBtn:hover {{ {secondary_button_hover(c)} }}
            QLabel#statusBar {{
                color: #94A3B8; font-size: 12px; background: transparent; padding: 6px 0px;
            }}
            QMenu#contextMenu {{
                {menu_style(c, radius=12, padding="6px")}
            }}
            QMenu#contextMenu::item {{
                padding: 10px 28px; border-radius: 6px; font-size: 12px;
            }}
            QMenu#contextMenu::item:selected {{ {menu_item_selected(c)} }}
        """)

    def update_theme(self, is_dark):
        self.is_dark = is_dark
        self.apply_styles()
        self.table.update_theme(is_dark)
