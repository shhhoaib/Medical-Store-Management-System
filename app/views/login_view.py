from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QCheckBox, QSpacerItem, QSizePolicy, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QFont, QColor, QPixmap, QPainter, QLinearGradient, QBrush, QPen
import os.path


class LoginView(QFrame):
    login_successful = Signal(object)

    def __init__(self, auth_controller, parent=None):
        super().__init__(parent)
        self.auth_controller = auth_controller
        self.settings_controller = None
        self.password_visible = False
        self.build_ui()

    def set_settings_controller(self, controller):
        self.settings_controller = controller
        self._load_logo()

    def build_ui(self):
        self.setObjectName("loginView")

        outer = QHBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        left_panel = QFrame()
        left_panel.setObjectName("leftPanel")
        left_panel.setMinimumWidth(400)
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(60, 40, 60, 40)
        left_layout.setAlignment(Qt.AlignCenter)

        brand_container = QFrame()
        brand_container.setObjectName("brandContainer")
        brand_layout = QVBoxLayout(brand_container)
        brand_layout.setAlignment(Qt.AlignCenter)
        brand_layout.setSpacing(12)

        self.logo_label = QLabel("🏥")
        self.logo_label.setObjectName("brandIcon")
        icon_font = QFont()
        icon_font.setPointSize(64)
        self.logo_label.setFont(icon_font)
        self.logo_label.setAlignment(Qt.AlignCenter)
        brand_layout.addWidget(self.logo_label)

        app_name = QLabel("MedStore")
        app_name.setObjectName("appName")
        name_font = QFont()
        name_font.setPointSize(36)
        name_font.setBold(True)
        app_name.setFont(name_font)
        app_name.setAlignment(Qt.AlignCenter)
        brand_layout.addWidget(app_name)

        tagline = QLabel("Medical Store Management System")
        tagline.setObjectName("tagline")
        tag_font = QFont()
        tag_font.setPointSize(14)
        tagline.setFont(tag_font)
        tagline.setAlignment(Qt.AlignCenter)
        brand_layout.addWidget(tagline)

        left_layout.addStretch()
        left_layout.addWidget(brand_container)
        left_layout.addStretch()

        right_panel = QFrame()
        right_panel.setObjectName("rightPanel")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(60, 40, 60, 40)
        right_layout.setAlignment(Qt.AlignCenter)

        card = QFrame()
        card.setObjectName("loginCard")
        card.setMinimumWidth(400)
        card.setMaximumWidth(440)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(40)
        shadow.setOffset(0, 8)
        shadow.setColor(QColor(0, 0, 0, 40))
        card.setGraphicsEffect(shadow)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(36, 36, 36, 36)
        card_layout.setSpacing(16)

        title_label = QLabel("Welcome Back")
        title_label.setObjectName("loginTitle")
        title_font = QFont()
        title_font.setPointSize(24)
        title_font.setBold(True)
        title_label.setFont(title_font)
        card_layout.addWidget(title_label)

        subtitle_label = QLabel("Sign in to your account to continue")
        subtitle_label.setObjectName("loginSubtitle")
        sub_font = QFont()
        sub_font.setPointSize(11)
        subtitle_label.setFont(sub_font)
        card_layout.addWidget(subtitle_label)

        card_layout.addSpacing(8)

        self.error_label = QLabel()
        self.error_label.setObjectName("errorLabel")
        self.error_label.setVisible(False)
        self.error_label.setWordWrap(True)
        card_layout.addWidget(self.error_label)

        username_label = QLabel("Username / Email")
        username_label.setObjectName("fieldLabel")
        uf = QFont()
        uf.setPointSize(10)
        uf.setBold(True)
        username_label.setFont(uf)
        card_layout.addWidget(username_label)

        self.username_input = QLineEdit()
        self.username_input.setObjectName("loginInput")
        self.username_input.setPlaceholderText("Enter your username or email")
        self.username_input.setFixedHeight(44)
        card_layout.addWidget(self.username_input)

        password_label = QLabel("Password")
        password_label.setObjectName("fieldLabel")
        password_label.setFont(uf)
        card_layout.addWidget(password_label)

        password_container = QFrame()
        password_container.setObjectName("passwordContainer")
        pass_layout = QHBoxLayout(password_container)
        pass_layout.setContentsMargins(0, 0, 0, 0)
        pass_layout.setSpacing(0)

        self.password_input = QLineEdit()
        self.password_input.setObjectName("passwordInput")
        self.password_input.setPlaceholderText("Enter your password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setFixedHeight(44)
        pass_layout.addWidget(self.password_input)

        self.toggle_btn = QPushButton("👁")
        self.toggle_btn.setObjectName("togglePassword")
        self.toggle_btn.setFixedSize(44, 44)
        self.toggle_btn.setCursor(Qt.PointingHandCursor)
        self.toggle_btn.clicked.connect(self._toggle_password)
        pass_layout.addWidget(self.toggle_btn)

        card_layout.addWidget(password_container)

        row = QHBoxLayout()
        self.remember_check = QCheckBox("Remember me")
        self.remember_check.setObjectName("rememberCheck")
        row.addWidget(self.remember_check)
        row.addStretch()

        self.forgot_btn = QPushButton("Forgot Password?")
        self.forgot_btn.setObjectName("forgotBtn")
        self.forgot_btn.setCursor(Qt.PointingHandCursor)
        row.addWidget(self.forgot_btn)

        card_layout.addLayout(row)

        self.login_btn = QPushButton("Login")
        self.login_btn.setObjectName("loginButton")
        self.login_btn.setFixedHeight(44)
        self.login_btn.setCursor(Qt.PointingHandCursor)
        self.login_btn.clicked.connect(self._attempt_login)
        card_layout.addWidget(self.login_btn)

        self.password_input.returnPressed.connect(self._attempt_login)
        self.username_input.returnPressed.connect(lambda: self.password_input.setFocus())

        right_layout.addStretch()
        right_layout.addWidget(card, 0, Qt.AlignCenter)
        right_layout.addStretch()

        outer.addWidget(left_panel, 1)
        outer.addWidget(right_panel, 1)

        self.apply_styles()

    def _toggle_password(self):
        self.password_visible = not self.password_visible
        self.password_input.setEchoMode(
            QLineEdit.Normal if self.password_visible else QLineEdit.Password
        )
        self.toggle_btn.setText("🙈" if self.password_visible else "👁")

    def _attempt_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()
        if not username or not password:
            self.set_error("Please enter username and password")
            return
        success, message, user = self.auth_controller.authenticate(username, password)
        if success:
            self.login_successful.emit(user)
        else:
            self.set_error(message)

    def set_error(self, message):
        self.error_label.setText(message)
        self.error_label.setVisible(True)

    def _load_logo(self):
        if not self.settings_controller:
            return
        store = self.settings_controller.get_store_info()
        logo_path = store.get("logo", "")
        if logo_path and os.path.exists(logo_path):
            pixmap = QPixmap(logo_path)
            if not pixmap.isNull():
                pixmap = pixmap.scaled(80, 80, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                self.logo_label.setPixmap(pixmap)
                self.logo_label.setText("")
                return
        self.logo_label.setText("🏥")
        self.logo_label.setPixmap(QPixmap())

    def clear_fields(self):
        self.username_input.clear()
        self.password_input.clear()
        self.error_label.setVisible(False)

    def get_inputs(self):
        return {
            "username": self.username_input.text().strip(),
            "password": self.password_input.text(),
            "remember": self.remember_check.isChecked(),
        }

    def refresh(self):
        self.clear_fields()

    def load_data(self):
        pass

    def apply_styles(self):
        from app.config import ThemeManager
        t = ThemeManager.current_theme()
        p = t["PRIMARY"]
        r, g, b = int(p[1:3], 16), int(p[3:5], 16), int(p[5:7], 16)
        p_hover = f"#{min(255, r + 25):02X}{min(255, g + 25):02X}{min(255, b + 25):02X}"
        p_dark = f"#{max(0, r - 30):02X}{max(0, g - 30):02X}{max(0, b - 30):02X}"
        self.setStyleSheet(f"""
            QFrame#loginView {{ background-color: #F8FAFC; }}
            QFrame#leftPanel {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {p_dark}, stop:0.5 {p}, stop:1 {t["SECONDARY"]});
                border: none;
            }}
            QLabel#brandIcon {{ color: rgba(255,255,255,0.95); background: transparent; font-size: 72px; }}
            QLabel#appName {{ color: #FFFFFF; background: transparent; font-size: 36px; font-weight: bold; letter-spacing: 1px; }}
            QLabel#tagline {{ color: rgba(255,255,255,0.85); background: transparent; font-size: 14px; }}
            QFrame#rightPanel {{ background-color: #F8FAFC; border: none; }}
            QFrame#loginCard {{
                background-color: #FFFFFF;
                border: 1px solid rgba(226, 232, 240, 0.8);
                border-radius: 20px;
            }}
            QLabel#loginTitle {{ color: #0F172A; background: transparent; font-size: 26px; font-weight: bold; }}
            QLabel#loginSubtitle {{ color: #64748B; background: transparent; font-size: 12px; }}
            QLabel#errorLabel {{
                color: #DC2626; background-color: #FEE2E2; border: 1px solid #FECACA;
                border-radius: 10px; padding: 10px 14px; font-size: 11px; font-weight: bold;
            }}
            QLabel#fieldLabel {{ color: #374151; background: transparent; font-size: 11px; font-weight: bold; }}
            QLineEdit#loginInput, QLineEdit#passwordInput {{
                background-color: #F9FAFB; color: #1E293B;
                border: 1px solid #E2E8F0; border-radius: 12px; padding: 10px 16px; font-size: 13px;
            }}
            QLineEdit#loginInput:focus, QLineEdit#passwordInput:focus {{
                border: 2px solid {p}; background-color: #FFFFFF;
            }}
            QPushButton#togglePassword {{
                background-color: transparent; color: #94A3B8; border: none;
                border-radius: 0px 12px 12px 0px; font-size: 18px;
            }}
            QPushButton#togglePassword:hover {{ color: #475569; }}
            QCheckBox#rememberCheck {{
                color: #475569; font-size: 12px; spacing: 8px;
            }}
            QCheckBox#rememberCheck::indicator {{
                width: 18px; height: 18px; border-radius: 5px; border: 2px solid #CBD5E1;
            }}
            QCheckBox#rememberCheck::indicator:checked {{
                background-color: {p}; border-color: {p};
            }}
            QPushButton#forgotBtn {{
                background: transparent; color: {p}; border: none;
                font-size: 12px; font-weight: bold;
            }}
            QPushButton#forgotBtn:hover {{ color: {p_hover}; }}
            QPushButton#loginButton {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_hover}, stop:0.3 {p}, stop:1 {p_dark});
                color: #FFFFFF; border: none;
                border-top: 1px solid {p_hover};
                border-radius: 12px; font-size: 15px; font-weight: bold;
                padding: 12px;
            }}
            QPushButton#loginButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_hover}, stop:0.3 {p_hover}, stop:1 {p});
            }}
            QPushButton#loginButton:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_dark}, stop:1 {p_dark});
                padding-top: 1px;
            }}
        """)
