from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QStackedWidget, QWidget, QFileDialog, QTextEdit, QCheckBox,
    QComboBox, QSpinBox, QFormLayout, QScrollArea, QTableWidget,
    QTableWidgetItem, QHeaderView, QAbstractItemView, QSizePolicy
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont, QPixmap
import os

from app.views.components.dialogs import MessageDialog


class SettingsView(QFrame):
    def __init__(self, settings_controller=None, parent=None):
        super().__init__(parent)
        self.settings_controller = settings_controller
        self.is_dark = False
        self.theme_buttons = {}
        self.build_ui()

    def update_theme(self, is_dark):
        self.is_dark = is_dark
        self.apply_styles()

    def build_ui(self):
        self.setObjectName("settingsView")

        main = QHBoxLayout(self)
        main.setContentsMargins(0, 0, 0, 0)
        main.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("settingsSidebar")
        sidebar.setFixedWidth(200)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(12, 24, 12, 24)
        sidebar_layout.setSpacing(4)

        sidebar_title = QLabel("Settings")
        sidebar_title.setObjectName("sidebarTitle")
        stf = QFont()
        stf.setPointSize(14)
        stf.setBold(True)
        sidebar_title.setFont(stf)
        sidebar_layout.addWidget(sidebar_title)

        sidebar_layout.addSpacing(12)

        self.sidebar_buttons = {}
        sections = [
            ("store", "🏪 Store Info"),
            ("tax", "💰 Tax Settings"),
            ("backup", "💾 Backup"),
            ("theme", "🎨 Theme"),
            ("about", "ℹ️ About"),
        ]
        self.active_section = None

        for key, label in sections:
            btn = QPushButton(label)
            btn.setObjectName("settingsNavBtn")
            btn.setCheckable(True)
            btn.setFixedHeight(42)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda checked, k=key: self._switch_section(k))
            sidebar_layout.addWidget(btn)
            self.sidebar_buttons[key] = btn

        sidebar_layout.addStretch()
        main.addWidget(sidebar)

        content_area = QFrame()
        content_area.setObjectName("settingsContent")
        content_layout = QVBoxLayout(content_area)
        content_layout.setContentsMargins(32, 24, 32, 24)
        content_layout.setSpacing(0)

        self.stack = QStackedWidget()
        self.stack.setObjectName("settingsStack")

        self.store_page = self._build_store_page()
        self.tax_page = self._build_tax_page()
        self.backup_page = self._build_backup_page()
        self.theme_page = self._build_theme_page()
        self.about_page = self._build_about_page()

        self.stack.addWidget(self.store_page)
        self.stack.addWidget(self.tax_page)
        self.stack.addWidget(self.backup_page)
        self.stack.addWidget(self.theme_page)
        self.stack.addWidget(self.about_page)

        content_layout.addWidget(self.stack)
        main.addWidget(content_area, 1)

        self.apply_styles()
        self._switch_section("store")

    def _build_store_page(self):
        page = QFrame()
        page.setObjectName("settingsPage")
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setObjectName("settingsScroll")

        container = QWidget()
        container.setObjectName("formContainer")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        title = QLabel("Store Information")
        title.setObjectName("sectionTitle")
        tf = QFont()
        tf.setPointSize(20)
        tf.setBold(True)
        title.setFont(tf)
        layout.addWidget(title)

        desc = QLabel("Manage your store details and branding information.")
        desc.setObjectName("sectionDesc")
        layout.addWidget(desc)

        form_container = QFrame()
        form_container.setObjectName("formCard")
        form_layout = QFormLayout(form_container)
        form_layout.setSpacing(16)
        form_layout.setContentsMargins(24, 24, 24, 24)

        self.store_name = QLineEdit()
        self.store_name.setObjectName("settingsInput")
        self.store_name.setPlaceholderText("Enter store name")
        self.store_name.setFixedHeight(40)
        form_layout.addRow("Store Name:", self.store_name)

        logo_row = QHBoxLayout()
        self.logo_path = QLineEdit()
        self.logo_path.setObjectName("settingsInput")
        self.logo_path.setPlaceholderText("Select logo image...")
        self.logo_path.setReadOnly(True)
        self.logo_path.setFixedHeight(40)
        logo_row.addWidget(self.logo_path)

        browse_btn = QPushButton("Browse...")
        browse_btn.setObjectName("browseBtn")
        browse_btn.setFixedSize(100, 40)
        browse_btn.setCursor(Qt.PointingHandCursor)
        browse_btn.clicked.connect(self._browse_logo)
        logo_row.addWidget(browse_btn)

        form_layout.addRow("Store Logo:", logo_row)

        self.store_address = QTextEdit()
        self.store_address.setObjectName("settingsTextarea")
        self.store_address.setFixedHeight(80)
        self.store_address.setPlaceholderText("Enter store address")
        form_layout.addRow("Address:", self.store_address)

        self.store_phone = QLineEdit()
        self.store_phone.setObjectName("settingsInput")
        self.store_phone.setPlaceholderText("Enter phone number")
        self.store_phone.setFixedHeight(40)
        form_layout.addRow("Phone:", self.store_phone)

        self.store_email = QLineEdit()
        self.store_email.setObjectName("settingsInput")
        self.store_email.setPlaceholderText("Enter email address")
        self.store_email.setFixedHeight(40)
        form_layout.addRow("Email:", self.store_email)

        layout.addWidget(form_container)

        save_btn = QPushButton("💾 Save Store Info")
        save_btn.setObjectName("primaryBtn")
        save_btn.setFixedHeight(42)
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.clicked.connect(self._save_store_info)
        layout.addWidget(save_btn, 0, Qt.AlignLeft)

        layout.addStretch()
        scroll.setWidget(container)

        page_layout = QVBoxLayout(page)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(scroll)
        return page

    def _build_tax_page(self):
        page = QFrame()
        page.setObjectName("settingsPage")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        title = QLabel("Tax Settings")
        title.setObjectName("sectionTitle")
        tf = QFont()
        tf.setPointSize(20)
        tf.setBold(True)
        title.setFont(tf)
        layout.addWidget(title)

        desc = QLabel("Configure tax rates and service charges for your store.")
        desc.setObjectName("sectionDesc")
        layout.addWidget(desc)

        form_card = QFrame()
        form_card.setObjectName("formCard")
        form_layout = QFormLayout(form_card)
        form_layout.setSpacing(16)
        form_layout.setContentsMargins(24, 24, 24, 24)

        self.gst_input = QLineEdit()
        self.gst_input.setObjectName("settingsInput")
        self.gst_input.setPlaceholderText("e.g., 18")
        self.gst_input.setFixedHeight(40)
        form_layout.addRow("GST / Tax Percentage (%):", self.gst_input)

        self.service_charge = QLineEdit()
        self.service_charge.setObjectName("settingsInput")
        self.service_charge.setPlaceholderText("e.g., 5")
        self.service_charge.setFixedHeight(40)
        form_layout.addRow("Service Charges (%):", self.service_charge)

        layout.addWidget(form_card)

        save_btn = QPushButton("💾 Save Tax Settings")
        save_btn.setObjectName("primaryBtn")
        save_btn.setFixedHeight(42)
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.clicked.connect(self._save_tax_settings)
        layout.addWidget(save_btn, 0, Qt.AlignLeft)

        layout.addStretch()
        return page

    def _build_backup_page(self):
        page = QFrame()
        page.setObjectName("settingsPage")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        title = QLabel("Backup & Restore")
        title.setObjectName("sectionTitle")
        tf = QFont()
        tf.setPointSize(20)
        tf.setBold(True)
        title.setFont(tf)
        layout.addWidget(title)

        desc = QLabel("Create and manage database backups.")
        desc.setObjectName("sectionDesc")
        layout.addWidget(desc)

        actions_card = QFrame()
        actions_card.setObjectName("formCard")
        actions_layout = QVBoxLayout(actions_card)
        actions_layout.setSpacing(12)
        actions_layout.setContentsMargins(24, 24, 24, 24)

        btn_row1 = QHBoxLayout()
        create_btn = QPushButton("💾 Create Backup Now")
        create_btn.setObjectName("primaryBtn")
        create_btn.setFixedHeight(42)
        create_btn.setCursor(Qt.PointingHandCursor)
        create_btn.clicked.connect(self._create_backup)
        btn_row1.addWidget(create_btn)

        restore_btn = QPushButton("🔄 Restore Backup")
        restore_btn.setObjectName("restoreBtn")
        restore_btn.setFixedHeight(42)
        restore_btn.setCursor(Qt.PointingHandCursor)
        restore_btn.clicked.connect(self._restore_backup)
        btn_row1.addWidget(restore_btn)
        btn_row1.addStretch()
        actions_layout.addLayout(btn_row1)

        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet("background-color: #E2E8F0; border: none;")
        actions_layout.addWidget(sep)

        auto_row = QHBoxLayout()
        self.auto_backup = QCheckBox("Enable auto-backup")
        self.auto_backup.setObjectName("autoBackupCheck")
        auto_row.addWidget(self.auto_backup)

        auto_row.addWidget(QLabel("Interval:"))
        self.backup_interval = QComboBox()
        self.backup_interval.setObjectName("settingsCombo")
        self.backup_interval.addItems(["Daily", "Weekly", "Monthly"])
        auto_row.addWidget(self.backup_interval)
        save_auto_btn = QPushButton("Save")
        save_auto_btn.setObjectName("settingsAccentBtn")
        save_auto_btn.setFixedHeight(32)
        save_auto_btn.setFixedWidth(80)
        save_auto_btn.setCursor(Qt.PointingHandCursor)
        save_auto_btn.clicked.connect(self._save_backup_settings)
        auto_row.addWidget(save_auto_btn)
        auto_row.addStretch()
        actions_layout.addLayout(auto_row)

        layout.addWidget(actions_card)

        history_label = QLabel("Backup History")
        history_label.setObjectName("subTitle")
        hf = QFont()
        hf.setPointSize(14)
        hf.setBold(True)
        history_label.setFont(hf)
        layout.addWidget(history_label)

        self.backup_table = QTableWidget()
        self.backup_table.setObjectName("backupTable")
        self.backup_table.setColumnCount(4)
        self.backup_table.setHorizontalHeaderLabels(["Filename", "Size", "Date", "Action"])
        self.backup_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.backup_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.backup_table.verticalHeader().setVisible(False)
        self.backup_table.horizontalHeader().setStretchLastSection(True)
        self.backup_table.setAlternatingRowColors(True)
        layout.addWidget(self.backup_table, 1)

        return page

    def _build_theme_page(self):
        page = QFrame()
        page.setObjectName("settingsPage")
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setObjectName("settingsScroll")

        container = QWidget()
        container.setObjectName("formContainer")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        title = QLabel("Theme & Appearance")
        title.setObjectName("sectionTitle")
        tf = QFont()
        tf.setPointSize(20)
        tf.setBold(True)
        title.setFont(tf)
        layout.addWidget(title)

        desc = QLabel("Choose from 10 professionally designed color themes for your store.")
        desc.setObjectName("sectionDesc")
        layout.addWidget(desc)

        form_card = QFrame()
        form_card.setObjectName("formCard")
        card_layout = QVBoxLayout(form_card)
        card_layout.setSpacing(16)
        card_layout.setContentsMargins(24, 24, 24, 24)

        from app.config import ThemeManager

        row_layout = None
        self.theme_buttons = {}
        current_idx = ThemeManager._current
        themes = ThemeManager.get_theme_list()

        for i, (idx, name, icon, primary) in enumerate(themes):
            if i % 4 == 0:
                row_layout = QHBoxLayout()
                row_layout.setSpacing(12)
                card_layout.addLayout(row_layout)

            swatch_frame = QFrame()
            swatch_frame.setObjectName("themeSwatchCard")
            swatch_frame.setFixedSize(180, 110)
            swatch_frame.setCursor(Qt.PointingHandCursor)
            swatch_layout = QVBoxLayout(swatch_frame)
            swatch_layout.setSpacing(6)
            swatch_layout.setContentsMargins(12, 12, 12, 12)
            swatch_layout.setAlignment(Qt.AlignCenter)

            preview = QFrame()
            preview.setFixedSize(40, 40)
            r, g, b = int(primary[1:3], 16), int(primary[3:5], 16), int(primary[5:7], 16)
            preview.setStyleSheet(
                f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, "
                f"stop:0 {primary}, stop:1 rgb({min(255,r+50)},{min(255,g+50)},{min(255,b+50)})); "
                f"border-radius: 12px; border: 2px solid rgba(255,255,255,0.4);"
            )
            swatch_layout.addWidget(preview, 0, Qt.AlignCenter)

            name_label = QLabel(f"{icon}  {name}")
            name_label.setObjectName("themeSwatchName")
            name_label.setAlignment(Qt.AlignCenter)
            nf = QFont()
            nf.setPointSize(11)
            nf.setBold(True)
            name_label.setFont(nf)
            swatch_layout.addWidget(name_label)

            is_active = idx == current_idx
            border_color = primary if is_active else "#E2E8F0"
            name_color = "#0F172A" if is_active else "#64748B"
            swatch_frame.setStyleSheet(
                f"QFrame#themeSwatchCard {{ background-color: #FFFFFF; "
                f"border: {3 if is_active else 2}px solid {border_color}; border-radius: 14px; }}"
                f"QLabel#themeSwatchName {{ color: {name_color}; background: transparent; }}"
            )
            swatch_frame.mousePressEvent = lambda event, i=idx: self._apply_theme_from_settings(i)
            self.theme_buttons[idx] = swatch_frame
            row_layout.addWidget(swatch_frame)

        card_layout.addStretch()
        layout.addWidget(form_card)

        note = QLabel("💡 The theme selector is also available in the top navigation bar.")
        note.setObjectName("sectionDesc")
        layout.addWidget(note)

        layout.addStretch()
        scroll.setWidget(container)

        page_layout = QVBoxLayout(page)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(scroll)
        return page

    def _apply_theme_from_settings(self, index):
        from app.config import ThemeManager
        from PySide6.QtWidgets import QApplication
        ThemeManager.set_theme(index)
        app = QApplication.instance()
        if app:
            for widget in app.topLevelWidgets():
                if hasattr(widget, 'apply_theme'):
                    widget.apply_theme()
        self.apply_styles()
        self._refresh_theme_swatches(index)

    def _refresh_theme_swatches(self, active_index):
        from app.config import ThemeManager
        for idx, swatch in getattr(self, "theme_buttons", {}).items():
            primary = ThemeManager.current_theme()["PRIMARY"]
            is_active = idx == active_index
            border_color = primary if is_active else "#E2E8F0"
            name_color = "#0F172A" if is_active else "#64748B"
            swatch.setStyleSheet(
                f"QFrame#themeSwatchCard {{ background-color: #FFFFFF; "
                f"border: {3 if is_active else 2}px solid {border_color}; border-radius: 14px; }}"
            )

    def _build_about_page(self):
        page = QFrame()
        page.setObjectName("settingsPage")

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        container = QWidget()
        container.setObjectName("aboutContainer")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(24)
        layout.setAlignment(Qt.AlignCenter)

        icon = QLabel("🏥")
        icon.setObjectName("aboutIcon")
        i_f = QFont()
        i_f.setPointSize(72)
        icon.setFont(i_f)
        icon.setAlignment(Qt.AlignCenter)
        layout.addWidget(icon)

        app_name = QLabel("MedStore")
        app_name.setObjectName("aboutAppName")
        nf = QFont()
        nf.setPointSize(28)
        nf.setBold(True)
        app_name.setFont(nf)
        app_name.setAlignment(Qt.AlignCenter)
        layout.addWidget(app_name)

        tagline = QLabel("Medical Store Management System")
        tagline.setObjectName("aboutTagline")
        tagline.setAlignment(Qt.AlignCenter)
        layout.addWidget(tagline)

        card = QFrame()
        card.setObjectName("aboutCard")
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(12)
        card_layout.setContentsMargins(24, 24, 24, 24)

        info_items = [
            ("Version", "1.0.0"),
            ("License", "MIT License"),
            ("Developer", "MedStore Development Team"),
            ("Framework", "PySide6 & SQLAlchemy"),
            ("Database", "SQLite"),
        ]

        for label, value in info_items:
            row = QHBoxLayout()
            lbl = QLabel(label + ":")
            lbl.setObjectName("aboutLabel")
            lf = QFont()
            lf.setPointSize(11)
            lf.setBold(True)
            lbl.setFont(lf)
            row.addWidget(lbl)

            val = QLabel(value)
            val.setObjectName("aboutValue")
            row.addWidget(val)
            row.addStretch()
            card_layout.addLayout(row)

        layout.addWidget(card, 0, Qt.AlignCenter)

        copyright_label = QLabel(
            "© 2026 MedStore. All rights reserved.\n"
            "Built with care for healthcare professionals."
        )
        copyright_label.setObjectName("copyrightLabel")
        copyright_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(copyright_label)

        layout.addStretch()
        scroll.setWidget(container)

        page_layout = QVBoxLayout(page)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.addWidget(scroll)
        return page

    def load_data(self):
        if not self.settings_controller:
            return
        store = self.settings_controller.get_store_info()
        if store:
            self.store_name.setText(store.get("name", ""))
            self.logo_path.setText(store.get("logo", ""))
            self.store_address.setPlainText(store.get("address", ""))
            self.store_phone.setText(store.get("phone", ""))
            self.store_email.setText(store.get("email", ""))
        tax = self.settings_controller.get_tax_settings()
        if tax:
            self.gst_input.setText(str(tax.get("gst_percentage", "")))
            self.service_charge.setText(str(tax.get("service_charge", "")))
        backup = self.settings_controller.get_backup_settings()
        if backup:
            self.auto_backup.setChecked(backup.get("auto_backup", False))
            idx = self.backup_interval.findText(backup.get("interval", "Daily"))
            if idx >= 0:
                self.backup_interval.setCurrentIndex(idx)
        self._load_backup_history()

    def _switch_section(self, key):
        if self.active_section:
            btn = self.sidebar_buttons.get(self.active_section)
            if btn:
                btn.setChecked(False)
        self.active_section = key
        btn = self.sidebar_buttons.get(key)
        if btn:
            btn.setChecked(True)
        pages = {"store": 0, "tax": 1, "backup": 2, "theme": 3, "about": 4}
        self.stack.setCurrentIndex(pages.get(key, 0))

    def _browse_logo(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Logo", "", "Images (*.png *.jpg *.jpeg *.bmp)"
        )
        if path:
            self.logo_path.setText(path)

    def _save_store_info(self):
        if not self.settings_controller:
            return
        logo_path = self.logo_path.text().strip()
        data = {
            "name": self.store_name.text().strip(),
            "logo": logo_path,
            "address": self.store_address.toPlainText().strip(),
            "phone": self.store_phone.text().strip(),
            "email": self.store_email.text().strip(),
        }
        self.settings_controller.save_store_info(data)
        if logo_path and os.path.exists(logo_path):
            self._extract_and_apply_theme(logo_path)

    def _extract_and_apply_theme(self, logo_path):
        from app.utils.helpers import extract_colors_from_image, darken_color, lighten_color, is_light_color
        from app.config import ThemeConfig
        colors = extract_colors_from_image(logo_path, 3)
        if colors and len(colors) >= 2:
            primary = colors[0]
            secondary = colors[1] if len(colors) > 1 else lighten_color(primary, 0.7)
            success = colors[2] if len(colors) > 2 else "#10B981"
            theme_colors = {
                "primary": primary,
                "secondary": secondary,
                "success": success,
            }
            ThemeConfig.set_custom_colors(theme_colors)
            from PySide6.QtWidgets import QApplication
            app = QApplication.instance()
            if app:
                for widget in app.topLevelWidgets():
                    if hasattr(widget, 'apply_theme'):
                        widget.apply_theme()
                    if hasattr(widget, 'apply_styles'):
                        widget.apply_styles()
                    for child in widget.findChildren(QFrame) + widget.findChildren(QWidget):
                        if hasattr(child, 'apply_styles'):
                            child.apply_styles()

    def _save_tax_settings(self):
        if not self.settings_controller:
            return
        data = {
            "gst_percentage": self.gst_input.text().strip(),
            "service_charge": self.service_charge.text().strip(),
        }
        self.settings_controller.save_tax_settings(data)

    def _save_backup_settings(self):
        if not self.settings_controller:
            return
        data = {
            "auto_backup": self.auto_backup.isChecked(),
            "interval": self.backup_interval.currentText(),
        }
        self.settings_controller.save_backup_settings(data)
        MessageDialog("Backup Settings", "Auto-backup settings saved.", "success", self).exec()

    def _create_backup(self):
        if not self.settings_controller:
            return
        self.settings_controller.create_backup()
        self._load_backup_history()

    def _restore_backup(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Backup File", "", "Backup Files (*.db *.sqlite *.bak)"
        )
        if path:
            pass

    def refresh(self):
        self.load_data()

    def _load_backup_history(self):
        if not self.settings_controller:
            return
        backups = self.settings_controller.get_backup_history() or []
        self.backup_table.setRowCount(0)
        for i, b in enumerate(backups):
            self.backup_table.insertRow(i)
            self.backup_table.setItem(i, 0, QTableWidgetItem(b.get("filename", "")))
            self.backup_table.setItem(i, 1, QTableWidgetItem(b.get("size", "")))
            self.backup_table.setItem(i, 2, QTableWidgetItem(b.get("date", "")))
            restore_btn = QPushButton("Restore")
            restore_btn.setObjectName("restoreBtn")
            restore_btn.setFixedSize(80, 28)
            restore_btn.clicked.connect(lambda checked, f=b.get("filename", ""): self._restore_backup_file(f))
            self.backup_table.setCellWidget(i, 3, restore_btn)

    def _restore_backup_file(self, filename):
        if self.settings_controller:
            self.settings_controller.restore_backup(filename)

    def apply_styles(self):
        from app.config import ThemeManager
        t = ThemeManager.current_theme()
        p = t["PRIMARY"]
        r, g, b = int(p[1:3], 16), int(p[3:5], 16), int(p[5:7], 16)
        p_lighter = f"rgba({r}, {g}, {b}, 0.1)"
        p_hover = f"#{min(255, r + 30):02X}{min(255, g + 30):02X}{min(255, b + 30):02X}"
        p_dark = f"#{max(0, r - 30):02X}{max(0, g - 30):02X}{max(0, b - 30):02X}"
        if getattr(self, "is_dark", False):
            bg = t["BG_DARK"]
            surface = t["SURFACE_DARK"]
            text = t["TEXT_DARK"]
            text_muted = t["TEXT_MUTED_DARK"]
            border = t["BORDER_DARK"]
            hover = t["HOVER_DARK"]
        else:
            bg = t["BG_LIGHT"]
            surface = t["SURFACE_LIGHT"]
            text = t["TEXT_LIGHT"]
            text_muted = t["TEXT_MUTED_LIGHT"]
            border = t["BORDER_LIGHT"]
            hover = t["HOVER_LIGHT"]

        self.setStyleSheet(f"""
            QFrame#settingsView {{ background-color: {bg}; }}
            QFrame#settingsSidebar {{
                background-color: {surface}; border-right: 1px solid {border};
            }}
            QLabel#sidebarTitle {{
                color: {text}; font-size: 14px; font-weight: bold; background: transparent;
                padding: 0px 8px;
            }}
            QPushButton#settingsNavBtn {{
                background-color: transparent; color: {text_muted}; border: none;
                border-radius: 10px; padding: 8px 16px; font-size: 12px; text-align: left;
            }}
            QPushButton#settingsNavBtn:hover {{
                background-color: {hover}; color: {text};
            }}
            QPushButton#settingsNavBtn:checked {{
                background-color: {p_lighter}; color: {p}; font-weight: bold;
            }}
            QFrame#settingsContent {{ background-color: {bg}; }}
            QFrame#settingsPage {{ background-color: transparent; }}
            QScrollArea#settingsScroll {{ background-color: transparent; border: none; }}
            QWidget#formContainer {{ background-color: transparent; }}
            QLabel#sectionTitle {{
                color: {text}; font-size: 20px; font-weight: bold; background: transparent;
            }}
            QLabel#sectionDesc {{
                color: {text_muted}; font-size: 12px; background: transparent;
            }}
            QLabel#subTitle {{
                color: {text}; font-size: 14px; font-weight: bold; background: transparent;
            }}
            QFrame#formCard {{
                background-color: {surface}; border: 1px solid {border};
                border-radius: 16px;
            }}
            QLineEdit#settingsInput {{
                background-color: {bg}; color: #1E293B; border: 1px solid {border};
                border-radius: 10px; padding: 8px 16px; font-size: 13px;
            }}
            QLineEdit#settingsInput:focus {{
                border: 2px solid {p}; background-color: {surface};
            }}
            QTextEdit#settingsTextarea {{
                background-color: {bg}; color: #1E293B; border: 1px solid {border};
                border-radius: 10px; padding: 8px 16px; font-size: 13px;
            }}
            QTextEdit#settingsTextarea:focus {{
                border: 2px solid {p}; background-color: {surface};
            }}
            QComboBox#settingsCombo {{
                background-color: {surface}; color: #1E293B; border: 1px solid {border};
                border-radius: 8px; padding: 6px 12px; font-size: 11px;
            }}
            QCheckBox#autoBackupCheck {{
                color: #374151; font-size: 12px; spacing: 8px;
            }}
            QCheckBox#autoBackupCheck::indicator {{
                width: 18px; height: 18px; border-radius: 5px; border: 2px solid #CBD5E1;
            }}
            QCheckBox#autoBackupCheck::indicator:checked {{
                background-color: {p}; border-color: {p};
            }}
            QPushButton#primaryBtn {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_hover}, stop:0.3 {p}, stop:1 {p_dark});
                color: #FFFFFF; border: none;
                border-top: 1px solid {p_hover};
                border-radius: 10px; padding: 8px 24px; font-size: 13px; font-weight: bold;
            }}
            QPushButton#primaryBtn:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_hover}, stop:0.3 {p_hover}, stop:1 {p});
            }}
            QPushButton#primaryBtn:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_dark}, stop:1 {p_dark});
                padding-top: 2px;
            }}
            QPushButton#settingsAccentBtn {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_hover}, stop:0.3 {p}, stop:1 {p_dark});
                color: #FFFFFF; border: none;
                border-top: 1px solid {p_hover};
                border-radius: 8px; font-size: 12px; font-weight: bold;
            }}
            QPushButton#settingsAccentBtn:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_hover}, stop:0.3 {p_hover}, stop:1 {p});
            }}
            QPushButton#settingsAccentBtn:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_dark}, stop:1 {p_dark});
                padding-top: 2px;
            }}
            QPushButton#restoreBtn {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #FBBF24, stop:0.3 #F59E0B, stop:1 #D97706);
                color: #FFFFFF; border: none;
                border-top: 1px solid #FCD34D;
                border-radius: 10px; padding: 8px 24px; font-size: 13px; font-weight: bold;
            }}
            QPushButton#restoreBtn:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #FCD34D, stop:0.3 #FBBF24, stop:1 #F59E0B);
            }}
            QPushButton#restoreBtn:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #D97706, stop:1 #B45309);
                padding-top: 2px;
            }}
            QPushButton#browseBtn {{
                background-color: {hover}; color: {text_muted}; border: 1px solid {border};
                border-radius: 10px; font-size: 12px; font-weight: bold;
            }}
            QPushButton#browseBtn:hover {{ background-color: {border}; }}
            QTableWidget#backupTable {{
                background-color: {surface}; alternate-background-color: {bg};
                border: 1px solid {border}; border-radius: 12px; font-size: 12px;
            }}
            QTableWidget#backupTable::item {{ padding: 8px; }}
            QHeaderView::section {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_hover}, stop:0.3 {p}, stop:1 {p_dark});
                color: #FFFFFF; padding: 10px;
                border: none; font-size: 12px; font-weight: bold;
            }}
            QFrame#aboutContainer {{ background-color: transparent; }}
            QLabel#aboutIcon {{ background: transparent; font-size: 72px; }}
            QLabel#aboutAppName {{
                color: {text}; font-size: 28px; font-weight: bold; background: transparent;
            }}
            QLabel#aboutTagline {{
                color: {text_muted}; font-size: 14px; background: transparent;
            }}
            QFrame#aboutCard {{
                background-color: {surface}; border: 1px solid {border};
                border-radius: 16px; min-width: 400px;
            }}
            QLabel#aboutLabel {{ color: #374151; font-size: 11px; background: transparent; }}
            QLabel#aboutValue {{ color: #1E293B; font-size: 11px; background: transparent; }}
            QLabel#copyrightLabel {{
                color: #94A3B8; font-size: 11px; background: transparent;
            }}
        """)
