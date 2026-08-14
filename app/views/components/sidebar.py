from PySide6.QtWidgets import QFrame, QVBoxLayout, QPushButton, QLabel, QSizePolicy, QSpacerItem, QApplication, QGraphicsDropShadowEffect
from PySide6.QtCore import Qt, QPropertyAnimation, QRect, QEasingCurve, Signal
from PySide6.QtGui import QFont, QColor, QPalette


class Sidebar(QFrame):
    navigation_clicked = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.nav_items = [
            ("📊", "Dashboard"),
            ("💊", "Medicines"),
            ("📦", "Inventory"),
            ("🛒", "POS"),
            ("🚚", "Suppliers"),
            ("👥", "Customers"),
            ("🧾", "Sales History"),
            ("📋", "Purchases"),
            ("📈", "Reports"),
            ("👤", "Users"),
            ("⚙️", "Settings"),
        ]
        self.buttons = []
        self.active_index = -1
        self.is_collapsed = False
        self.is_dark = False
        self.setup_ui()

    def setup_ui(self):
        self.setObjectName("sidebar")
        self.setMinimumWidth(220)
        self.setMaximumWidth(220)

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)

        logo_container = QFrame()
        logo_container.setObjectName("logoContainer")
        logo_container.setFixedHeight(70)
        logo_layout = QVBoxLayout(logo_container)
        logo_layout.setContentsMargins(16, 0, 16, 0)
        logo_layout.setAlignment(Qt.AlignVCenter)

        self.logo_label = QLabel("🏥 MedStore")
        self.logo_label.setObjectName("logoLabel")
        logo_font = QFont()
        logo_font.setPointSize(16)
        logo_font.setBold(True)
        self.logo_label.setFont(logo_font)
        logo_layout.addWidget(self.logo_label)

        self.layout.addWidget(logo_container)

        divider = QFrame()
        divider.setObjectName("sidebarDivider")
        divider.setFixedHeight(1)
        self.layout.addWidget(divider)

        self.nav_container = QFrame()
        self.nav_container.setObjectName("navContainer")
        nav_layout = QVBoxLayout(self.nav_container)
        nav_layout.setContentsMargins(8, 8, 8, 8)
        nav_layout.setSpacing(2)

        for index, (icon, label) in enumerate(self.nav_items):
            btn = QPushButton(f"  {icon}  {label}")
            btn.setObjectName("navButton")
            btn.setFixedHeight(48)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, i=index: self._on_button_clicked(i))
            nav_layout.addWidget(btn)
            self.buttons.append(btn)

        nav_layout.addStretch()
        self.layout.addWidget(self.nav_container)

        self.toggle_btn = QPushButton("  ◀  Collapse")
        self.toggle_btn.setObjectName("toggleButton")
        self.toggle_btn.setFixedHeight(48)
        self.toggle_btn.setCursor(Qt.PointingHandCursor)
        self.toggle_btn.clicked.connect(self.toggle_collapse)
        self.layout.addWidget(self.toggle_btn)

        self.apply_styles()

    def apply_styles(self):
        from app.config import ThemeManager
        t = ThemeManager.current_theme()
        p = t["PRIMARY"]
        r, g, b = int(p[1:3], 16), int(p[3:5], 16), int(p[5:7], 16)
        p_light = f"#{min(255, r + 60):02X}{min(255, g + 60):02X}{min(255, b + 60):02X}"
        p_lighter = f"#{min(255, r + 110):02X}{min(255, g + 110):02X}{min(255, b + 110):02X}"
        p_dark = f"#{max(0, r - 50):02X}{max(0, g - 50):02X}{max(0, b - 50):02X}"
        if self.is_dark:
            bg = t["BG_DARK"]
            bg_hover = t["HOVER_DARK"]
            bg_active = p
            text = t["TEXT_DARK"]
            text_muted = t["TEXT_MUTED_DARK"]
            text_active = "#FFFFFF"
            border = t["BORDER_DARK"]
            logo_bg = _shade(bg, 0.7)
            nav_bg_top = _lighten_hex(bg, 1.35)
            nav_bg_bottom = _lighten_hex(bg, 1.08)
            hover_top = _lighten_hex(p, 1.35)
            hover_bottom = _lighten_hex(p, 0.9)
            glow = QColor(255, 255, 255, 38)
        else:
            bg = t["SURFACE_LIGHT"]
            bg_hover = "#F3F6FC"
            bg_active = p
            text = t["TEXT_LIGHT"]
            text_muted = t["TEXT_MUTED_LIGHT"]
            text_active = "#FFFFFF"
            border = t["BORDER_LIGHT"]
            logo_bg = t["BG_LIGHT"]
            nav_bg_top = "#FFFFFF"
            nav_bg_bottom = "#F2F6FC"
            hover_top = f"#{min(255, r + 130):02X}{min(255, g + 130):02X}{min(255, b + 130):02X}"
            hover_bottom = f"#{min(255, r + 60):02X}{min(255, g + 60):02X}{min(255, b + 60):02X}"
            glow = QColor(r, g, b, 26)

        for btn in self.buttons:
            effect = QGraphicsDropShadowEffect()
            effect.setBlurRadius(18)
            effect.setOffset(0, 3)
            effect.setColor(glow)
            btn.setGraphicsEffect(effect)

        self.setStyleSheet(f"""
            QFrame#sidebar {{
                background-color: {bg};
                border: none;
                border-right: 1px solid {border};
            }}
            QFrame#logoContainer {{
                background-color: {logo_bg};
                border: none;
                border-bottom: 1px solid {border};
            }}
            QLabel#logoLabel {{
                color: {p};
                font-size: 18px;
                font-weight: bold;
                padding: 0px;
                background: transparent;
            }}
            QFrame#sidebarDivider {{
                background-color: {border};
                border: none;
            }}
            QFrame#navContainer {{
                background-color: transparent;
                border: none;
            }}
            QPushButton#navButton {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {nav_bg_top}, stop:1 {nav_bg_bottom});
                color: {text_muted};
                border: none;
                border-left: 3px solid transparent;
                border-radius: 12px;
                text-align: left;
                padding-left: 14px;
                font-size: 13px;
                font-weight: 500;
                margin: 2px 4px;
            }}
            QPushButton#navButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {hover_top}, stop:1 {hover_bottom});
                color: {text};
                border-left: 3px solid {p};
                font-weight: 600;
            }}
            QPushButton#navButton:pressed {{
                background: {p_dark};
                color: {text_active};
                padding-top: 2px;
                padding-bottom: 0px;
            }}
            QPushButton#navButton:checked {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {p_light}, stop:0.4 {p}, stop:1 {p_dark});
                color: {text_active};
                font-weight: bold;
                font-size: 13.5px;
                border-left: 4px solid {p_lighter};
                border-radius: 12px;
                padding-left: 12px;
            }}
            QPushButton#toggleButton {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {nav_bg_top}, stop:1 {nav_bg_bottom});
                color: {text_muted};
                border: none;
                border-top: 1px solid {border};
                border-radius: 0px;
                text-align: left;
                padding-left: 16px;
                font-size: 12.5px;
                font-weight: 600;
            }}
            QPushButton#toggleButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {hover_top}, stop:1 {hover_bottom});
                color: {text};
            }}
        """)

    def apply_shadows(self):
        for btn in self.buttons:
            effect = QGraphicsDropShadowEffect()
            effect.setBlurRadius(12)
            effect.setOffset(0, 2)
            effect.setColor(QColor(0, 0, 0, 18))
            btn.setGraphicsEffect(effect)

    def _on_button_clicked(self, index):
        self.set_active_item(index)
        self.navigation_clicked.emit(index)

    def set_active_item(self, index):
        if self.active_index >= 0 and self.active_index < len(self.buttons):
            self.buttons[self.active_index].setChecked(False)
        if 0 <= index < len(self.buttons):
            self.active_index = index
            self.buttons[index].setChecked(True)
        else:
            self.active_index = -1

    def connect_navigation(self, callback):
        self.navigation_clicked.connect(callback)

    def toggle_collapse(self):
        self.is_collapsed = not self.is_collapsed
        if self.is_collapsed:
            target_width = 60
            self.toggle_btn.setText("  ▶")
            for btn, (icon, _) in zip(self.buttons, self.nav_items):
                btn.setText(f"  {icon}")
        else:
            target_width = 220
            self.toggle_btn.setText("  ◀  Collapse")
            for btn, (icon, label) in zip(self.buttons, self.nav_items):
                btn.setText(f"  {icon}  {label}")

        self.animation = QPropertyAnimation(self, b"maximumWidth")
        self.animation.setDuration(200)
        self.animation.setStartValue(self.width())
        self.animation.setEndValue(target_width)
        self.animation.setEasingCurve(QEasingCurve.InOutQuad)
        self.animation.start()

        self.anim = QPropertyAnimation(self, b"minimumWidth")
        self.anim.setDuration(200)
        self.anim.setStartValue(self.width())
        self.anim.setEndValue(target_width)
        self.anim.setEasingCurve(QEasingCurve.InOutQuad)
        self.anim.start()

    def update_theme(self, is_dark):
        self.is_dark = is_dark
        self.apply_styles()
        palette = QApplication.palette() if QApplication.instance() else None


def _lighten_hex(hex_color, factor=1.15):
    c = hex_color.lstrip("#")
    r = min(255, int(int(c[0:2], 16) * factor))
    g = min(255, int(int(c[2:4], 16) * factor))
    b = min(255, int(int(c[4:6], 16) * factor))
    return f"#{r:02X}{g:02X}{b:02X}"


def _shade(hex_color, factor=0.85):
    c = hex_color.lstrip("#")
    r = min(255, int(int(c[0:2], 16) * factor))
    g = min(255, int(int(c[2:4], 16) * factor))
    b = min(255, int(int(c[4:6], 16) * factor))
    return f"#{r:02X}{g:02X}{b:02X}"
