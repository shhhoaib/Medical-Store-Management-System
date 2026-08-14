from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QWidget, QScrollArea, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QColor, QPainter, QBrush


class ThemeSwatch(QFrame):
    clicked = Signal(int)

    def __init__(self, index, name, icon, primary_color, parent=None):
        super().__init__(parent)
        self.index = index
        self.primary_color = primary_color
        self.setObjectName("themeSwatch")
        self.setFixedSize(160, 120)
        self.setCursor(Qt.PointingHandCursor)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setOffset(0, 4)
        shadow.setColor(QColor(0, 0, 0, 30))
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(6)
        layout.setAlignment(Qt.AlignCenter)

        color_preview = QFrame()
        color_preview.setObjectName("colorPreview")
        color_preview.setFixedSize(48, 48)
        r, g, b = int(primary_color[1:3], 16), int(primary_color[3:5], 16), int(primary_color[5:7], 16)
        color_preview.setStyleSheet(
            f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, "
            f"stop:0 {primary_color}, stop:1 rgb({min(255,r+40)},{min(255,g+40)},{min(255,b+40)})); "
            f"border-radius: 14px; border: 2px solid rgba(255,255,255,0.3);"
        )
        layout.addWidget(color_preview, 0, Qt.AlignCenter)

        name_label = QLabel(f"{icon}  {name}")
        name_label.setObjectName("swatchName")
        name_label.setAlignment(Qt.AlignCenter)
        nf = QFont()
        nf.setPointSize(11)
        nf.setBold(True)
        name_label.setFont(nf)
        layout.addWidget(name_label)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.index)

    def set_active(self, active):
        if active:
            self.setStyleSheet(
                f"QFrame#themeSwatch {{"
                f"  background-color: #FFFFFF; border: 3px solid {self.primary_color};"
                f"  border-radius: 16px;"
                f"}}"
                f"QLabel#swatchName {{ color: #0F172A; background: transparent; }}"
            )
        else:
            self.setStyleSheet(
                f"QFrame#themeSwatch {{"
                f"  background-color: #FFFFFF; border: 2px solid #E2E8F0;"
                f"  border-radius: 16px;"
                f"}}"
                f"QLabel#swatchName {{ color: #475569; background: transparent; }}"
            )


class ThemeSelectorDialog(QDialog):
    theme_applied = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Choose Theme")
        self.setModal(True)
        self.setFixedSize(720, 520)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.setObjectName("themeSelector")
        self._build_ui()

    def _build_ui(self):
        self.setStyleSheet("""
            QDialog#themeSelector {
                background-color: #F8FAFC;
                border-radius: 20px;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        header = QHBoxLayout()
        title = QLabel("🎨 Choose Theme")
        title_font = QFont()
        title_font.setPointSize(20)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setStyleSheet("color: #0F172A; background: transparent;")
        header.addWidget(title)
        header.addStretch()

        close_btn = QPushButton("✕")
        close_btn.setFixedSize(36, 36)
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #F1F5F9; color: #64748B;
                border: none; border-radius: 18px;
                font-size: 16px; font-weight: bold;
            }
            QPushButton:hover { background-color: #E2E8F0; color: #0F172A; }
        """)
        close_btn.clicked.connect(self.reject)
        header.addWidget(close_btn)
        layout.addLayout(header)

        subtitle = QLabel("Select a color theme to personalize your experience")
        subtitle.setStyleSheet("color: #64748B; font-size: 12px; background: transparent;")
        layout.addWidget(subtitle)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("QScrollArea { background-color: transparent; border: none; }")

        grid_widget = QWidget()
        grid_widget.setStyleSheet("background-color: transparent;")
        grid_layout = QVBoxLayout(grid_widget)
        grid_layout.setContentsMargins(0, 0, 0, 0)
        grid_layout.setSpacing(12)

        from app.config import ThemeManager

        themes = ThemeManager.get_theme_list()
        current_idx = ThemeManager._current

        row_layout = None
        self.swatches = []
        for i, (idx, name, icon, primary) in enumerate(themes):
            if i % 4 == 0:
                row_layout = QHBoxLayout()
                row_layout.setSpacing(12)
                grid_layout.addLayout(row_layout)
            swatch = ThemeSwatch(idx, name, icon, primary)
            swatch.clicked.connect(self._on_theme_selected)
            swatch.set_active(idx == current_idx)
            row_layout.addWidget(swatch)
            self.swatches.append(swatch)

        scroll.setWidget(grid_widget)
        layout.addWidget(scroll, 1)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        apply_btn = QPushButton("Apply Theme")
        apply_btn.setObjectName("applyThemeBtn")
        apply_btn.setFixedSize(160, 42)
        apply_btn.setCursor(Qt.PointingHandCursor)
        apply_btn.clicked.connect(self.accept)
        btn_layout.addWidget(apply_btn)
        layout.addLayout(btn_layout)

        from app.config import ThemeManager as TM
        p = TM.current_theme()["PRIMARY"]
        r, g, b = int(p[1:3], 16), int(p[3:5], 16), int(p[5:7], 16)
        apply_btn.setStyleSheet(
            f"QPushButton#applyThemeBtn {{"
            f"  background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
            f"    stop:0 #{min(255,r+40):02X}{min(255,g+40):02X}{min(255,b+40):02X},"
            f"    stop:0.3 {p},"
            f"    stop:1 #{max(0,r-40):02X}{max(0,g-40):02X}{max(0,b-40):02X});"
            f"  color: #FFFFFF; border: none; border-radius: 10px;"
            f"  font-size: 14px; font-weight: bold;"
            f"}}"
            f"QPushButton#applyThemeBtn:hover {{"
            f"  background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
            f"    stop:0 #{min(255,r+60):02X}{min(255,g+60):02X}{min(255,b+60):02X},"
            f"    stop:0.3 {p},"
            f"    stop:1 {p});"
            f"}}"
            f"QPushButton#applyThemeBtn:pressed {{"
            f"  background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
            f"    stop:0 #{max(0,r-40):02X}{max(0,g-40):02X}{max(0,b-40):02X},"
            f"    stop:1 #{max(0,r-60):02X}{max(0,g-60):02X}{max(0,b-60):02X});"
            f"  padding-top: 2px;"
            f"}}"
        )

    def _on_theme_selected(self, index):
        from app.config import ThemeManager
        ThemeManager.set_theme(index)
        for swatch in self.swatches:
            swatch.set_active(swatch.index == index)
        self._update_apply_button()

    def _update_apply_button(self):
        from app.config import ThemeManager
        p = ThemeManager.current_theme()["PRIMARY"]
        r, g, b = int(p[1:3], 16), int(p[3:5], 16), int(p[5:7], 16)
        apply_btn = self.findChild(QPushButton, "applyThemeBtn")
        if apply_btn:
            apply_btn.setStyleSheet(
                f"QPushButton#applyThemeBtn {{"
                f"  background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
                f"    stop:0 #{min(255,r+40):02X}{min(255,g+40):02X}{min(255,b+40):02X},"
                f"    stop:0.3 {p},"
                f"    stop:1 #{max(0,r-40):02X}{max(0,g-40):02X}{max(0,b-40):02X});"
                f"  color: #FFFFFF; border: none; border-radius: 10px;"
                f"  font-size: 14px; font-weight: bold;"
                f"}}"
                f"QPushButton#applyThemeBtn:hover {{"
                f"  background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
                f"    stop:0 #{min(255,r+60):02X}{min(255,g+60):02X}{min(255,b+60):02X},"
                f"    stop:0.3 {p},"
                f"    stop:1 {p});"
                f"}}"
                f"QPushButton#applyThemeBtn:pressed {{"
                f"  background: qlineargradient(x1:0, y1:0, x2:0, y2:1,"
                f"    stop:0 #{max(0,r-40):02X}{max(0,g-40):02X}{max(0,b-40):02X},"
                f"    stop:1 #{max(0,r-60):02X}{max(0,g-60):02X}{max(0,b-60):02X});"
                f"  padding-top: 2px;"
                f"}}"
            )

    @staticmethod
    def select_theme(parent=None):
        dialog = ThemeSelectorDialog(parent)
        result = dialog.exec()
        return result == QDialog.Accepted
