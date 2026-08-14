from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QMenu, QDialog, QTableWidget, QTableWidgetItem, QHeaderView,
    QAbstractItemView
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont, QAction

from app.views.components.tables import DataTable
from app.views.components.dialogs import SupplierFormDialog, ConfirmDialog


class PurchaseHistoryDialog(QDialog):
    def __init__(self, supplier_name, purchases, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Purchase History - {supplier_name}")
        self.setModal(True)
        self.setMinimumSize(700, 400)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.build_ui(purchases)

    def build_ui(self, purchases):
        self.setObjectName("historyDialog")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        title = QLabel("Purchase History")
        title.setObjectName("dialogTitle")
        tf = QFont()
        tf.setPointSize(16)
        tf.setBold(True)
        title.setFont(tf)
        layout.addWidget(title)

        table = QTableWidget()
        table.setColumnCount(5)
        table.setHorizontalHeaderLabels(["PO #", "Date", "Total", "Status", "Items"])
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        table.verticalHeader().setVisible(False)
        table.horizontalHeader().setStretchLastSection(True)
        table.setAlternatingRowColors(True)

        for row, p in enumerate(purchases):
            table.insertRow(row)
            table.setItem(row, 0, QTableWidgetItem(p.po_number or ""))
            date_str = p.order_date.strftime("%Y-%m-%d") if p.order_date else ""
            table.setItem(row, 1, QTableWidgetItem(date_str))
            table.setItem(row, 2, QTableWidgetItem(f"Rs. {p.total_amount:.2f}" if p.total_amount else ""))
            table.setItem(row, 3, QTableWidgetItem(p.status or ""))
            count = len(p.items) if hasattr(p, "items") and p.items else 0
            table.setItem(row, 4, QTableWidgetItem(str(count)))

        layout.addWidget(table)

        close_btn = QPushButton("Close")
        close_btn.setObjectName("secondaryBtn")
        close_btn.setFixedSize(100, 36)
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn, 0, Qt.AlignRight)

        self.setStyleSheet("""
            QDialog#historyDialog { background-color: #FFFFFF; border-radius: 12px; }
            QLabel#dialogTitle { color: #0F172A; font-size: 16px; font-weight: bold; background: transparent; }
            QTableWidget {
                background-color: #FFFFFF; alternate-background-color: #F8FAFC;
                border: 1px solid #E2E8F0; border-radius: 8px; font-size: 12px;
            }
            QTableWidget::item { padding: 6px; }
            QHeaderView::section {
                background-color: #2563EB; color: #FFFFFF; padding: 8px;
                border: none; font-size: 12px; font-weight: bold;
            }
            QPushButton#secondaryBtn {
                background-color: #F1F5F9; color: #475569; border: 1px solid #E2E8F0;
                border-radius: 8px; font-size: 12px; font-weight: bold;
            }
            QPushButton#secondaryBtn:hover { background-color: #E2E8F0; }
        """)


class SupplierView(QFrame):
    def __init__(self, supplier_controller, parent=None):
        super().__init__(parent)
        self.supplier_controller = supplier_controller
        self.is_dark = False
        self.build_ui()

    def build_ui(self):
        self.setObjectName("supplierView")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        header = QHBoxLayout()
        title = QLabel("Suppliers")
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
        self.search_input.setPlaceholderText("🔍 Search by name, contact, phone...")
        self.search_input.setFixedHeight(38)
        self.search_input.setMinimumWidth(280)
        self.search_input.textChanged.connect(self._on_search)
        toolbar.addWidget(self.search_input)

        toolbar.addStretch()

        self.add_btn = QPushButton("➕ Add Supplier")
        self.add_btn.setObjectName("primaryBtn")
        self.add_btn.setFixedHeight(38)
        self.add_btn.setCursor(Qt.PointingHandCursor)
        self.add_btn.clicked.connect(self.add_supplier)
        toolbar.addWidget(self.add_btn)

        self.export_btn = QPushButton("📥 Export")
        self.export_btn.setObjectName("secondaryBtn")
        self.export_btn.setFixedHeight(38)
        self.export_btn.setCursor(Qt.PointingHandCursor)
        self.export_btn.clicked.connect(self.export_suppliers)
        toolbar.addWidget(self.export_btn)

        layout.addLayout(toolbar)

        headers = ["ID", "Name", "Contact Person", "Phone", "Email", "City", "GST", "Status"]
        self.table = DataTable(headers)
        self.table.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.table.customContextMenuRequested.connect(self._show_context_menu)
        layout.addWidget(self.table, 1)

        self.status_bar = QLabel("Total: 0 suppliers")
        self.status_bar.setObjectName("statusBar")
        layout.addWidget(self.status_bar)

        self.apply_styles()

    def load_data(self):
        self.load_suppliers()

    def load_suppliers(self):
        if not self.supplier_controller:
            return
        suppliers = self.supplier_controller.get_all_suppliers()
        self._populate_table(suppliers)

    def _populate_table(self, suppliers):
        if not suppliers:
            self.table.clear_data()
            self.status_bar.setText("Total: 0 suppliers")
            return
        rows = []
        for s in suppliers:
            rows.append([
                s.supplier_id, s.name, s.contact_person or "", s.contact_number or "",
                s.email or "", s.city or "", s.gst_number or "",
                "Active" if getattr(s, "is_active", True) else "Inactive"
            ])
        self.table.set_data(rows)
        self.table.filter_input.hide()
        self.table.export_btn.hide()
        self.status_bar.setText(f"Total: {len(rows)} suppliers")

    def search_suppliers(self, text):
        if not self.supplier_controller or not text.strip():
            self.load_suppliers()
            return
        results = self.supplier_controller.search_suppliers(text)
        self._populate_table(results)

    def _on_search(self, text):
        self.search_suppliers(text)

    def add_supplier(self):
        dialog = SupplierFormDialog(parent=self)
        if dialog.exec():
            data = dialog.get_data()
            if self.supplier_controller:
                mapped = {
                    "name": data.get("name"),
                    "contact_number": data.get("contact_number"),
                    "email": data.get("email"),
                    "address": data.get("address"),
                    "ntn_number": data.get("ntn_number"),
                }
                self.supplier_controller.add_supplier(mapped)
            self.load_suppliers()

    def edit_supplier(self):
        row = self.table.get_selected_row()
        if not row:
            return
        sid = row.get("ID")
        if not sid:
            return
        sup = self.supplier_controller.get_supplier(int(sid)) if self.supplier_controller else None
        if not sup:
            return
        dialog = SupplierFormDialog(
            {
                "name": sup.name,
                "contact_number": sup.contact_number or "",
                "email": sup.email or "",
                "address": sup.address or "",
                "ntn_number": getattr(sup, "ntn_number", "") or "",
            },
            parent=self
        )
        if dialog.exec():
            data = dialog.get_data()
            mapped = {
                "name": data.get("name"),
                "contact_number": data.get("contact_number"),
                "email": data.get("email"),
                "address": data.get("address"),
                "ntn_number": data.get("ntn_number"),
            }
            self.supplier_controller.update_supplier(int(sid), mapped)
            self.load_suppliers()

    def delete_supplier(self):
        row = self.table.get_selected_row()
        if not row:
            return
        sid = row.get("ID")
        name = row.get("Name", "")
        if not sid:
            return
        confirmed = ConfirmDialog.show_confirm(
            "Delete Supplier",
            f"Are you sure you want to delete '{name}'?",
            "danger",
            self
        )
        if confirmed and self.supplier_controller:
            self.supplier_controller.delete_supplier(int(sid))
            self.load_suppliers()

    def view_purchase_history(self):
        row = self.table.get_selected_row()
        if not row:
            return
        sid = row.get("ID")
        name = row.get("Name", "")
        if not sid or not self.supplier_controller:
            return
        purchases = self.supplier_controller.get_supplier_purchase_history(int(sid))
        dialog = PurchaseHistoryDialog(name, purchases, self)
        dialog.exec()

    def export_suppliers(self):
        self.table._export_csv()

    def _show_context_menu(self, pos):
        item = self.table.table.itemAt(pos)
        if not item:
            return
        menu = QMenu(self)
        menu.setObjectName("contextMenu")

        edit = QAction("✏️ Edit", self)
        edit.triggered.connect(self.edit_supplier)
        menu.addAction(edit)

        delete = QAction("🗑️ Delete", self)
        delete.triggered.connect(self.delete_supplier)
        menu.addAction(delete)

        menu.addSeparator()

        history = QAction("📋 View Purchase History", self)
        history.triggered.connect(self.view_purchase_history)
        menu.addAction(history)

        menu.exec(self.table.table.viewport().mapToGlobal(pos))

    def refresh(self):
        self.load_data()

    def apply_styles(self):
        from app.views.components.styles import theme_colors, primary_3d_button, primary_3d_button_hover, primary_3d_button_pressed, secondary_button, secondary_button_hover, input_style, input_focus, menu_style, menu_item_selected
        c = theme_colors(getattr(self, "is_dark", False))
        p = c["p"]
        self.setStyleSheet(f"""
            QFrame#supplierView {{ background-color: {c['bg']}; }}
            QLabel#pageTitle {{ color: {c['text']}; font-size: 22px; font-weight: bold; background: transparent; }}
            QLineEdit#toolSearch {{
                {input_style(c, radius=8)}
            }}
            QLineEdit#toolSearch:focus {{ {input_focus(c)} }}
            QPushButton#primaryBtn {{
                {primary_3d_button(p, c['p_light'], c['p_dark'], radius=8)}
            }}
            QPushButton#primaryBtn:hover {{ {primary_3d_button_hover(c['p_light'], p)} }}
            QPushButton#primaryBtn:pressed {{ {primary_3d_button_pressed(c['p_dark'])} }}
            QPushButton#secondaryBtn {{
                {secondary_button(c, radius=8)}
            }}
            QPushButton#secondaryBtn:hover {{ {secondary_button_hover(c)} }}
            QLabel#statusBar {{
                color: #94A3B8; font-size: 12px; background: transparent; padding: 4px 0px;
            }}
            QMenu#contextMenu {{
                {menu_style(c, radius=8, padding="4px")}
            }}
            QMenu#contextMenu::item {{
                padding: 8px 24px; border-radius: 4px; font-size: 12px;
            }}
            QMenu#contextMenu::item:selected {{ {menu_item_selected(c)} }}
        """)

    def update_theme(self, is_dark):
        self.is_dark = is_dark
        self.apply_styles()
        self.table.update_theme(is_dark)
