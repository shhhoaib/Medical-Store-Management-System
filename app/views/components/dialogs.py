from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QTextEdit, QComboBox, QDateEdit, QFrame, QSpacerItem, QSizePolicy,
    QMessageBox, QFormLayout, QScrollArea, QWidget
)
from PySide6.QtCore import Qt, QTimer, QDate, Signal
from PySide6.QtGui import QFont, QColor, QPainter, QBrush, QPen, QDoubleValidator, QIntValidator, QRegularExpressionValidator
from PySide6.QtCore import QRegularExpression


def _theme():
    from app.config import ThemeManager
    return ThemeManager.current_theme()


def _gradient_button(color, radius=8, font_size=12, padding="6px 20px"):
    from app.config import ThemeManager
    return ThemeManager.get_3d_button_style(color=color, radius=radius)


class ConfirmDialog(QDialog):
    def __init__(self, title, message, icon="warning", parent=None):
        super().__init__(parent)
        self.result = False
        self.setWindowTitle(title)
        self.setModal(True)
        self.setFixedSize(400, 200)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.setup_ui(title, message, icon)

    def setup_ui(self, title, message, icon):
        self.setObjectName("confirmDialog")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        header = QFrame()
        header.setObjectName("dialogHeader")
        header.setFixedHeight(80)

        icon_map = {
            "warning": "⚠️",
            "question": "❓",
            "info": "ℹ️",
            "danger": "🚫",
        }

        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(24, 16, 24, 16)
        header_layout.setAlignment(Qt.AlignCenter)

        icon_label = QLabel(icon_map.get(icon, "ℹ️"))
        icon_label.setObjectName("dialogIcon")
        icon_font = QFont()
        icon_font.setPointSize(28)
        icon_label.setFont(icon_font)
        header_layout.addWidget(icon_label)

        title_label = QLabel(title)
        title_label.setObjectName("dialogTitle")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        header_layout.addWidget(title_label)

        layout.addWidget(header)

        body = QFrame()
        body.setObjectName("dialogBody")
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(24, 20, 24, 20)

        msg_label = QLabel(message)
        msg_label.setObjectName("dialogMessage")
        msg_label.setWordWrap(True)
        msg_font = QFont()
        msg_font.setPointSize(11)
        msg_label.setFont(msg_font)
        body_layout.addWidget(msg_label)

        body_layout.addStretch()

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)

        btn_layout.addStretch()

        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setObjectName("dialogCancelBtn")
        self.cancel_btn.setFixedSize(100, 36)
        self.cancel_btn.setCursor(Qt.PointingHandCursor)
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_btn)

        self.confirm_btn = QPushButton("Confirm")
        self.confirm_btn.setObjectName("dialogConfirmBtn")
        self.confirm_btn.setFixedSize(100, 36)
        self.confirm_btn.setCursor(Qt.PointingHandCursor)
        self.confirm_btn.clicked.connect(self.accept)
        btn_layout.addWidget(self.confirm_btn)

        body_layout.addLayout(btn_layout)

        layout.addWidget(body, 1)

        self.apply_styles()

    def apply_styles(self):
        t = _theme()
        p = t["PRIMARY"]
        grad = ThemeConfig_gradient()
        self.setStyleSheet(f"""
            QDialog#confirmDialog {{
                background-color: {t["SURFACE_LIGHT"]};
                border-radius: 12px;
            }}
            QFrame#dialogHeader {{
                background: {grad};
                border: none;
                border-top-left-radius: 12px;
                border-top-right-radius: 12px;
            }}
            QLabel#dialogTitle {{
                color: white;
                font-size: 16px;
                font-weight: bold;
                background: transparent;
            }}
            QLabel#dialogIcon {{
                background: transparent;
                font-size: 28px;
            }}
            QFrame#dialogBody {{
                background-color: {t["SURFACE_LIGHT"]};
                border: none;
                border-bottom-left-radius: 12px;
                border-bottom-right-radius: 12px;
            }}
            QLabel#dialogMessage {{
                color: #475569;
                font-size: 11px;
                background: transparent;
            }}
            QPushButton#dialogCancelBtn {{
                background-color: {t["BG_LIGHT"]};
                color: #475569;
                border: 1px solid {t["BORDER_LIGHT"]};
                border-radius: 8px;
                font-size: 12px;
                font-weight: bold;
            }}
            QPushButton#dialogCancelBtn:hover {{
                background-color: {t["HOVER_LIGHT"]};
            }}
        """)
        self.confirm_btn.setStyleSheet(_gradient_button(p, radius=8))

    def accept(self):
        self.result = True
        super().accept()

    def reject(self):
        self.result = False
        super().reject()

    @staticmethod
    def show_confirm(title, message, icon="warning", parent=None):
        dialog = ConfirmDialog(title, message, icon, parent)
        dialog.exec()
        return dialog.result


def ThemeConfig_gradient():
    from app.config import ThemeConfig
    return ThemeConfig.get_header_gradient()


class InputDialog(QDialog):
    def __init__(self, title, fields, parent=None):
        super().__init__(parent)
        self.fields = fields
        self.field_widgets = {}
        self.setWindowTitle(title)
        self.setModal(True)
        self.setFixedSize(450, 400)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.setup_ui(title)

    def setup_ui(self, title):
        self.setObjectName("inputDialog")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        header = QFrame()
        header.setObjectName("dialogHeader")
        header.setFixedHeight(60)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(24, 0, 24, 0)
        title_label = QLabel(title)
        title_label.setObjectName("dialogTitle")
        title_font = QFont()
        title_font.setPointSize(15)
        title_font.setBold(True)
        title_label.setFont(title_font)
        header_layout.addWidget(title_label)
        layout.addWidget(header)

        body = QFrame()
        body.setObjectName("dialogBody")
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(24, 20, 24, 20)
        body_layout.setSpacing(12)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll_widget = QWidget()
        scroll_widget.setObjectName("scrollWidget")
        form_layout = QFormLayout(scroll_widget)
        form_layout.setSpacing(10)
        form_layout.setContentsMargins(0, 0, 0, 0)

        for field in self.fields:
            label_text = field.get("label", "")
            field_type = field.get("type", "text")
            default = field.get("default", "")
            required = field.get("required", False)
            options = field.get("options", [])

            req_indicator = " *" if required else ""
            lbl = QLabel(f"{label_text}{req_indicator}")
            lbl.setObjectName("fieldLabel")
            lbl_font = QFont()
            lbl_font.setPointSize(10)
            lbl.setFont(lbl_font)

            widget = None
            if field_type == "textarea":
                widget = QTextEdit()
                widget.setObjectName("fieldTextarea")
                widget.setFixedHeight(80)
                widget.setPlainText(str(default))
            elif field_type == "combobox":
                widget = QComboBox()
                widget.setObjectName("fieldCombobox")
                widget.addItems(options)
                if default:
                    idx = widget.findText(str(default))
                    if idx >= 0:
                        widget.setCurrentIndex(idx)
            elif field_type == "date":
                widget = QDateEdit()
                widget.setObjectName("fieldDate")
                widget.setCalendarPopup(True)
                widget.setDate(QDate.currentDate())
                if default:
                    widget.setDate(QDate.fromString(str(default), "yyyy-MM-dd"))
            elif field_type == "number":
                widget = QLineEdit()
                widget.setObjectName("fieldInput")
                widget.setValidator(QDoubleValidator())
                widget.setText(str(default))
            elif field_type == "email":
                widget = QLineEdit()
                widget.setObjectName("fieldInput")
                email_rx = QRegularExpression(r"[^@\s]+@[^@\s]+\.[^@\s]+")
                widget.setValidator(QRegularExpressionValidator(email_rx))
                widget.setText(str(default))
            elif field_type == "password":
                widget = QLineEdit()
                widget.setObjectName("fieldInput")
                widget.setEchoMode(QLineEdit.Password)
                widget.setText(str(default))
            else:
                widget = QLineEdit()
                widget.setObjectName("fieldInput")
                widget.setText(str(default))

            if widget:
                self.field_widgets[label_text] = widget
                form_layout.addRow(lbl, widget)

        scroll.setWidget(scroll_widget)
        body_layout.addWidget(scroll, 1)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        btn_layout.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("dialogCancelBtn")
        cancel_btn.setFixedSize(100, 36)
        cancel_btn.setCursor(Qt.PointingHandCursor)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        save_btn = QPushButton("Save")
        save_btn.setObjectName("dialogConfirmBtn")
        save_btn.setFixedSize(100, 36)
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.clicked.connect(self._validate_and_accept)
        btn_layout.addWidget(save_btn)

        body_layout.addLayout(btn_layout)

        layout.addWidget(body, 1)

        self.apply_styles()

    def _validate_and_accept(self):
        for field in self.fields:
            label = field.get("label", "")
            required = field.get("required", False)
            widget = self.field_widgets.get(label)
            if not widget:
                continue
            value = self._get_widget_value(widget)
            if required and not value.strip():
                return
        self.accept()

    def _get_widget_value(self, widget):
        if isinstance(widget, QLineEdit):
            return widget.text()
        elif isinstance(widget, QTextEdit):
            return widget.toPlainText()
        elif isinstance(widget, QComboBox):
            return widget.currentText()
        elif isinstance(widget, QDateEdit):
            return widget.date().toString("yyyy-MM-dd")
        return ""

    def get_values(self):
        result = {}
        for field in self.fields:
            label = field.get("label", "")
            widget = self.field_widgets.get(label)
            if widget:
                result[label.lower().replace(" ", "_")] = self._get_widget_value(widget)
        return result

    def apply_styles(self):
        t = _theme()
        p = t["PRIMARY"]
        grad = ThemeConfig_gradient()
        self.setStyleSheet(f"""
            QDialog#inputDialog {{
                background-color: {t["SURFACE_LIGHT"]};
                border-radius: 12px;
            }}
            QFrame#dialogHeader {{
                background: {grad};
                border: none;
                border-top-left-radius: 12px;
                border-top-right-radius: 12px;
            }}
            QLabel#dialogTitle {{
                color: white;
                font-size: 15px;
                font-weight: bold;
                background: transparent;
            }}
            QFrame#dialogBody {{
                background-color: {t["SURFACE_LIGHT"]};
                border: none;
                border-bottom-left-radius: 12px;
                border-bottom-right-radius: 12px;
            }}
            QWidget#scrollWidget {{
                background-color: transparent;
            }}
            QLabel#fieldLabel {{
                color: #374151;
                font-size: 10px;
                font-weight: bold;
                background: transparent;
            }}
            QLineEdit#fieldInput {{
                background-color: {t["BG_LIGHT"]};
                color: #1E293B;
                border: 1px solid {t["BORDER_LIGHT"]};
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 12px;
            }}
            QLineEdit#fieldInput:focus {{
                border: 2px solid {p};
                background-color: {t["SURFACE_LIGHT"]};
            }}
            QTextEdit#fieldTextarea {{
                background-color: {t["BG_LIGHT"]};
                color: #1E293B;
                border: 1px solid {t["BORDER_LIGHT"]};
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 12px;
            }}
            QTextEdit#fieldTextarea:focus {{
                border: 2px solid {p};
                background-color: {t["SURFACE_LIGHT"]};
            }}
            QComboBox#fieldCombobox {{
                background-color: {t["BG_LIGHT"]};
                color: #1E293B;
                border: 1px solid {t["BORDER_LIGHT"]};
                border-radius: 6px;
                padding: 6px 12px;
                font-size: 12px;
                min-height: 24px;
            }}
            QComboBox#fieldCombobox:focus {{
                border: 2px solid {p};
            }}
            QComboBox#fieldCombobox::drop-down {{
                border: none;
                width: 24px;
            }}
            QDateEdit#fieldDate {{
                background-color: {t["BG_LIGHT"]};
                color: #1E293B;
                border: 1px solid {t["BORDER_LIGHT"]};
                border-radius: 6px;
                padding: 6px 12px;
                font-size: 12px;
                min-height: 24px;
            }}
            QDateEdit#fieldDate:focus {{
                border: 2px solid {p};
            }}
            QPushButton#dialogCancelBtn {{
                background-color: {t["BG_LIGHT"]};
                color: #475569;
                border: 1px solid {t["BORDER_LIGHT"]};
                border-radius: 8px;
                font-size: 12px;
                font-weight: bold;
            }}
            QPushButton#dialogCancelBtn:hover {{
                background-color: {t["HOVER_LIGHT"]};
            }}
        """)

    @staticmethod
    def show_input(title, fields, parent=None):
        dialog = InputDialog(title, fields, parent)
        if dialog.exec():
            return dialog.get_values()
        return None


class MessageDialog(QDialog):
    def __init__(self, title, message, msg_type="info", parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.setFixedSize(360, 180)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setup_ui(title, message, msg_type)

    def setup_ui(self, title, message, msg_type):
        self.setObjectName("messageDialog")

        type_config = {
            "success": ("#10B981", "#D1FAE5", "✅"),
            "error": ("#EF4444", "#FEE2E2", "❌"),
            "warning": ("#F59E0B", "#FEF3C7", "⚠️"),
            "info": ("#3B82F6", "#DBEAFE", "ℹ️"),
        }
        accent, bg, icon = type_config.get(msg_type, type_config["info"])

        outer = QFrame()
        outer.setObjectName("messageOuter")
        outer_layout = QVBoxLayout(outer)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        icon_label = QLabel(icon)
        icon_label.setAlignment(Qt.AlignCenter)
        icon_font = QFont()
        icon_font.setPointSize(36)
        icon_label.setFont(icon_font)
        outer_layout.addWidget(icon_label)

        title_label = QLabel(title)
        title_label.setAlignment(Qt.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title_label.setFont(title_font)
        outer_layout.addWidget(title_label)

        msg_label = QLabel(message)
        msg_label.setAlignment(Qt.AlignCenter)
        msg_label.setWordWrap(True)
        msg_font = QFont()
        msg_font.setPointSize(10)
        msg_label.setFont(msg_font)
        outer_layout.addWidget(msg_label)

        outer_layout.addStretch()

        ok_btn = QPushButton("OK")
        ok_btn.setObjectName("messageOkBtn")
        ok_btn.setFixedSize(120, 36)
        ok_btn.setCursor(Qt.PointingHandCursor)
        ok_btn.clicked.connect(self.accept)
        outer_layout.addWidget(ok_btn, 0, Qt.AlignCenter)

        outer.setStyleSheet(f"""
            QFrame#messageOuter {{
                background-color: white;
                border-radius: 16px;
                border: 1px solid {accent}44;
                padding: 20px;
            }}
            QLabel {{
                background: transparent;
                color: #1E293B;
            }}
            QPushButton#messageOkBtn {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {accent}DD, stop:0.3 {accent}, stop:1 {accent});
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 12px;
                font-weight: bold;
            }}
            QPushButton#messageOkBtn:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {accent}, stop:1 {accent}CC);
            }}
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.addWidget(outer)

        if msg_type == "success":
            QTimer.singleShot(3000, self.accept)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(QColor(0, 0, 0, 60))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(self.rect(), 16, 16)


CATEGORIES = [
    "Pain Relief", "Antibiotics", "Gastrointestinal", "Diabetes",
    "Cardiovascular", "Respiratory", "Allergy", "Antifungal",
    "CNS", "Anti-inflammatory", "Thyroid", "Antiviral",
    "Vitamins & Supplements", "Dermatology", "Eye Care", "Ear Care",
    "Pediatrics", "Gynecology", "Orthopedics", "Oncology",
    "Psychiatry", "Neurology", "Hepatology", "Nephrology",
    "Hematology", "Immunology", "Dental Care", "First Aid",
    "Herbal & Traditional", "Veterinary", "Surgical Supplies",
    "Diagnostic Reagents", "Disinfectants", "Contraceptives",
]

DOSAGE_FORMS = [
    "Tablet", "Capsule", "Syrup", "Suspension", "Injection",
    "Inhaler", "Cream", "Ointment", "Gel", "Lotion",
    "Drops", "Spray", "Patch", "Suppository", "Powder",
    "Granules", "Solution", "Sachet", "Vial", "Ampoule",
]

UNIT_TYPES = ["Piece", "Box", "Strip", "Bottle", "Vial", "Tube", "Pack", "Sachet"]


class MedicineFormDialog(QDialog):
    def __init__(self, medicine_data=None, parent=None):
        super().__init__(parent)
        self.medicine_data = medicine_data
        self.setWindowTitle("Add Medicine" if not medicine_data else "Edit Medicine")
        self.setModal(True)
        self.setFixedSize(620, 680)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.setup_ui()

    def setup_ui(self):
        self.setObjectName("formDialog")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        header = QFrame()
        header.setObjectName("dialogHeader")
        header.setFixedHeight(60)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(24, 0, 24, 0)
        title_text = "Add Medicine" if not self.medicine_data else "Edit Medicine"
        title_label = QLabel(title_text)
        title_label.setObjectName("dialogTitle")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        header_layout.addWidget(title_label)
        layout.addWidget(header)

        body = QFrame()
        body.setObjectName("dialogBody")
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(24, 16, 24, 16)
        body_layout.setSpacing(8)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll_widget = QWidget()
        scroll_widget.setObjectName("scrollWidget")
        main_form_layout = QVBoxLayout(scroll_widget)
        main_form_layout.setSpacing(12)
        main_form_layout.setContentsMargins(0, 0, 0, 0)

        def make_section(title_text):
            section = QFrame()
            section.setObjectName("formSection")
            sl = QVBoxLayout(section)
            sl.setContentsMargins(0, 0, 0, 0)
            sl.setSpacing(10)
            st = QLabel(title_text)
            st.setObjectName("formSectionTitle")
            sf = QFont()
            sf.setPointSize(11)
            sf.setBold(True)
            st.setFont(sf)
            sl.addWidget(st)
            fl = QFormLayout()
            fl.setSpacing(8)
            fl.setContentsMargins(0, 0, 0, 0)
            sl.addLayout(fl)
            main_form_layout.addWidget(section)
            return fl

        def add_field(form, key, label, required, field_type="text", options=None):
            req = " *" if required else ""
            lbl = QLabel(f"{label}{req}")
            lbl.setObjectName("fieldLabel")
            lf = QFont()
            lf.setPointSize(10)
            lbl.setFont(lf)

            if field_type == "combobox":
                from PySide6.QtWidgets import QComboBox
                inp = QComboBox()
                inp.setObjectName("fieldCombobox")
                inp.setEditable(True)
                inp.setInsertPolicy(QComboBox.NoInsert)
                if options:
                    inp.addItems(options)
                if self.medicine_data and key in self.medicine_data:
                    idx = inp.findText(str(self.medicine_data[key]))
                    if idx >= 0:
                        inp.setCurrentIndex(idx)
                    else:
                        inp.setCurrentText(str(self.medicine_data[key]))
            elif field_type == "textarea":
                inp = QTextEdit()
                inp.setObjectName("fieldTextarea")
                inp.setFixedHeight(70)
                if self.medicine_data and key in self.medicine_data:
                    inp.setPlainText(str(self.medicine_data[key]))
            elif field_type == "date":
                inp = QDateEdit()
                inp.setObjectName("fieldDate")
                inp.setCalendarPopup(True)
                if self.medicine_data and key in self.medicine_data:
                    inp.setDate(QDate.fromString(str(self.medicine_data[key]), "yyyy-MM-dd"))
            else:
                inp = QLineEdit()
                inp.setObjectName("fieldInput")
                if self.medicine_data and key in self.medicine_data:
                    inp.setText(str(self.medicine_data[key]))
            self.inputs[key] = inp
            form.addRow(lbl, inp)

        self.inputs = {}

        # Basic Information
        basic = make_section("Basic Information")
        add_field(basic, "name", "Medicine Name", True)
        add_field(basic, "generic_name", "Generic Name", False)
        add_field(basic, "brand", "Brand", False)
        add_field(basic, "category", "Category", True, "combobox", CATEGORIES)
        add_field(basic, "company", "Company", False)
        add_field(basic, "manufacturer", "Manufacturer", False)

        # Dosage & Strength
        dosage_sec = make_section("Dosage & Strength Details")
        add_field(dosage_sec, "dosage_form", "Dosage Form", False, "combobox", DOSAGE_FORMS)
        add_field(dosage_sec, "strength", "Strength (e.g., 500mg)", False)

        # Pricing
        price_sec = make_section("Pricing Information")
        add_field(price_sec, "unit_type", "Unit Type", False, "combobox", UNIT_TYPES)
        add_field(price_sec, "pack_size", "Pack Size (units/pack)", False)
        add_field(price_sec, "price_per_unit", "Price Per Unit (e.g., per tablet)", False)
        add_field(price_sec, "price_per_pack", "Price Per Pack/Box", False)
        add_field(price_sec, "purchase_price", "Purchase Price", True)
        add_field(price_sec, "sale_price", "Sale Price", True)

        # Stock & Expiry
        stock_sec = make_section("Stock & Expiry Details")
        add_field(stock_sec, "quantity", "Current Quantity", False)
        add_field(stock_sec, "min_stock_level", "Min Stock Level", False)
        add_field(stock_sec, "batch_number", "Batch Number", False)
        add_field(stock_sec, "barcode", "Barcode", False)
        add_field(stock_sec, "manufacturing_date", "Manufacturing Date", False, "date")
        add_field(stock_sec, "expiry_date", "Expiry Date", False, "date")
        add_field(stock_sec, "storage_instructions", "Storage Instructions", False, "textarea")

        scroll.setWidget(scroll_widget)
        body_layout.addWidget(scroll, 1)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        btn_layout.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("dialogCancelBtn")
        cancel_btn.setFixedSize(110, 38)
        cancel_btn.setCursor(Qt.PointingHandCursor)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        save_btn = QPushButton("💾 Save Medicine")
        save_btn.setObjectName("dialogConfirmBtn")
        save_btn.setFixedSize(140, 38)
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.clicked.connect(self._save)
        btn_layout.addWidget(save_btn)

        body_layout.addLayout(btn_layout)
        layout.addWidget(body, 1)

        self.apply_styles()

    def _save(self):
        required_keys = ["name", "category", "purchase_price", "sale_price"]
        for key in required_keys:
            inp = self.inputs.get(key)
            if inp:
                text = ""
                if isinstance(inp, QLineEdit):
                    text = inp.text().strip()
                elif isinstance(inp, QComboBox):
                    text = inp.currentText().strip()
                if not text:
                    return
        self.accept()

    def get_data(self):
        data = {}
        for key, inp in self.inputs.items():
            if isinstance(inp, QTextEdit):
                data[key] = inp.toPlainText().strip()
            elif isinstance(inp, QDateEdit):
                data[key] = inp.date().toString("yyyy-MM-dd")
            elif isinstance(inp, QComboBox):
                data[key] = inp.currentText().strip()
            else:
                data[key] = inp.text().strip()
        return data

    def apply_styles(self):
        t = _theme()
        primary = t["PRIMARY"]
        p = primary
        r, g, b = int(p[1:3], 16), int(p[3:5], 16), int(p[5:7], 16)
        p_hover = f"#{min(255,r+20):02X}{min(255,g+20):02X}{min(255,b+20):02X}"
        primary_hover = p_hover
        primary_grad = ThemeConfig_gradient()
        self.setStyleSheet(f"""
            QDialog#formDialog {{ background-color: #FFFFFF; border-radius: 14px; }}
            QFrame#dialogHeader {{
                background: {primary_grad};
                border: none; border-top-left-radius: 14px; border-top-right-radius: 14px;
            }}
            QLabel#dialogTitle {{ color: white; font-size: 16px; font-weight: bold; background: transparent; }}
            QFrame#dialogBody {{ background-color: #FFFFFF; border: none; border-bottom-left-radius: 14px; border-bottom-right-radius: 14px; }}
            QWidget#scrollWidget {{ background-color: transparent; }}
            QFrame#formSection {{ background-color: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 10px; padding: 12px; }}
            QLabel#formSectionTitle {{ color: {primary}; font-size: 11px; font-weight: bold; background: transparent; padding: 0px; }}
            QLabel#fieldLabel {{ color: #374151; font-size: 10px; font-weight: bold; background: transparent; }}
            QLineEdit#fieldInput {{
                background-color: #FFFFFF; color: #1E293B; border: 1px solid #E2E8F0;
                border-radius: 8px; padding: 8px 12px; font-size: 12px; min-height: 20px;
            }}
            QLineEdit#fieldInput:focus {{ border: 2px solid {primary}; background-color: #FFFFFF; }}
            QComboBox#fieldCombobox {{
                background-color: #FFFFFF; color: #1E293B; border: 1px solid #E2E8F0;
                border-radius: 8px; padding: 6px 12px; font-size: 12px; min-height: 24px;
            }}
            QComboBox#fieldCombobox:focus {{ border: 2px solid {primary}; }}
            QComboBox#fieldCombobox::drop-down {{ border: none; width: 28px; }}
            QComboBox#fieldCombobox::down-arrow {{ width: 10px; height: 10px; }}
            QTextEdit#fieldTextarea {{
                background-color: #FFFFFF; color: #1E293B; border: 1px solid #E2E8F0;
                border-radius: 8px; padding: 8px 12px; font-size: 12px;
            }}
            QTextEdit#fieldTextarea:focus {{ border: 2px solid {primary}; }}
            QDateEdit#fieldDate {{
                background-color: #FFFFFF; color: #1E293B; border: 1px solid #E2E8F0;
                border-radius: 8px; padding: 6px 12px; font-size: 12px; min-height: 24px;
            }}
            QDateEdit#fieldDate:focus {{ border: 2px solid {primary}; }}
            QDateEdit#fieldDate::drop-down {{ border: none; width: 28px; }}
            QPushButton#dialogCancelBtn {{
                background-color: #F1F5F9; color: #475569; border: 1px solid #E2E8F0;
                border-radius: 10px; font-size: 13px; font-weight: bold;
            }}
            QPushButton#dialogCancelBtn:hover {{ background-color: #E2E8F0; }}
        """)
        save_btn = self.findChild(QPushButton, "dialogConfirmBtn")
        if save_btn:
            save_btn.setStyleSheet(_gradient_button(primary, radius=10, font_size=13))

    def _update_confirm_style(self):
        pass


class CustomerFormDialog(QDialog):
    def __init__(self, customer_data=None, parent=None):
        super().__init__(parent)
        self.customer_data = customer_data
        self.setWindowTitle("Add Customer" if not customer_data else "Edit Customer")
        self.setModal(True)
        self.setFixedSize(500, 450)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.setup_ui()

    def setup_ui(self):
        self.setObjectName("formDialog")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        header = QFrame()
        header.setObjectName("dialogHeader")
        header.setFixedHeight(60)
        hl = QHBoxLayout(header)
        hl.setContentsMargins(24, 0, 24, 0)
        t = QLabel("Add Customer" if not self.customer_data else "Edit Customer")
        t.setObjectName("dialogTitle")
        tf = QFont()
        tf.setPointSize(15)
        tf.setBold(True)
        t.setFont(tf)
        hl.addWidget(t)
        layout.addWidget(header)

        body = QFrame()
        body.setObjectName("dialogBody")
        bl = QVBoxLayout(body)
        bl.setContentsMargins(24, 20, 24, 20)
        bl.setSpacing(12)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        sw = QWidget()
        sw.setObjectName("scrollWidget")
        fl = QFormLayout(sw)
        fl.setSpacing(10)
        fl.setContentsMargins(0, 0, 0, 0)

        fields = [
            ("name", "Full Name", True),
            ("phone", "Phone Number", True),
            ("address", "Address", False),
        ]

        self.inputs = {}
        for key, label, required in fields:
            r = " *" if required else ""
            lbl = QLabel(f"{label}{r}")
            lbl.setObjectName("fieldLabel")
            lf = QFont()
            lf.setPointSize(10)
            lbl.setFont(lf)
            if key == "address":
                inp = QTextEdit()
                inp.setObjectName("fieldTextarea")
                inp.setFixedHeight(80)
                if self.customer_data and key in self.customer_data:
                    inp.setPlainText(str(self.customer_data[key]))
            else:
                inp = QLineEdit()
                inp.setObjectName("fieldInput")
                if self.customer_data and key in self.customer_data:
                    inp.setText(str(self.customer_data[key]))
            self.inputs[key] = inp
            fl.addRow(lbl, inp)

        scroll.setWidget(sw)
        bl.addWidget(scroll, 1)

        btnl = QHBoxLayout()
        btnl.addStretch()
        cb = QPushButton("Cancel")
        cb.setObjectName("dialogCancelBtn")
        cb.setFixedSize(100, 36)
        cb.setCursor(Qt.PointingHandCursor)
        cb.clicked.connect(self.reject)
        btnl.addWidget(cb)
        sb = QPushButton("Save")
        sb.setObjectName("dialogConfirmBtn")
        sb.setFixedSize(100, 36)
        sb.setCursor(Qt.PointingHandCursor)
        sb.clicked.connect(self._save)
        btnl.addWidget(sb)
        bl.addLayout(btnl)
        layout.addWidget(body, 1)

        self.apply_styles()

    def _save(self):
        if not self.inputs.get("name", QLineEdit()).text().strip() or not self.inputs.get("phone", QLineEdit()).text().strip():
            return
        self.accept()

    def get_data(self):
        data = {}
        for k, w in self.inputs.items():
            if isinstance(w, QTextEdit):
                data[k] = w.toPlainText().strip()
            else:
                data[k] = w.text().strip()
        return data

    def apply_styles(self):
        t = _theme()
        p = t["PRIMARY"]
        grad = ThemeConfig_gradient()
        self.setStyleSheet(f"""
            QDialog#formDialog {{ background-color: #FFFFFF; border-radius: 12px; }}
            QFrame#dialogHeader {{
                background: {grad};
                border: none; border-top-left-radius: 12px; border-top-right-radius: 12px;
            }}
            QLabel#dialogTitle {{ color: white; font-size: 15px; font-weight: bold; background: transparent; }}
            QFrame#dialogBody {{ background-color: #FFFFFF; border: none; border-bottom-left-radius: 12px; border-bottom-right-radius: 12px; }}
            QWidget#scrollWidget {{ background-color: transparent; }}
            QLabel#fieldLabel {{ color: #374151; font-size: 10px; font-weight: bold; background: transparent; }}
            QLineEdit#fieldInput {{
                background-color: #F9FAFB; color: #1E293B; border: 1px solid #E2E8F0;
                border-radius: 6px; padding: 8px 12px; font-size: 12px;
            }}
            QLineEdit#fieldInput:focus {{ border: 2px solid {p}; background-color: #FFFFFF; }}
            QPushButton#dialogCancelBtn {{
                background-color: #F1F5F9; color: #475569; border: 1px solid #E2E8F0;
                border-radius: 8px; font-size: 12px; font-weight: bold;
            }}
            QPushButton#dialogCancelBtn:hover {{ background-color: #E2E8F0; }}
        """)
        sb = self.findChild(QPushButton, "dialogConfirmBtn")
        if sb:
            sb.setStyleSheet(_gradient_button(p, radius=8))


class SupplierFormDialog(QDialog):
    def __init__(self, supplier_data=None, parent=None):
        super().__init__(parent)
        self.supplier_data = supplier_data
        self.setWindowTitle("Add Supplier" if not supplier_data else "Edit Supplier")
        self.setModal(True)
        self.setFixedSize(500, 450)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.setup_ui()

    def setup_ui(self):
        self.setObjectName("formDialog")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        header = QFrame()
        header.setObjectName("dialogHeader")
        header.setFixedHeight(60)
        hl = QHBoxLayout(header)
        hl.setContentsMargins(24, 0, 24, 0)
        t = QLabel("Add Supplier" if not self.supplier_data else "Edit Supplier")
        t.setObjectName("dialogTitle")
        tf = QFont()
        tf.setPointSize(15)
        tf.setBold(True)
        t.setFont(tf)
        hl.addWidget(t)
        layout.addWidget(header)

        body = QFrame()
        body.setObjectName("dialogBody")
        bl = QVBoxLayout(body)
        bl.setContentsMargins(24, 20, 24, 20)
        bl.setSpacing(12)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        sw = QWidget()
        sw.setObjectName("scrollWidget")
        fl = QFormLayout(sw)
        fl.setSpacing(10)
        fl.setContentsMargins(0, 0, 0, 0)

        fields = [
            ("name", "Company Name", True),
            ("contact_number", "Contact Number", True),
            ("email", "Email", False),
            ("address", "Address", False),
            ("ntn_number", "NTN Number", False),
        ]

        self.inputs = {}
        for key, label, required in fields:
            r = " *" if required else ""
            lbl = QLabel(f"{label}{r}")
            lbl.setObjectName("fieldLabel")
            lf = QFont()
            lf.setPointSize(10)
            lbl.setFont(lf)
            if key == "address":
                inp = QTextEdit()
                inp.setObjectName("fieldTextarea")
                inp.setFixedHeight(80)
                if self.supplier_data and key in self.supplier_data:
                    inp.setPlainText(str(self.supplier_data[key]))
            else:
                inp = QLineEdit()
                inp.setObjectName("fieldInput")
                if self.supplier_data and key in self.supplier_data:
                    inp.setText(str(self.supplier_data[key]))
            self.inputs[key] = inp
            fl.addRow(lbl, inp)

        scroll.setWidget(sw)
        bl.addWidget(scroll, 1)

        btnl = QHBoxLayout()
        btnl.addStretch()
        cb = QPushButton("Cancel")
        cb.setObjectName("dialogCancelBtn")
        cb.setFixedSize(100, 36)
        cb.setCursor(Qt.PointingHandCursor)
        cb.clicked.connect(self.reject)
        btnl.addWidget(cb)
        sb = QPushButton("Save")
        sb.setObjectName("dialogConfirmBtn")
        sb.setFixedSize(100, 36)
        sb.setCursor(Qt.PointingHandCursor)
        sb.clicked.connect(self._save)
        btnl.addWidget(sb)
        bl.addLayout(btnl)
        layout.addWidget(body, 1)

        self.apply_styles()

    def _save(self):
        required = ["name", "contact_number"]
        for k in required:
            inp = self.inputs.get(k)
            if inp and isinstance(inp, QLineEdit) and not inp.text().strip():
                return
        self.accept()

    def get_data(self):
        data = {}
        for k, w in self.inputs.items():
            if isinstance(w, QTextEdit):
                data[k] = w.toPlainText().strip()
            else:
                data[k] = w.text().strip()
        return data

    def apply_styles(self):
        t = _theme()
        p = t["PRIMARY"]
        grad = ThemeConfig_gradient()
        self.setStyleSheet(f"""
            QDialog#formDialog {{ background-color: #FFFFFF; border-radius: 12px; }}
            QFrame#dialogHeader {{
                background: {grad};
                border: none; border-top-left-radius: 12px; border-top-right-radius: 12px;
            }}
            QLabel#dialogTitle {{ color: white; font-size: 15px; font-weight: bold; background: transparent; }}
            QFrame#dialogBody {{ background-color: #FFFFFF; border: none; border-bottom-left-radius: 12px; border-bottom-right-radius: 12px; }}
            QWidget#scrollWidget {{ background-color: transparent; }}
            QLabel#fieldLabel {{ color: #374151; font-size: 10px; font-weight: bold; background: transparent; }}
            QLineEdit#fieldInput {{
                background-color: #F9FAFB; color: #1E293B; border: 1px solid #E2E8F0;
                border-radius: 6px; padding: 8px 12px; font-size: 12px;
            }}
            QLineEdit#fieldInput:focus {{ border: 2px solid {p}; background-color: #FFFFFF; }}
            QPushButton#dialogCancelBtn {{
                background-color: #F1F5F9; color: #475569; border: 1px solid #E2E8F0;
                border-radius: 8px; font-size: 12px; font-weight: bold;
            }}
            QPushButton#dialogCancelBtn:hover {{ background-color: #E2E8F0; }}
        """)
        sb = self.findChild(QPushButton, "dialogConfirmBtn")
        if sb:
            sb.setStyleSheet(_gradient_button(p, radius=8))


class UserFormDialog(QDialog):
    def __init__(self, user_data=None, parent=None):
        super().__init__(parent)
        self.user_data = user_data
        self.setWindowTitle("Add User" if not user_data else "Edit User")
        self.setModal(True)
        self.setFixedSize(500, 480)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.setup_ui()

    def setup_ui(self):
        self.setObjectName("formDialog")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        header = QFrame()
        header.setObjectName("dialogHeader")
        header.setFixedHeight(60)
        hl = QHBoxLayout(header)
        hl.setContentsMargins(24, 0, 24, 0)
        t = QLabel("Add User" if not self.user_data else "Edit User")
        t.setObjectName("dialogTitle")
        tf = QFont()
        tf.setPointSize(15)
        tf.setBold(True)
        t.setFont(tf)
        hl.addWidget(t)
        layout.addWidget(header)

        body = QFrame()
        body.setObjectName("dialogBody")
        bl = QVBoxLayout(body)
        bl.setContentsMargins(24, 20, 24, 20)
        bl.setSpacing(12)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        sw = QWidget()
        sw.setObjectName("scrollWidget")
        fl = QFormLayout(sw)
        fl.setSpacing(10)
        fl.setContentsMargins(0, 0, 0, 0)

        text_fields = [
            ("username", "Username", True),
            ("full_name", "Full Name", True),
            ("email", "Email", True),
            ("phone", "Phone", False),
            ("password", "Password", True),
        ]

        self.inputs = {}
        for key, label, required in text_fields:
            r = " *" if required else ""
            lbl = QLabel(f"{label}{r}")
            lbl.setObjectName("fieldLabel")
            lf = QFont()
            lf.setPointSize(10)
            lbl.setFont(lf)
            inp = QLineEdit()
            inp.setObjectName("fieldInput")
            if key == "password" and self.user_data:
                inp.setPlaceholderText("Leave blank to keep current")
            if self.user_data and key in self.user_data and key != "password":
                inp.setText(str(self.user_data[key]))
            if key == "password":
                inp.setEchoMode(QLineEdit.Password)
            if key == "email":
                email_rx = QRegularExpression(r"[^@\s]+@[^@\s]+\.[^@\s]+")
                inp.setValidator(QRegularExpressionValidator(email_rx))
            self.inputs[key] = inp
            fl.addRow(lbl, inp)

        role_lbl = QLabel("Role *")
        role_lbl.setObjectName("fieldLabel")
        rlf = QFont()
        rlf.setPointSize(10)
        role_lbl.setFont(rlf)
        self.role_combo = QComboBox()
        self.role_combo.setObjectName("fieldCombobox")
        self.role_combo.addItems(["Admin", "Manager", "Pharmacist", "Cashier", "Viewer"])
        if self.user_data and "role" in self.user_data:
            idx = self.role_combo.findText(str(self.user_data["role"]).capitalize())
            if idx >= 0:
                self.role_combo.setCurrentIndex(idx)
        fl.addRow(role_lbl, self.role_combo)

        status_lbl = QLabel("Status")
        status_lbl.setObjectName("fieldLabel")
        slf = QFont()
        slf.setPointSize(10)
        status_lbl.setFont(slf)
        self.status_combo = QComboBox()
        self.status_combo.setObjectName("fieldCombobox")
        self.status_combo.addItems(["Active", "Inactive", "Suspended"])
        if self.user_data and "status" in self.user_data:
            idx = self.status_combo.findText(str(self.user_data["status"]).capitalize())
            if idx >= 0:
                self.status_combo.setCurrentIndex(idx)
        fl.addRow(status_lbl, self.status_combo)

        scroll.setWidget(sw)
        bl.addWidget(scroll, 1)

        btnl = QHBoxLayout()
        btnl.addStretch()
        cb = QPushButton("Cancel")
        cb.setObjectName("dialogCancelBtn")
        cb.setFixedSize(100, 36)
        cb.setCursor(Qt.PointingHandCursor)
        cb.clicked.connect(self.reject)
        btnl.addWidget(cb)
        sb = QPushButton("Save")
        sb.setObjectName("dialogConfirmBtn")
        sb.setFixedSize(100, 36)
        sb.setCursor(Qt.PointingHandCursor)
        sb.clicked.connect(self._save)
        btnl.addWidget(sb)
        bl.addLayout(btnl)
        layout.addWidget(body, 1)

        self.apply_styles()

    def _save(self):
        required = ["username", "full_name", "email"]
        for k in required:
            if not self.inputs.get(k, QLineEdit()).text().strip():
                return
        if not self.user_data:
            if not self.inputs.get("password", QLineEdit()).text().strip():
                return
        self.accept()

    def get_data(self):
        data = {k: w.text().strip() for k, w in self.inputs.items()}
        data["role"] = self.role_combo.currentText()
        data["status"] = self.status_combo.currentText()
        return data

    def apply_styles(self):
        t = _theme()
        p = t["PRIMARY"]
        grad = ThemeConfig_gradient()
        self.setStyleSheet(f"""
            QDialog#formDialog {{ background-color: #FFFFFF; border-radius: 12px; }}
            QFrame#dialogHeader {{
                background: {grad};
                border: none; border-top-left-radius: 12px; border-top-right-radius: 12px;
            }}
            QLabel#dialogTitle {{ color: white; font-size: 15px; font-weight: bold; background: transparent; }}
            QFrame#dialogBody {{ background-color: #FFFFFF; border: none; border-bottom-left-radius: 12px; border-bottom-right-radius: 12px; }}
            QWidget#scrollWidget {{ background-color: transparent; }}
            QLabel#fieldLabel {{ color: #374151; font-size: 10px; font-weight: bold; background: transparent; }}
            QLineEdit#fieldInput {{
                background-color: #F9FAFB; color: #1E293B; border: 1px solid #E2E8F0;
                border-radius: 6px; padding: 8px 12px; font-size: 12px;
            }}
            QLineEdit#fieldInput:focus {{ border: 2px solid {p}; background-color: #FFFFFF; }}
            QComboBox#fieldCombobox {{
                background-color: #F9FAFB; color: #1E293B; border: 1px solid #E2E8F0;
                border-radius: 6px; padding: 6px 12px; font-size: 12px; min-height: 24px;
            }}
            QComboBox#fieldCombobox:focus {{ border: 2px solid {p}; }}
            QComboBox#fieldCombobox::drop-down {{ border: none; width: 24px; }}
            QPushButton#dialogCancelBtn {{
                background-color: #F1F5F9; color: #475569; border: 1px solid #E2E8F0;
                border-radius: 8px; font-size: 12px; font-weight: bold;
            }}
            QPushButton#dialogCancelBtn:hover {{ background-color: #E2E8F0; }}
        """)
        sb = self.findChild(QPushButton, "dialogConfirmBtn")
        if sb:
            sb.setStyleSheet(_gradient_button(p, radius=8))
