from PySide6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QLineEdit, QSizePolicy, QWidget, QApplication
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QFont, QColor, QPainter, QBrush, QPen


class SearchLineEdit(QLineEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.is_dark = False

    def paintEvent(self, event):
        super().paintEvent(event)


class Navbar(QFrame):
    search_changed = Signal(str)
    theme_toggled = Signal()
    theme_selector_requested = Signal()
    menu_toggled = Signal()
    logout_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.is_dark = False
        self.search_timer = QTimer()
        self.search_timer.setSingleShot(True)
        self.search_timer.setInterval(300)
        self.search_timer.timeout.connect(self._emit_search)
        self.setup_ui()

    def setup_ui(self):
        self.setObjectName("navbar")
        self.setFixedHeight(64)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 0, 16, 0)
        layout.setSpacing(12)

        self.menu_btn = QPushButton("☰")
        self.menu_btn.setObjectName("menuButton")
        self.menu_btn.setFixedSize(40, 40)
        self.menu_btn.setCursor(Qt.PointingHandCursor)
        self.menu_btn.clicked.connect(self.menu_toggled.emit)
        layout.addWidget(self.menu_btn)

        self.search_bar = QLineEdit()
        self.search_bar.setObjectName("searchBar")
        self.search_bar.setPlaceholderText("🔍  Search medicines...")
        self.search_bar.setFixedHeight(38)
        self.search_bar.setMinimumWidth(280)
        self.search_bar.setClearButtonEnabled(True)
        self.search_bar.textChanged.connect(self._on_search_changed)
        layout.addWidget(self.search_bar, 1)

        layout.addStretch()

        self.theme_btn = QPushButton("🎨")
        self.theme_btn.setObjectName("themeButton")
        self.theme_btn.setFixedSize(40, 40)
        self.theme_btn.setCursor(Qt.PointingHandCursor)
        self.theme_btn.setToolTip("Change Theme")
        self.theme_btn.clicked.connect(self._on_theme_selector)
        layout.addWidget(self.theme_btn)

        self.dark_btn = QPushButton("🌙")
        self.dark_btn.setObjectName("darkModeButton")
        self.dark_btn.setFixedSize(40, 40)
        self.dark_btn.setCursor(Qt.PointingHandCursor)
        self.dark_btn.setToolTip("Toggle Dark/Light Mode")
        self.dark_btn.clicked.connect(self._on_theme_toggle)
        layout.addWidget(self.dark_btn)

        self.logout_btn = QPushButton("🚪")
        self.logout_btn.setObjectName("logoutButton")
        self.logout_btn.setFixedSize(40, 40)
        self.logout_btn.setCursor(Qt.PointingHandCursor)
        self.logout_btn.setToolTip("Logout")
        self.logout_btn.clicked.connect(self.logout_requested.emit)
        layout.addWidget(self.logout_btn)

        self.notif_container = QFrame()
        self.notif_container.setObjectName("notificationContainer")
        self.notif_container.setFixedSize(40, 40)
        notif_layout = QHBoxLayout(self.notif_container)
        notif_layout.setContentsMargins(0, 0, 0, 0)
        notif_layout.setAlignment(Qt.AlignCenter)

        self.notif_bell = QLabel("🔔")
        self.notif_bell.setObjectName("notificationBell")
        self.notif_bell.setFixedSize(40, 40)
        self.notif_bell.setAlignment(Qt.AlignCenter)
        notif_layout.addWidget(self.notif_bell)

        self.notif_badge = QLabel("0")
        self.notif_badge.setObjectName("notificationBadge")
        self.notif_badge.setFixedSize(18, 18)
        self.notif_badge.setAlignment(Qt.AlignCenter)
        self.notif_badge.hide()
        self.notif_badge.setParent(self.notif_container)

        layout.addWidget(self.notif_container)

        self.profile_container = QFrame()
        self.profile_container.setObjectName("profileContainer")
        self.profile_container.setCursor(Qt.PointingHandCursor)
        profile_layout = QHBoxLayout(self.profile_container)
        profile_layout.setContentsMargins(8, 4, 8, 4)
        profile_layout.setSpacing(8)

        self.avatar_label = QLabel()
        self.avatar_label.setObjectName("avatarLabel")
        self.avatar_label.setFixedSize(36, 36)
        self.avatar_label.setAlignment(Qt.AlignCenter)

        avatar_font = QFont()
        avatar_font.setPointSize(12)
        avatar_font.setBold(True)
        self.avatar_label.setFont(avatar_font)

        profile_layout.addWidget(self.avatar_label)

        info_layout = QVBoxLayout()
        info_layout.setSpacing(0)
        info_layout.setContentsMargins(0, 0, 0, 0)

        self.username_label = QLabel("Admin")
        self.username_label.setObjectName("usernameLabel")
        uname_font = QFont()
        uname_font.setPointSize(10)
        uname_font.setBold(True)
        self.username_label.setFont(uname_font)
        info_layout.addWidget(self.username_label)

        self.role_label = QLabel("Administrator")
        self.role_label.setObjectName("roleLabel")
        role_font = QFont()
        role_font.setPointSize(8)
        self.role_label.setFont(role_font)
        info_layout.addWidget(self.role_label)

        profile_layout.addLayout(info_layout)

        layout.addWidget(self.profile_container)

        self.apply_styles()

    def _on_search_changed(self, text):
        self.search_timer.stop()
        self.search_timer.start()

    def _emit_search(self):
        self.search_changed.emit(self.search_bar.text())

    def _on_theme_toggle(self):
        self.theme_toggled.emit()

    def _on_theme_selector(self):
        self.theme_selector_requested.emit()

    def set_user_info(self, username, role):
        self.username_label.setText(username)
        self.role_label.setText(role)
        initials = "".join([w[0].upper() for w in username.split()[:2]])
        if not initials:
            initials = username[0].upper() if username else "U"
        self.avatar_label.setText(initials)

    def update_notification_badge(self, count):
        if count > 0:
            self.notif_badge.setText(str(count if count <= 99 else "99+"))
            self.notif_badge.show()
        else:
            self.notif_badge.hide()

    def connect_search(self, callback):
        self.search_changed.connect(callback)

    def connect_theme_toggle(self, callback):
        self.theme_toggled.connect(callback)

    def connect_theme_selector(self, callback):
        self.theme_selector_requested.connect(callback)

    def connect_menu_toggle(self, callback):
        self.menu_toggled.connect(callback)

    def update_theme(self, is_dark):
        self.is_dark = is_dark
        self.dark_btn.setText("☀️" if is_dark else "🌙")
        self.apply_styles()

    def apply_styles(self):
        from app.config import ThemeManager
        t = ThemeManager.current_theme()
        p = t["PRIMARY"]
        if self.is_dark:
            bg = t["SURFACE_DARK"]
            search_bg = t["BORDER_DARK"]
            search_text = t["TEXT_DARK"]
            search_placeholder = t["TEXT_MUTED_DARK"]
            border = t["BORDER_DARK"]
            text = t["TEXT_DARK"]
            text_muted = t["TEXT_MUTED_DARK"]
            hover = t["HOVER_DARK"]
            avatar_bg = p
            avatar_text = "#FFFFFF"
            badge_bg = t["DANGER"]
            badge_text = "#FFFFFF"
            danger_bg = "#450A0A"
            danger_text = "#FCA5A5"
        else:
            bg = t["SURFACE_LIGHT"]
            search_bg = t["BG_LIGHT"]
            search_text = "#1E293B"
            search_placeholder = "#94A3B8"
            border = t["BORDER_LIGHT"]
            text = t["TEXT_LIGHT"]
            text_muted = t["TEXT_MUTED_LIGHT"]
            hover = t["HOVER_LIGHT"]
            avatar_bg = p
            avatar_text = "#FFFFFF"
            badge_bg = t["DANGER"]
            badge_text = "#FFFFFF"
            danger_bg = "#FEF2F2"
            danger_text = "#DC2626"

        self.setStyleSheet(f"""
            QFrame#navbar {{
                background-color: {bg};
                border: none;
                border-bottom: 1px solid {border};
            }}
            QPushButton#menuButton {{
                background-color: transparent;
                color: {text};
                border: none;
                border-radius: 8px;
                font-size: 20px;
            }}
            QPushButton#menuButton:hover {{
                background-color: {hover};
            }}
            QLineEdit#searchBar {{
                background-color: {search_bg};
                color: {search_text};
                border: 1px solid transparent;
                border-radius: 20px;
                padding: 8px 16px 8px 36px;
                font-size: 13px;
            }}
            QLineEdit#searchBar:focus {{
                border: 2px solid {p};
            }}
            QLineEdit#searchBar::placeholder {{
                color: {search_placeholder};
            }}
            QPushButton#themeButton {{
                background-color: transparent;
                color: {text};
                border: none;
                border-radius: 8px;
                font-size: 18px;
            }}
            QPushButton#themeButton:hover {{
                background-color: {hover};
            }}
            QPushButton#darkModeButton {{
                background-color: transparent;
                color: {text};
                border: none;
                border-radius: 8px;
                font-size: 18px;
            }}
            QPushButton#darkModeButton:hover {{
                background-color: {hover};
            }}
            QPushButton#logoutButton {{
                background-color: transparent;
                color: {text_muted};
                border: none;
                border-radius: 8px;
                font-size: 16px;
            }}
            QPushButton#logoutButton:hover {{
                background-color: {danger_bg};
                color: {danger_text};
            }}
            QFrame#notificationContainer {{
                background-color: transparent;
                border: none;
            }}
            QLabel#notificationBell {{
                color: {text};
                font-size: 18px;
                background: transparent;
            }}
            QLabel#notificationBadge {{
                background-color: {badge_bg};
                color: {badge_text};
                border-radius: 9px;
                font-size: 10px;
                font-weight: bold;
                padding: 0px;
                margin: 0px;
            }}
            QFrame#profileContainer {{
                background-color: transparent;
                border: none;
                border-radius: 8px;
            }}
            QFrame#profileContainer:hover {{
                background-color: {hover};
            }}
            QLabel#avatarLabel {{
                background-color: {avatar_bg};
                color: {avatar_text};
                border-radius: 18px;
                font-size: 12px;
                font-weight: bold;
            }}
            QLabel#usernameLabel {{
                color: {text};
                background: transparent;
                font-size: 10px;
            }}
            QLabel#roleLabel {{
                color: {text_muted};
                background: transparent;
                font-size: 8px;
            }}
        """)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        badge_x = self.notif_container.x() + self.notif_container.width() - 14
        badge_y = self.notif_container.y() + 2
        self.notif_badge.move(badge_x, badge_y)
