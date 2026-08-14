from PySide6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QSizePolicy, QGraphicsDropShadowEffect
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve, Signal
from PySide6.QtGui import QFont, QColor, QPainter, QBrush, QPen, QPainterPath


class StatCard(QFrame):
    def __init__(self, title, value, icon, color, trend_text="", trend_up=True, parent=None):
        super().__init__(parent)
        self.title = title
        self.value = value
        self.icon = icon
        self.card_color = color
        self.trend_text = trend_text
        self.trend_up = trend_up
        self.is_dark = False
        self.setup_ui()

    def setup_ui(self):
        self.setObjectName("statCard")
        self.setFixedSize(250, 150)
        self.setCursor(Qt.PointingHandCursor)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(25)
        shadow.setOffset(0, 6)
        shadow.setColor(QColor(0, 0, 0, 25))
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(8)

        top_row = QHBoxLayout()
        top_row.setSpacing(12)

        icon_container = QFrame()
        icon_container.setObjectName("iconContainer")
        icon_container.setFixedSize(48, 48)

        icon_color = self.card_color
        icon_container.setStyleSheet(f"""
            QFrame#iconContainer {{
                background-color: {icon_color}20;
                border-radius: 12px;
                border: none;
            }}
        """)

        icon_layout = QVBoxLayout(icon_container)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_layout.setAlignment(Qt.AlignCenter)

        self.icon_label = QLabel(self.icon)
        self.icon_label.setObjectName("cardIcon")
        icon_font = QFont()
        icon_font.setPointSize(20)
        self.icon_label.setFont(icon_font)
        self.icon_label.setAlignment(Qt.AlignCenter)
        icon_layout.addWidget(self.icon_label)

        top_row.addWidget(icon_container)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)

        self.title_label = QLabel(self.title)
        self.title_label.setObjectName("cardTitle")
        title_font = QFont()
        title_font.setPointSize(10)
        self.title_label.setFont(title_font)
        text_layout.addWidget(self.title_label)

        self.value_label = QLabel(str(self.value))
        self.value_label.setObjectName("cardValue")
        value_font = QFont()
        value_font.setPointSize(22)
        value_font.setBold(True)
        self.value_label.setFont(value_font)
        text_layout.addWidget(self.value_label)

        top_row.addLayout(text_layout)
        top_row.addStretch()

        layout.addLayout(top_row)

        if self.trend_text:
            self.trend_label = QLabel()
            self.trend_label.setObjectName("trendLabel")
            arrow = "↑" if self.trend_up else "↓"
            trend_color = "#10B981" if self.trend_up else "#EF4444"
            self.trend_label.setText(f"<span style='color:{trend_color}; font-weight:bold;'>{arrow} {self.trend_text}</span>")
            trend_font = QFont()
            trend_font.setPointSize(11)
            self.trend_label.setFont(trend_font)
            layout.addWidget(self.trend_label)
        else:
            self.trend_label = None

        self.apply_styles()

    def apply_styles(self):
        from app.config import ThemeManager
        t = ThemeManager.current_theme()
        if self.is_dark:
            bg = t["SURFACE_DARK"]
            text = t["TEXT_DARK"]
            text_muted = t["TEXT_MUTED_DARK"]
            border = t["BORDER_DARK"]
        else:
            bg = t["SURFACE_LIGHT"]
            text = t["TEXT_LIGHT"]
            text_muted = t["TEXT_MUTED_LIGHT"]
            border = t["BORDER_LIGHT"]

        self.setStyleSheet(f"""
            QFrame#statCard {{
                background-color: {bg};
                border: 1px solid {border};
                border-radius: 16px;
            }}
            QFrame#statCard:hover {{
                border-color: {self.card_color}66;
            }}
            QLabel#cardTitle {{
                color: {text_muted};
                background: transparent;
                font-size: 10px;
            }}
            QLabel#cardValue {{
                color: {text};
                background: transparent;
                font-size: 24px;
            }}
        """)

    def set_value(self, val):
        self.value = val
        self.value_label.setText(str(val))

    def set_trend(self, text, is_up):
        self.trend_text = text
        self.trend_up = is_up
        if self.trend_label:
            arrow = "↑" if is_up else "↓"
            color = "#10B981" if is_up else "#EF4444"
            self.trend_label.setText(f"<span style='color:{color}; font-weight:bold;'>{arrow} {text}</span>")

    def update_theme(self, is_dark):
        self.is_dark = is_dark
        self.apply_styles()


class ActionCard(QFrame):
    clicked = Signal()

    def __init__(self, title, icon, color, parent=None):
        super().__init__(parent)
        self.title = title
        self.icon = icon
        self.card_color = color
        self.is_dark = False
        self.setup_ui()

    def setup_ui(self):
        self.setObjectName("actionCard")
        self.setFixedSize(170, 130)
        self.setCursor(Qt.PointingHandCursor)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setOffset(0, 4)
        shadow.setColor(QColor(0, 0, 0, 25))
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(8)

        self.icon_label = QLabel(self.icon)
        self.icon_label.setObjectName("actionIcon")
        self.icon_label.setAlignment(Qt.AlignCenter)
        icon_font = QFont()
        icon_font.setPointSize(28)
        self.icon_label.setFont(icon_font)
        layout.addWidget(self.icon_label)

        self.title_label = QLabel(self.title)
        self.title_label.setObjectName("actionTitle")
        self.title_label.setAlignment(Qt.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(12)
        title_font.setBold(True)
        self.title_label.setFont(title_font)
        layout.addWidget(self.title_label)

        self.apply_styles()

    def apply_styles(self):
        color = self.card_color
        if self.is_dark:
            text = "#F1F5F9"
        else:
            text = "#FFFFFF"

        self.setStyleSheet(f"""
            QFrame#actionCard {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {color}, stop:1 {color}CC);
                border: none;
                border-radius: 12px;
            }}
            QFrame#actionCard:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {color}, stop:1 {color}99);
            }}
            QLabel#actionIcon {{
                color: white;
                background: transparent;
                font-size: 28px;
            }}
            QLabel#actionTitle {{
                color: white;
                background: transparent;
                font-size: 12px;
            }}
        """)

    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        if event.button() == Qt.LeftButton:
            self.clicked.emit()

    def update_theme(self, is_dark):
        self.is_dark = is_dark
        self.apply_styles()


class AlertCard(QFrame):
    dismissed = Signal()

    def __init__(self, title, message, alert_type="info", parent=None):
        super().__init__(parent)
        self.title = title
        self.message = message
        self.alert_type = alert_type
        self.is_dark = False
        self.setup_ui()

    def setup_ui(self):
        self.setObjectName("alertCard")

        type_colors = {
            "danger": ("#FEE2E2", "#DC2626", "#991B1B"),
            "warning": ("#FEF3C7", "#F59E0B", "#92400E"),
            "info": ("#DBEAFE", "#3B82F6", "#1E40AF"),
            "success": ("#D1FAE5", "#10B981", "#065F46"),
        }
        self.bg_color, self.accent_color, self.text_color = type_colors.get(
            self.alert_type, type_colors["info"]
        )

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 12, 12)
        layout.setSpacing(12)

        icon_map = {
            "danger": "⚠️",
            "warning": "⚡",
            "info": "ℹ️",
            "success": "✅",
        }

        self.icon_label = QLabel(icon_map.get(self.alert_type, "ℹ️"))
        self.icon_label.setObjectName("alertIcon")
        icon_font = QFont()
        icon_font.setPointSize(18)
        self.icon_label.setFont(icon_font)
        layout.addWidget(self.icon_label)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)

        self.title_label = QLabel(self.title)
        self.title_label.setObjectName("alertTitle")
        title_font = QFont()
        title_font.setPointSize(11)
        title_font.setBold(True)
        self.title_label.setFont(title_font)
        text_layout.addWidget(self.title_label)

        self.message_label = QLabel(self.message)
        self.message_label.setObjectName("alertMessage")
        msg_font = QFont()
        msg_font.setPointSize(10)
        self.message_label.setFont(msg_font)
        self.message_label.setWordWrap(True)
        text_layout.addWidget(self.message_label)

        layout.addLayout(text_layout, 1)

        self.dismiss_btn = QPushButton("✕")
        self.dismiss_btn.setObjectName("dismissButton")
        self.dismiss_btn.setFixedSize(24, 24)
        self.dismiss_btn.setCursor(Qt.PointingHandCursor)
        self.dismiss_btn.clicked.connect(self.dismissed.emit)
        self.dismiss_btn.clicked.connect(self.hide)
        layout.addWidget(self.dismiss_btn)

        self.apply_styles()

    def apply_styles(self):
        text_color = self.text_color

        self.setStyleSheet(f"""
            QFrame#alertCard {{
                background-color: {self.bg_color};
                border: none;
                border-radius: 8px;
                border-left: 4px solid {self.accent_color};
            }}
            QLabel#alertTitle {{
                color: {text_color};
                background: transparent;
                font-size: 11px;
                font-weight: bold;
            }}
            QLabel#alertMessage {{
                color: {text_color}CC;
                background: transparent;
                font-size: 10px;
            }}
            QLabel#alertIcon {{
                background: transparent;
                font-size: 18px;
            }}
            QPushButton#dismissButton {{
                background-color: transparent;
                color: {text_color}88;
                border: none;
                border-radius: 12px;
                font-size: 12px;
                font-weight: bold;
            }}
            QPushButton#dismissButton:hover {{
                background-color: {text_color}22;
                color: {text_color};
            }}
        """)

    def update_theme(self, is_dark):
        self.is_dark = is_dark
