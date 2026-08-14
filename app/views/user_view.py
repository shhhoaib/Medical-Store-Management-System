from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QMenu, QHeaderView, QTableWidgetItem, QAbstractItemView
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QAction

from app.views.components.tables import DataTable
from app.views.components.dialogs import UserFormDialog, ConfirmDialog, InputDialog, MessageDialog


class UserView(QFrame):
    def __init__(self, user_controller, auth_controller, parent=None):
        super().__init__(parent)
        self.user_controller = user_controller
        self.auth_controller = auth_controller
        self.is_dark = False
        self.build_ui()

    def build_ui(self):
        self.setObjectName("userView")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        header = QHBoxLayout()
        title = QLabel("User Management")
        title.setObjectName("pageTitle")
        tf = QFont()
        tf.setPointSize(22)
        tf.setBold(True)
        title.setFont(tf)
        header.addWidget(title)
        header.addStretch()

        self.add_btn = QPushButton("➕ Add User")
        self.add_btn.setObjectName("primaryBtn")
        self.add_btn.setFixedHeight(38)
        self.add_btn.setCursor(Qt.PointingHandCursor)
        self.add_btn.clicked.connect(self.add_user)
        header.addWidget(self.add_btn)
        layout.addLayout(header)

        headers = [
            "ID", "Username", "Full Name", "Email", "Role", "Status",
            "Last Login", "Actions"
        ]
        self.table = DataTable(headers)
        self.table.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.table.customContextMenuRequested.connect(self._show_context_menu)
        layout.addWidget(self.table, 1)

        self.status_bar = QLabel("Total: 0 users")
        self.status_bar.setObjectName("statusBar")
        layout.addWidget(self.status_bar)

        self.apply_styles()

    def load_data(self):
        self.load_users()

    def load_users(self):
        if not self.user_controller:
            return
        users = self.user_controller.get_all_users()
        self._populate_table(users)

    def _populate_table(self, users):
        if not users:
            self.table.clear_data()
            self.status_bar.setText("Total: 0 users")
            return
        rows = []
        for u in users:
            last_login = u.last_login.strftime("%Y-%m-%d %H:%M") if u.last_login else "Never"
            status = "Active" if u.is_active else "Inactive"
            rows.append([
                u.user_id, u.username, getattr(u, "full_name", "") or "",
                u.email, u.role, status, last_login, "✏️ 🗑️ 🔑"
            ])
        self.table.set_data(rows)
        self.table.filter_input.hide()
        self.table.export_btn.hide()
        self.status_bar.setText(f"Total: {len(rows)} users")

    def add_user(self):
        dialog = UserFormDialog(parent=self)
        if dialog.exec():
            data = dialog.get_data()
            if self.user_controller:
                mapped = {
                    "username": data.get("username"),
                    "full_name": data.get("full_name"),
                    "email": data.get("email"),
                    "role": data.get("role", "Cashier").lower(),
                    "phone": data.get("phone"),
                    "password": data.get("password"),
                }
                success, msg, user = self.user_controller.add_user(mapped)
                if success:
                    MessageDialog("Success", msg, "success", self).exec()
                else:
                    MessageDialog("Error", msg, "error", self).exec()
            self.load_users()

    def edit_user(self):
        row = self.table.get_selected_row()
        if not row:
            return
        uid = row.get("ID")
        if not uid:
            return
        user = self.user_controller.get_user(int(uid)) if self.user_controller else None
        if not user:
            return
        dialog = UserFormDialog(
            {
                "username": user.username,
                "full_name": getattr(user, "full_name", "") or "",
                "email": user.email,
                "role": user.role.capitalize(),
                "phone": getattr(user, "phone", "") or "",
                "status": "Active" if user.is_active else "Inactive",
            },
            parent=self
        )
        if dialog.exec():
            data = dialog.get_data()
            mapped = {
                "username": data.get("username"),
                "full_name": data.get("full_name"),
                "email": data.get("email"),
                "role": data.get("role", "Cashier").lower(),
                "phone": data.get("phone"),
            }
            pwd = data.get("password")
            if pwd:
                mapped["password"] = pwd
            success, msg = self.user_controller.update_user(int(uid), mapped)
            if success:
                MessageDialog("Success", msg, "success", self).exec()
            else:
                MessageDialog("Error", msg, "error", self).exec()
            self.load_users()

    def delete_user(self):
        row = self.table.get_selected_row()
        if not row:
            return
        uid = row.get("ID")
        username = row.get("Username", "")
        if not uid:
            return
        confirmed = ConfirmDialog.show_confirm(
            "Delete User",
            f"Are you sure you want to delete user '{username}'?",
            "danger",
            self
        )
        if confirmed and self.user_controller:
            success, msg = self.user_controller.delete_user(int(uid), current_user_id=0)
            if success:
                MessageDialog("Success", msg, "success", self).exec()
            else:
                MessageDialog("Error", msg, "error", self).exec()
            self.load_users()

    def reset_password(self):
        row = self.table.get_selected_row()
        if not row:
            return
        uid = row.get("ID")
        username = row.get("Username", "")
        if not uid:
            return
        dialog = InputDialog(
            f"Reset Password - {username}",
            [{"label": "New Password", "type": "password", "required": True}],
            self
        )
        if dialog.exec() and self.auth_controller:
            values = dialog.get_values()
            new_pwd = values.get("new_password", "")
            if new_pwd:
                success, msg = self.auth_controller.reset_password(int(uid), new_pwd)
                if success:
                    MessageDialog("Success", msg, "success", self).exec()
                else:
                    MessageDialog("Error", msg, "error", self).exec()

    def _show_context_menu(self, pos):
        item = self.table.table.itemAt(pos)
        if not item:
            return
        menu = QMenu(self)
        menu.setObjectName("contextMenu")

        edit = QAction("✏️ Edit", self)
        edit.triggered.connect(self.edit_user)
        menu.addAction(edit)

        delete = QAction("🗑️ Delete", self)
        delete.triggered.connect(self.delete_user)
        menu.addAction(delete)

        menu.addSeparator()

        reset = QAction("🔑 Reset Password", self)
        reset.triggered.connect(self.reset_password)
        menu.addAction(reset)

        menu.exec(self.table.table.viewport().mapToGlobal(pos))

    def refresh(self):
        self.load_data()

    def apply_styles(self):
        from app.views.components.styles import theme_colors, primary_3d_button, primary_3d_button_hover, primary_3d_button_pressed, menu_style, menu_item_selected
        c = theme_colors(getattr(self, "is_dark", False))
        p = c["p"]
        self.setStyleSheet(f"""
            QFrame#userView {{ background-color: {c['bg']}; }}
            QLabel#pageTitle {{ color: {c['text']}; font-size: 22px; font-weight: bold; background: transparent; }}
            QPushButton#primaryBtn {{
                {primary_3d_button(p, c['p_light'], c['p_dark'], radius=8)}
            }}
            QPushButton#primaryBtn:hover {{ {primary_3d_button_hover(c['p_light'], p)} }}
            QPushButton#primaryBtn:pressed {{ {primary_3d_button_pressed(c['p_dark'])} }}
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
