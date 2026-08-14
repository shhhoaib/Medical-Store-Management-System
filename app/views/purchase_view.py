from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QComboBox, QTabWidget, QWidget, QMenu, QDialog, QFormLayout,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
    QDateEdit, QScrollArea, QSpinBox, QDoubleSpinBox
)
from PySide6.QtCore import Qt, QDate, Signal
from PySide6.QtGui import QFont, QAction

from app.views.components.tables import DataTable
from app.views.components.dialogs import ConfirmDialog, MessageDialog


class NewPurchaseDialog(QDialog):
    def __init__(self, medicine_controller, supplier_controller, parent=None):
        super().__init__(parent)
        self.medicine_controller = medicine_controller
        self.supplier_controller = supplier_controller
        self.items = []
        self.setWindowTitle("New Purchase Order")
        self.setModal(True)
        self.setMinimumSize(700, 550)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.build_ui()

    def build_ui(self):
        self.setObjectName("purchaseDialog")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("New Purchase Order")
        title.setObjectName("dialogTitle")
        tf = QFont()
        tf.setPointSize(16)
        tf.setBold(True)
        title.setFont(tf)
        layout.addWidget(title)

        form = QHBoxLayout()
        form.setSpacing(16)

        sup_label = QLabel("Supplier:")
        sup_label.setObjectName("fieldLabel")
        form.addWidget(sup_label)
        self.supplier_combo = QComboBox()
        self.supplier_combo.setObjectName("formCombo")
        self.supplier_combo.setMinimumWidth(200)
        form.addWidget(self.supplier_combo)

        date_label = QLabel("Date:")
        date_label.setObjectName("fieldLabel")
        form.addWidget(date_label)
        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setCalendarPopup(True)
        self.date_input.setObjectName("formDate")
        form.addWidget(self.date_input)

        po_label = QLabel("PO #:")
        po_label.setObjectName("fieldLabel")
        form.addWidget(po_label)
        self.po_label = QLabel("Auto-generated")
        self.po_label.setObjectName("formValue")
        form.addWidget(self.po_label)

        form.addStretch()
        layout.addLayout(form)

        items_label = QLabel("Items")
        items_label.setObjectName("sectionLabel")
        items_label.setFont(tf)
        layout.addWidget(items_label)

        add_row = QHBoxLayout()
        self.medicine_combo = QComboBox()
        self.medicine_combo.setObjectName("formCombo")
        self.medicine_combo.setMinimumWidth(250)
        self.medicine_combo.setPlaceholderText("Select medicine...")
        add_row.addWidget(self.medicine_combo)

        self.qty_spin = QSpinBox()
        self.qty_spin.setObjectName("formSpin")
        self.qty_spin.setRange(1, 99999)
        self.qty_spin.setValue(1)
        self.qty_spin.setPrefix("Qty: ")
        add_row.addWidget(self.qty_spin)

        self.cost_spin = QDoubleSpinBox()
        self.cost_spin.setObjectName("formSpin")
        self.cost_spin.setRange(0, 999999)
        self.cost_spin.setPrefix("Rs. ")
        self.cost_spin.setDecimals(2)
        add_row.addWidget(self.cost_spin)

        add_item_btn = QPushButton("➕ Add Item")
        add_item_btn.setObjectName("primaryBtn")
        add_item_btn.setCursor(Qt.PointingHandCursor)
        add_item_btn.clicked.connect(self._add_item)
        add_row.addWidget(add_item_btn)
        add_row.addStretch()
        layout.addLayout(add_row)

        self.items_table = QTableWidget()
        self.items_table.setObjectName("itemsTable")
        self.items_table.setColumnCount(5)
        self.items_table.setHorizontalHeaderLabels(["Medicine", "Qty", "Unit Cost", "Total", ""])
        self.items_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.items_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.items_table.verticalHeader().setVisible(False)
        self.items_table.horizontalHeader().setStretchLastSection(False)
        self.items_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.items_table.setAlternatingRowColors(True)
        layout.addWidget(self.items_table, 1)

        total_row = QHBoxLayout()
        total_row.addStretch()
        total_row.addWidget(QLabel("Total:"))
        self.total_label = QLabel("Rs. 0.00")
        self.total_label.setObjectName("totalValue")
        tf2 = QFont()
        tf2.setPointSize(16)
        tf2.setBold(True)
        self.total_label.setFont(tf2)
        total_row.addWidget(self.total_label)
        layout.addLayout(total_row)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("secondaryBtn")
        cancel_btn.setFixedSize(120, 38)
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(cancel_btn)

        save_btn = QPushButton("Create Purchase Order")
        save_btn.setObjectName("primaryBtn")
        save_btn.setFixedSize(200, 38)
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.clicked.connect(self._create)
        btn_row.addWidget(save_btn)
        layout.addLayout(btn_row)

        self._load_suppliers()
        self._load_medicines()

        self.apply_styles()

    def _load_suppliers(self):
        if not self.supplier_controller:
            return
        suppliers = self.supplier_controller.get_all_suppliers()
        for s in suppliers:
            self.supplier_combo.addItem(s.name, s.supplier_id)

    def _load_medicines(self):
        if not self.medicine_controller:
            return
        medicines = self.medicine_controller.get_all_medicines()
        for m in medicines:
            self.medicine_combo.addItem(f"{m.name} ({m.brand or 'N/A'})", m.medicine_id)

    def _add_item(self):
        mid = self.medicine_combo.currentData()
        name = self.medicine_combo.currentText()
        qty = self.qty_spin.value()
        cost = self.cost_spin.value()
        if not mid or cost <= 0:
            return
        total = qty * cost
        self.items.append({
            "medicine_id": mid,
            "name": name,
            "qty": qty,
            "cost": cost,
            "total": total,
        })
        self._update_table()

    def _update_table(self):
        self.items_table.setRowCount(0)
        self.items_table.setRowCount(len(self.items))
        total_amount = 0
        for i, item in enumerate(self.items):
            self.items_table.setItem(i, 0, QTableWidgetItem(item["name"]))
            self.items_table.setItem(i, 1, QTableWidgetItem(str(item["qty"])))
            self.items_table.setItem(i, 2, QTableWidgetItem(f"Rs. {item['cost']:.2f}"))
            self.items_table.setItem(i, 3, QTableWidgetItem(f"Rs. {item['total']:.2f}"))
            remove_btn = QPushButton("✕")
            remove_btn.setObjectName("removeBtn")
            remove_btn.setFixedSize(28, 28)
            remove_btn.clicked.connect(lambda checked, r=i: self._remove_item(r))
            self.items_table.setCellWidget(i, 4, remove_btn)
            total_amount += item["total"]
        self.items_table.setColumnWidth(0, 250)
        self.items_table.setColumnWidth(1, 60)
        self.items_table.setColumnWidth(2, 100)
        self.items_table.setColumnWidth(3, 100)
        self.items_table.setColumnWidth(4, 36)
        self.total_label.setText(f"Rs. {total_amount:.2f}")

    def _remove_item(self, row):
        if 0 <= row < len(self.items):
            self.items.pop(row)
            self._update_table()

    def _create(self):
        if not self.items:
            MessageDialog("No Items", "Add at least one item to the purchase order.", "warning", self).exec()
            return
        self.accept()

    def get_data(self):
        items_data = []
        for item in self.items:
            items_data.append({
                "medicine_id": item["medicine_id"],
                "quantity": item["qty"],
                "unit_price": item["cost"],
            })
        return {
            "supplier_id": self.supplier_combo.currentData(),
            "items": items_data,
        }

    def apply_styles(self):
        from app.views.components.styles import theme_colors, primary_3d_button, primary_3d_button_hover, primary_3d_button_pressed, secondary_button, secondary_button_hover
        c = theme_colors(False)
        p = c["p"]
        self.setStyleSheet(f"""
            QDialog#purchaseDialog {{ background-color: #FFFFFF; border-radius: 12px; }}
            QLabel#dialogTitle {{ color: #0F172A; font-size: 16px; font-weight: bold; background: transparent; }}
            QLabel#fieldLabel {{ color: #374151; font-size: 11px; font-weight: bold; background: transparent; }}
            QLabel#formValue {{ color: #64748B; font-size: 11px; background: transparent; }}
            QLabel#sectionLabel {{ color: #0F172A; font-size: 14px; font-weight: bold; background: transparent; }}
            QComboBox#formCombo {{
                background-color: #F9FAFB; color: #1E293B; border: 1px solid #E2E8F0;
                border-radius: 6px; padding: 6px 10px; font-size: 11px;
            }}
            QComboBox#formCombo:focus {{ border: 2px solid {p}; }}
            QDateEdit#formDate {{
                background-color: #F9FAFB; color: #1E293B; border: 1px solid #E2E8F0;
                border-radius: 6px; padding: 4px 8px; font-size: 11px;
            }}
            QDateEdit#formDate:focus {{ border: 2px solid {p}; }}
            QSpinBox#formSpin, QDoubleSpinBox#formSpin {{
                background-color: #F9FAFB; color: #1E293B; border: 1px solid #E2E8F0;
                border-radius: 6px; padding: 4px 8px; font-size: 11px;
            }}
            QSpinBox#formSpin:focus, QDoubleSpinBox#formSpin:focus {{ border: 2px solid {p}; }}
            QTableWidget#itemsTable {{
                background-color: #FFFFFF; alternate-background-color: #F8FAFC;
                border: 1px solid #E2E8F0; border-radius: 8px; font-size: 12px;
            }}
            QHeaderView::section {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {c['p_light']}, stop:0.3 {p}, stop:1 {c['p_dark']});
                color: #FFFFFF; padding: 6px;
                border: none; font-size: 11px; font-weight: bold;
            }}
            QLabel#totalValue {{ color: {p}; font-size: 16px; font-weight: bold; background: transparent; }}
            QPushButton#primaryBtn {{
                {primary_3d_button(p, c['p_light'], c['p_dark'], radius=8)}
            }}
            QPushButton#primaryBtn:hover {{ {primary_3d_button_hover(c['p_light'], p)} }}
            QPushButton#primaryBtn:pressed {{ {primary_3d_button_pressed(c['p_dark'])} }}
            QPushButton#secondaryBtn {{
                {secondary_button(c, radius=8)}
            }}
            QPushButton#secondaryBtn:hover {{ {secondary_button_hover(c)} }}
            QPushButton#removeBtn {{
                background-color: #FEE2E2; color: #EF4444; border: none;
                border-radius: 4px; font-size: 12px; font-weight: bold;
            }}
            QPushButton#removeBtn:hover {{ background-color: #FECACA; }}
        """)


class PurchaseView(QFrame):
    def __init__(self, purchase_controller, medicine_controller, supplier_controller, parent=None):
        super().__init__(parent)
        self.purchase_controller = purchase_controller
        self.medicine_controller = medicine_controller
        self.supplier_controller = supplier_controller
        self.current_user_id = 1
        self._all_purchases_cache = []
        self.is_dark = False
        self.build_ui()

    def build_ui(self):
        self.setObjectName("purchaseView")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        header = QHBoxLayout()
        title = QLabel("Purchases")
        title.setObjectName("pageTitle")
        tf = QFont()
        tf.setPointSize(22)
        tf.setBold(True)
        title.setFont(tf)
        header.addWidget(title)
        header.addStretch()

        self.new_po_btn = QPushButton("➕ New Purchase Order")
        self.new_po_btn.setObjectName("primaryBtn")
        self.new_po_btn.setFixedHeight(38)
        self.new_po_btn.setCursor(Qt.PointingHandCursor)
        self.new_po_btn.clicked.connect(self._new_purchase_order)
        header.addWidget(self.new_po_btn)

        self.reorder_btn = QPushButton("🔁 Auto Reorder")
        self.reorder_btn.setObjectName("reorderBtn")
        self.reorder_btn.setFixedHeight(38)
        self.reorder_btn.setCursor(Qt.PointingHandCursor)
        self.reorder_btn.clicked.connect(self._open_reorder)
        header.addWidget(self.reorder_btn)
        layout.addLayout(header)

        toolbar = QHBoxLayout()
        toolbar.setSpacing(12)

        self.search_input = QLineEdit()
        self.search_input.setObjectName("toolSearch")
        self.search_input.setPlaceholderText("🔍 Search by PO number, supplier...")
        self.search_input.setFixedHeight(38)
        self.search_input.setMinimumWidth(250)
        self.search_input.textChanged.connect(self._on_search)
        toolbar.addWidget(self.search_input)

        self.date_filter = QDateEdit()
        self.date_filter.setObjectName("dateFilter")
        self.date_filter.setCalendarPopup(True)
        self.date_filter.setDate(QDate.currentDate())
        self.date_filter.setFixedHeight(38)
        toolbar.addWidget(self.date_filter)

        filter_btn = QPushButton("Filter")
        filter_btn.setObjectName("secondaryBtn")
        filter_btn.setFixedHeight(38)
        filter_btn.clicked.connect(self._filter_by_date)
        toolbar.addWidget(filter_btn)

        toolbar.addStretch()
        layout.addLayout(toolbar)

        self.tabs = QTabWidget()
        self.tabs.setObjectName("purchaseTabs")
        self.tabs.setDocumentMode(True)

        all_tab = QFrame()
        all_tab.setObjectName("tabContent")
        all_layout = QVBoxLayout(all_tab)
        all_layout.setContentsMargins(0, 12, 0, 0)
        headers_all = ["PO #", "Supplier", "Date", "Total", "Status", "Items"]
        self.all_table = DataTable(headers_all)
        self.all_table.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.all_table.table.customContextMenuRequested.connect(
            lambda pos: self._show_context_menu(pos, self.all_table)
        )
        all_layout.addWidget(self.all_table)
        self.tabs.addTab(all_tab, "All Purchases")

        pending_tab = QFrame()
        pending_tab.setObjectName("tabContent")
        pending_layout = QVBoxLayout(pending_tab)
        pending_layout.setContentsMargins(0, 12, 0, 0)
        headers_pending = ["PO #", "Supplier", "Date", "Total", "Status", "Items"]
        self.pending_table = DataTable(headers_pending)
        self.pending_table.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.pending_table.table.customContextMenuRequested.connect(
            lambda pos: self._show_context_menu(pos, self.pending_table)
        )
        pending_layout.addWidget(self.pending_table)
        self.tabs.addTab(pending_tab, "Pending")

        layout.addWidget(self.tabs, 1)

        self.apply_styles()

    def set_current_user(self, user):
        self.current_user_id = user.user_id if hasattr(user, 'user_id') else 1

    def load_data(self):
        self.load_purchases()

    def load_purchases(self):
        if not self.purchase_controller:
            return
        all_po = self.purchase_controller.get_all_purchases()
        self._all_purchases_cache = all_po
        self._populate_table(self.all_table, all_po)

        pending = self.purchase_controller.get_pending_purchases()
        self._populate_table(self.pending_table, pending)

    def _populate_table(self, table, purchases):
        if not purchases:
            table.clear_data()
            return
        rows = []
        for p in purchases:
            supplier_name = ""
            if hasattr(p, "supplier") and p.supplier:
                supplier_name = p.supplier.name
            date_str = p.order_date.strftime("%Y-%m-%d") if p.order_date else ""
            items_count = len(p.items) if hasattr(p, "items") and p.items else 0
            rows.append([
                p.po_number or "",
                supplier_name,
                date_str,
                f"Rs. {p.total_amount:.2f}" if p.total_amount else "",
                p.status or "",
                str(items_count),
            ])
        table.set_data(rows)
        table.filter_input.hide()
        table.export_btn.hide()

    def _new_purchase_order(self):
        dialog = NewPurchaseDialog(self.medicine_controller, self.supplier_controller, self)
        if dialog.exec():
            data = dialog.get_data()
            if self.purchase_controller:
                po_data = {
                    "supplier_id": data.get("supplier_id"),
                    "user_id": self.current_user_id,
                }
                success, msg, purchase = self.purchase_controller.create_purchase_order(
                    po_data, data.get("items", [])
                )
                if success:
                    MessageDialog("Success", msg, "success", self).exec()
                else:
                    MessageDialog("Error", msg, "error", self).exec()
            self.load_purchases()

    def _open_reorder(self):
        if not self.purchase_controller:
            return
        suggestions = self.purchase_controller.get_reorder_suggestions()
        if not suggestions:
            MessageDialog("Auto Reorder", "No low-stock items need reordering. Inventory looks good!", "success", self).exec()
            return
        dialog = ReorderDialog(suggestions, self.purchase_controller, self.supplier_controller, self)
        if dialog.exec():
            self.load_purchases()

    def _receive_stock(self, table):
        row = table.get_selected_row()
        if not row:
            return
        po_number = row.get("PO #")
        if not po_number or not self.purchase_controller:
            return
        purchase = self.purchase_controller.get_purchase_by_po(po_number)
        if not purchase:
            return
        confirmed = ConfirmDialog.show_confirm(
            "Receive Stock",
            f"Mark PO '{po_number}' as received and update stock?",
            "question",
            self
        )
        if confirmed:
            self.purchase_controller.receive_stock(purchase.purchase_id)
            self.load_purchases()

    def _cancel_purchase(self, table):
        row = table.get_selected_row()
        if not row:
            return
        po_number = row.get("PO #")
        if not po_number or not self.purchase_controller:
            return
        confirmed = ConfirmDialog.show_confirm(
            "Cancel Purchase",
            f"Cancel purchase order '{po_number}'?",
            "danger",
            self
        )
        if confirmed:
            purchase = self.purchase_controller.get_purchase_by_po(po_number)
            if purchase:
                self.purchase_controller.cancel_purchase(purchase.purchase_id, "Cancelled by user")
            self.load_purchases()

    def _view_details(self, table):
        row = table.get_selected_row()
        if not row:
            return
        po_number = row.get("PO #")
        if not po_number:
            return
        purchase = self.purchase_controller.get_purchase_by_po(po_number) if self.purchase_controller else None
        if not purchase:
            return
        details = f"PO: {purchase.po_number}\n"
        details += f"Status: {purchase.status}\n"
        details += f"Total: Rs. {purchase.total_amount:.2f}\n"
        details += f"Date: {purchase.order_date}\n"
        details += "\nItems:\n"
        if hasattr(purchase, "items") and purchase.items:
            for item in purchase.items:
                med_name = item.medicine.name if item.medicine else f"ID: {item.medicine_id}"
                details += f"  - {med_name}: {item.quantity} x Rs. {item.unit_cost:.2f} = Rs. {item.total_cost:.2f}\n"
        MessageDialog("Purchase Details", details, "info", self).exec()

    def _on_search(self, text):
        if not text.strip():
            self.load_purchases()
            return
        filtered = [p for p in self._all_purchases_cache
                     if text.lower() in (p.po_number or "").lower()
                     or (hasattr(p, "supplier") and p.supplier and text.lower() in p.supplier.name.lower())]
        self._populate_table(self.all_table, filtered)

    def _filter_by_date(self):
        date = self.date_filter.date().toPython()
        filtered = [p for p in self._all_purchases_cache
                     if p.order_date and p.order_date.date() == date]
        self._populate_table(self.all_table, filtered)

    def _show_context_menu(self, pos, table):
        item = table.table.itemAt(pos)
        if not item:
            return
        menu = QMenu(self)
        menu.setObjectName("contextMenu")

        receive = QAction("📦 Receive Stock", self)
        receive.triggered.connect(lambda: self._receive_stock(table))
        menu.addAction(receive)

        details = QAction("📋 View Details", self)
        details.triggered.connect(lambda: self._view_details(table))
        menu.addAction(details)

        menu.addSeparator()

        cancel = QAction("🚫 Cancel", self)
        cancel.triggered.connect(lambda: self._cancel_purchase(table))
        menu.addAction(cancel)

        menu.exec(table.table.viewport().mapToGlobal(pos))

    def refresh(self):
        self.load_data()

    def apply_styles(self):
        from app.views.components.styles import theme_colors, primary_3d_button, primary_3d_button_hover, primary_3d_button_pressed, secondary_button, secondary_button_hover, input_style, input_focus, menu_style, menu_item_selected
        c = theme_colors(getattr(self, "is_dark", False))
        p = c["p"]
        self.setStyleSheet(f"""
            QFrame#purchaseView {{ background-color: {c['bg']}; }}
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
            QTabWidget#purchaseTabs::pane {{
                background-color: {c['surface']}; border: 1px solid {c['border']};
                border-radius: 0px 0px 12px 12px; padding: 12px;
            }}
            QTabWidget#purchaseTabs::tab-bar {{
                alignment: left;
            }}
            QTabBar::tab {{
                background-color: {c['hover']}; color: {c['text_muted']}; border: none;
                padding: 10px 24px; font-size: 12px; font-weight: bold;
                border-top-left-radius: 8px; border-top-right-radius: 8px;
                margin-right: 2px;
            }}
            QTabBar::tab:selected {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {c['p_light']}, stop:0.3 {p}, stop:1 {c['p_dark']});
                color: #FFFFFF;
            }}
            QTabBar::tab:hover:!selected {{
                background-color: {c['border']};
            }}
            QFrame#tabContent {{ background-color: transparent; }}
            QPushButton#primaryBtn {{
                {primary_3d_button(p, c['p_light'], c['p_dark'], radius=8)}
            }}
            QPushButton#primaryBtn:hover {{ {primary_3d_button_hover(c['p_light'], p)} }}
            QPushButton#primaryBtn:pressed {{ {primary_3d_button_pressed(c['p_dark'])} }}
            QPushButton#reorderBtn {{
                {primary_3d_button('#22C55E', '#4ADE80', '#15803D', radius=8)}
            }}
            QPushButton#reorderBtn:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #86EFAC, stop:0.3 #4ADE80, stop:1 #22C55E);
            }}
            QPushButton#reorderBtn:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #15803D, stop:1 #166534);
                padding-top: 2px;
            }}
            QPushButton#secondaryBtn {{
                {secondary_button(c, radius=8)}
            }}
            QPushButton#secondaryBtn:hover {{ {secondary_button_hover(c)} }}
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
        self.all_table.update_theme(is_dark)
        self.pending_table.update_theme(is_dark)


class ReorderDialog(QDialog):
    def __init__(self, suggestions, purchase_controller, supplier_controller, parent=None):
        super().__init__(parent)
        self.suggestions = suggestions
        self.purchase_controller = purchase_controller
        self.setWindowTitle("Auto Reorder")
        self.setModal(True)
        self.setMinimumSize(760, 520)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self._supplier_controller = supplier_controller
        self.build_ui()

    def build_ui(self):
        self.setObjectName("purchaseDialog")
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(14)

        title = QLabel("🔁 Reorder Suggestions")
        title.setObjectName("dialogTitle")
        tf = QFont()
        tf.setPointSize(16)
        tf.setBold(True)
        title.setFont(tf)
        root.addWidget(title)

        group_box = QLabel()
        num = len(self.suggestions)
        group_box.setText(
            f"{num} low/out-of-stock item(s) recommended for reorder. "
            f"Estimated cost: Rs. {sum(s['suggested_qty'] * s['unit_cost'] for s in self.suggestions):,.2f}"
        )
        group_box.setObjectName("fieldLabel")
        group_box.setWordWrap(True)
        root.addWidget(group_box)

        self.table = QTableWidget()
        self.table.setObjectName("reorderTable")
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(
            ["Medicine", "In Stock", "Min Stock", "Supplier", "Reorder Qty", "Unit Cost"]
        )
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setStretchLastSection(False)
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self._spinboxes = []
        for s in self.suggestions:
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(s["name"]))
            self.table.setItem(row, 1, QTableWidgetItem(str(s["quantity"])))
            self.table.setItem(row, 2, QTableWidgetItem(str(s["min_stock"])))
            self.table.setItem(row, 3, QTableWidgetItem(s["supplier_name"]))
            spin = QSpinBox()
            spin.setMinimum(1)
            spin.setMaximum(99999)
            spin.setValue(s["suggested_qty"])
            spin.valueChanged.connect(self._recalc)
            self._spinboxes.append(spin)
            self.table.setCellWidget(row, 4, spin)
            self.table.setItem(row, 5, QTableWidgetItem(f"Rs. {s['unit_cost']:.2f}"))
        root.addWidget(self.table, 1)

        total_row = QHBoxLayout()
        total_row.addStretch()
        self.total_label = QLabel("")
        self.total_label.setObjectName("grandTotalLabel")
        total_row.addWidget(self.total_label)
        root.addLayout(total_row)
        self._recalc()

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        close_btn = QPushButton("Cancel")
        close_btn.setObjectName("dialogCancelBtn")
        close_btn.setFixedSize(120, 38)
        close_btn.clicked.connect(self.reject)
        btn_row.addWidget(close_btn)

        self.create_btn = QPushButton("📦 Create Purchase Order")
        self.create_btn.setObjectName("primaryBtn")
        self.create_btn.setFixedSize(220, 38)
        self.create_btn.setCursor(Qt.PointingHandCursor)
        self.create_btn.clicked.connect(self._create_po)
        btn_row.addWidget(self.create_btn)
        root.addLayout(btn_row)

        self.apply_styles()

    def _recalc(self):
        total = 0.0
        for i, s in enumerate(self.suggestions):
            sp = self._spinboxes[i]
            total += sp.value() * s["unit_cost"]
        self.total_label.setText(f"Total Estimated: Rs. {total:,.2f}")

    def _create_po(self):
        supplier_id = None
        for s in self.suggestions:
            if s["supplier_id"]:
                supplier_id = s["supplier_id"]
                break
        if not supplier_id:
            MessageDialog(
                "Auto Reorder",
                "No supplier is on file for these items. Assign a supplier in Purchases first.",
                "warning",
                self
            ).exec()
            return

        items = []
        for i, s in enumerate(self.suggestions):
            items.append({
                "medicine_id": s["medicine_id"],
                "quantity": self._spinboxes[i].value(),
                "unit_cost": s["unit_cost"],
            })

        po_data = {"supplier_id": supplier_id, "user_id": 1}
        success, msg, purchase = self.purchase_controller.create_purchase_order(po_data, items)
        if success:
            MessageDialog("Auto Reorder", msg, "success", self).exec()
            self.accept()
        else:
            MessageDialog("Auto Reorder", msg, "error", self).exec()

    def apply_styles(self):
        from app.views.components.styles import theme_colors, primary_3d_button, primary_3d_button_hover, primary_3d_button_pressed
        c = theme_colors(False)
        p = c["p"]
        self.setStyleSheet(f"""
            QDialog#purchaseDialog {{ background-color: {c['bg']}; }}
            QLabel#dialogTitle {{ color: {c['text']}; font-size: 16px; font-weight: bold; background: transparent; }}
            QLabel#fieldLabel {{ color: {c['text_muted']}; font-size: 12px; background: transparent; }}
            QTableWidget#reorderTable {{
                background-color: {c['surface']}; alternate-background-color: {c['bg']};
                color: {c['input_text']}; border: 1px solid {c['border']}; border-radius: 10px;
                font-size: 12px;
            }}
            QTableWidget#reorderTable::item {{ padding: 6px; }}
            QHeaderView::section {{
                background-color: {c['surface']}; color: {c['text']}; border: none;
                border-bottom: 2px solid {p}; padding: 8px; font-size: 11px; font-weight: bold;
            }}
            QSpinBox {{
                background-color: {c['surface']}; color: {c['input_text']};
                border: 1px solid {c['border']}; border-radius: 6px; padding: 2px 6px;
            }}
            QLabel#grandTotalLabel {{ color: {p}; font-size: 14px; font-weight: bold; background: transparent; }}
            QPushButton#dialogCancelBtn {{
                background-color: {c['surface']}; color: {c['text_muted']}; border: 1px solid {c['border']};
                border-radius: 8px; font-size: 12px; font-weight: bold;
            }}
            QPushButton#primaryBtn {{ {primary_3d_button(p, c['p_light'], c['p_dark'], radius=8)} }}
            QPushButton#primaryBtn:hover {{ {primary_3d_button_hover(c['p_light'], p)} }}
            QPushButton#primaryBtn:pressed {{ {primary_3d_button_pressed(c['p_dark'])} }}
        """)
