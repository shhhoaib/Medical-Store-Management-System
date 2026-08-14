import io, os, base64
from datetime import datetime, timedelta

from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QComboBox, QScrollArea, QWidget, QGridLayout, QSizePolicy,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
    QDialog, QTextEdit, QSpinBox, QDoubleSpinBox, QMessageBox,
    QGraphicsDropShadowEffect, QApplication
)
from PySide6.QtCore import Qt, Signal, QSize, QTimer
from PySide6.QtGui import QFont, QColor, QPixmap, QPainter, QImage

from app.views.components.dialogs import CustomerFormDialog, MessageDialog, ConfirmDialog
from app.database.models import Medicine


def medicine_icon(dosage_form, unit_type=""):
    d = (dosage_form or "").strip().lower()
    u = (unit_type or "").strip().lower()
    if any(k in d for k in ("tablet", "tab", "pill")):
        return "💊"
    if any(k in d for k in ("capsule", "cap")):
        return "💊"
    if any(k in d for k in ("syrup", "suspension", "oral", "solution", "elixir", "emulsion")):
        return "🧪"
    if any(k in d for k in ("syringe", "injection", "injectable", "vial", "amp", "ampoule")):
        return "💉"
    if any(k in d for k in ("inhaler", "spray", "nasal", "aerosol")):
        return "🤧"
    if any(k in d for k in ("cream", "ointment", "gel", "lotion", "salve", "topical")):
        return "🧴"
    if any(k in d for k in ("drop", "eye", "ear", "otic", "ophthalmic")):
        return "👁"
    if any(k in d for k in ("powder", "sachet", "granule", "effervescent")):
        return "🥄"
    if any(k in d for k in ("patch",)):
        return "🩹"
    if any(k in d for k in ("supp",)):
        return "🩹"
    if any(k in u for k in ("bottle")):
        return "🫙"
    if any(k in u for k in ("box", "pack")):
        return "📦"
    if "inject" in d:
        return "💉"
    return "💊"


class ProfessionalReceiptDialog(QDialog):
    def __init__(self, sale_data, items, store_info=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Sale Receipt")
        self.setModal(True)
        self.setMinimumSize(500, 780)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.sale_data = sale_data
        self.items = items
        self.store_info = store_info or {}
        self.build_ui()

    def _generate_qr(self, data: str) -> QPixmap:
        try:
            import qrcode
            qr = qrcode.QRCode(box_size=5, border=2)
            qr.add_data(data)
            qr.make(fit=True)
            img = qr.make_image(fill_color="#1E293B", back_color="#FFFFFF")
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            buf.seek(0)
            pixmap = QPixmap()
            pixmap.loadFromData(buf.getvalue())
            return pixmap
        except Exception:
            return QPixmap()

    def build_ui(self):
        self.setObjectName("receiptDialog")

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(40)
        shadow.setOffset(0, 8)
        shadow.setColor(QColor(0, 0, 0, 50))
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setObjectName("receiptScroll")

        container = QFrame()
        container.setObjectName("receiptPaper")
        cl = QVBoxLayout(container)
        cl.setContentsMargins(36, 30, 36, 24)
        cl.setSpacing(0)

        logo = self.store_info.get("logo", "")
        logo_path = logo if logo and os.path.exists(logo) else None

        header_layout = QHBoxLayout()
        header_layout.setSpacing(16)

        if logo_path:
            pix = QPixmap(logo_path).scaled(72, 72, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            logo_lbl = QLabel()
            logo_lbl.setPixmap(pix)
            logo_lbl.setFixedSize(72, 72)
            logo_lbl.setObjectName("receiptLogo")
            logo_container = QFrame()
            logo_container.setObjectName("receiptLogoFrame")
            logo_container.setFixedSize(82, 82)
            lc_layout = QVBoxLayout(logo_container)
            lc_layout.setContentsMargins(5, 5, 5, 5)
            lc_layout.setAlignment(Qt.AlignCenter)
            lc_layout.addWidget(logo_lbl)
            header_layout.addWidget(logo_container)
        else:
            icon_lbl = QLabel("💊")
            icon_lbl.setObjectName("receiptLogoPlaceholder")
            icon_lbl.setFixedSize(72, 72)
            icon_lbl.setAlignment(Qt.AlignCenter)
            header_layout.addWidget(icon_lbl)

        info_col = QVBoxLayout()
        info_col.setSpacing(2)
        store_name = self.store_info.get("name", "MEDICAL STORE")
        name_lbl = QLabel(store_name)
        name_lbl.setObjectName("receiptStoreName")
        nf = QFont()
        nf.setPointSize(20)
        nf.setBold(True)
        name_lbl.setFont(nf)
        info_col.addWidget(name_lbl)

        addr = self.store_info.get("address", "")
        phone = self.store_info.get("phone", "")
        email = self.store_info.get("email", "")
        gst = self.store_info.get("gst", "")
        license_no = self.store_info.get("license", "")
        website = self.store_info.get("website", "")
        if addr:
            addr_lbl = QLabel(addr)
            addr_lbl.setObjectName("receiptInfoLine")
            info_col.addWidget(addr_lbl)
        if phone:
            phone_lbl = QLabel(f"📞 {phone}")
            phone_lbl.setObjectName("receiptInfoLine")
            info_col.addWidget(phone_lbl)
        if email:
            email_lbl = QLabel(f"✉  {email}")
            email_lbl.setObjectName("receiptInfoLine")
            info_col.addWidget(email_lbl)
        info_lines = []
        if gst:
            info_lines.append(f"GST No: {gst}")
        if license_no:
            info_lines.append(f"License: {license_no}")
        if website:
            info_lines.append(website)
        for line in info_lines:
            badge_lbl = QLabel(f"🛈 {line}")
            badge_lbl.setObjectName("receiptBadge")
            info_col.addWidget(badge_lbl)

        header_layout.addLayout(info_col)
        header_layout.addStretch()

        top_print_btn = QPushButton("🖨")
        top_print_btn.setObjectName("receiptTopPrintBtn")
        top_print_btn.setFixedSize(38, 38)
        top_print_btn.setCursor(Qt.PointingHandCursor)
        top_print_btn.setToolTip("Print Receipt")
        top_print_btn.clicked.connect(self._print_receipt)
        header_layout.addWidget(top_print_btn)

        cl.addLayout(header_layout)

        cl.addSpacing(10)
        sep1 = QFrame()
        sep1.setObjectName("receiptSep")
        sep1.setFixedHeight(2)
        cl.addWidget(sep1)
        cl.addSpacing(8)

        inv = self.sale_data.get("invoice", "N/A")
        dt = self.sale_data.get("date", "")
        cust = self.sale_data.get("customer", "Walk-in")
        cashier = self.sale_data.get("cashier", "")
        no_of_items = self.sale_data.get("no_of_items", 0)

        meta_layout = QHBoxLayout()
        meta_layout.setSpacing(20)

        left_meta = QVBoxLayout()
        left_meta.setSpacing(4)
        left_meta.addWidget(self._meta_label(f"Invoice  # {inv}", bold=True))
        left_meta.addWidget(self._meta_label(f"📅 Date: {dt}"))
        left_meta.addWidget(self._meta_label(f"👤 Customer: {cust}"))
        if cashier:
            left_meta.addWidget(self._meta_label(f"🧑⚕️ Attended By: {cashier}"))
        left_meta.addWidget(self._meta_label(f"🧾 Items: {no_of_items}"))
        meta_layout.addLayout(left_meta)
        meta_layout.addStretch()

        qr_data = inv
        qr_pix = self._generate_qr(qr_data)
        if not qr_pix.isNull():
            qr_container = QFrame()
            qr_container.setObjectName("qrFrame")
            qr_container.setFixedSize(84, 84)
            qc_layout = QVBoxLayout(qr_container)
            qc_layout.setContentsMargins(4, 4, 4, 4)
            qc_layout.setAlignment(Qt.AlignCenter)
            qr_lbl = QLabel()
            qr_lbl.setPixmap(qr_pix.scaled(72, 72, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            qr_lbl.setFixedSize(72, 72)
            qr_lbl.setToolTip("Scan this QR code to load the order for returns")
            qc_layout.addWidget(qr_lbl)
            meta_layout.addWidget(qr_container)

        cl.addLayout(meta_layout)
        cl.addSpacing(10)

        sep2 = QFrame()
        sep2.setObjectName("receiptSepLight")
        sep2.setFixedHeight(1)
        cl.addWidget(sep2)
        cl.addSpacing(8)

        table_header = QFrame()
        table_header.setObjectName("receiptTableHeader")
        table_header.setFixedHeight(32)
        th_layout = QHBoxLayout(table_header)
        th_layout.setContentsMargins(12, 0, 12, 0)
        th_layout.setSpacing(0)
        cols = [("Description", 1), ("Qty", 52), ("Unit", 74), ("Amount", 92)]
        for label, w in cols:
            lbl = QLabel(label)
            lbl.setObjectName("receiptColHeader")
            if isinstance(w, int):
                lbl.setFixedWidth(w)
            th_layout.addWidget(lbl)
            if label == "Description":
                th_layout.addStretch()
        cl.addWidget(table_header)

        for idx, item in enumerate(self.items):
            row_frame = QFrame()
            row_frame.setObjectName("receiptItemRow")
            if idx % 2 == 1:
                row_frame.setStyleSheet(row_frame.styleSheet() + "QFrame#receiptItemRow { background-color: #F8FAFC; }")
            item_layout = QHBoxLayout(row_frame)
            item_layout.setContentsMargins(12, 6, 12, 6)
            item_layout.setSpacing(0)
            n_col = QVBoxLayout()
            n_col.setSpacing(0)
            n = QLabel(f"{item.get('icon', '💊')}  {item.get('name', '')}")
            n.setObjectName("receiptItem")
            n_col.addWidget(n)
            price = item.get("price", 0)
            qty = item.get("qty", 1)
            detail = QLabel(f"Rs. {price:,.2f} × {qty}")
            detail.setObjectName("receiptSubLine")
            n_col.addWidget(detail)
            n_wrap = QWidget()
            n_wrap.setLayout(n_col)
            item_layout.addWidget(n_wrap, 1)
            q = QLabel(str(qty))
            q.setObjectName("receiptItem")
            q.setFixedWidth(52)
            q.setAlignment(Qt.AlignCenter)
            item_layout.addWidget(q)
            p = QLabel(f"Rs. {price:,.2f}")
            p.setObjectName("receiptItem")
            p.setFixedWidth(74)
            p.setAlignment(Qt.AlignRight)
            item_layout.addWidget(p)
            t = QLabel(f"Rs. {item.get('total', 0):,.2f}")
            t.setObjectName("receiptItem")
            t.setFixedWidth(92)
            t.setAlignment(Qt.AlignRight)
            item_layout.addWidget(t)
            cl.addWidget(row_frame)

        cl.addSpacing(6)
        sep3 = QFrame()
        sep3.setObjectName("receiptSepLight")
        sep3.setFixedHeight(1)
        cl.addWidget(sep3)
        cl.addSpacing(6)

        subtotal_val = self.sale_data.get("subtotal", 0)
        disc_val = self.sale_data.get("discount", 0)
        tax_val = self.sale_data.get("tax", 0)
        tax_pct = self.sale_data.get("tax_percentage", 0)
        grand_total = self.sale_data.get("total", 0)
        discounted_total = max(0, subtotal_val - disc_val)

        summary_lines = [
            ("No. of Items:", f"{no_of_items}", False),
            ("Subtotal:", f"Rs. {subtotal_val:,.2f}", False),
        ]
        if disc_val > 0:
            summary_lines.append((f"Discount ({disc_val:,.2f}):", f"- Rs. {disc_val:,.2f}", False))
        if disc_val > 0:
            summary_lines.append(("Discounted Amount:", f"Rs. {discounted_total:,.2f}", False))
        if tax_pct > 0:
            summary_lines.append((f"Sales Tax ({tax_pct:.0f}%):", f"+ Rs. {tax_val:,.2f}", False))

        for label, value, _ in summary_lines:
            row_frame = QFrame()
            row_frame.setObjectName("receiptSummaryRow")
            row_layout = QHBoxLayout(row_frame)
            row_layout.setContentsMargins(12, 3, 12, 3)
            row_layout.setSpacing(0)
            row_layout.addStretch()
            lbl = QLabel(label)
            lbl.setObjectName("receiptTotalLabel")
            row_layout.addWidget(lbl)
            vl = QLabel(value)
            vl.setObjectName("receiptTotalValue")
            vl.setFixedWidth(110)
            vl.setAlignment(Qt.AlignRight)
            row_layout.addWidget(vl)
            cl.addWidget(row_frame)

        cl.addSpacing(4)
        sep4 = QFrame()
        sep4.setObjectName("receiptSepThick")
        sep4.setFixedHeight(3)
        cl.addWidget(sep4)
        cl.addSpacing(4)

        grand_row = QFrame()
        grand_row.setObjectName("receiptGrandRow")
        grand_layout = QHBoxLayout(grand_row)
        grand_layout.setContentsMargins(12, 8, 12, 8)
        grand_layout.setSpacing(0)
        grand_layout.addStretch()
        gl = QLabel("FINAL TOTAL")
        gl.setObjectName("receiptGrandLabel")
        gf = QFont()
        gf.setPointSize(14)
        gf.setBold(True)
        gl.setFont(gf)
        grand_layout.addWidget(gl)
        grand_layout.addSpacing(16)
        gv = QLabel(f"Rs. {grand_total:,.2f}")
        gv.setObjectName("receiptGrandValue")
        gv.setFixedWidth(130)
        gv.setAlignment(Qt.AlignRight)
        gv.setFont(gf)
        grand_layout.addWidget(gv)
        cl.addWidget(grand_row)

        cl.addSpacing(10)

        payment_card = QFrame()
        payment_card.setObjectName("receiptPaymentCard")
        payment_card.setFixedHeight(72)
        pm_layout = QHBoxLayout(payment_card)
        pm_layout.setContentsMargins(16, 10, 16, 10)
        pm_layout.setSpacing(16)

        paid = self.sale_data.get("paid", 0)
        change_val = self.sale_data.get("change", 0)
        pm = self.sale_data.get("payment_method", "Cash")

        pm_col = QVBoxLayout()
        pm_col.setSpacing(2)
        pm_label = QLabel("Payment Method")
        pm_label.setObjectName("paymentFieldLabel")
        pm_col.addWidget(pm_label)
        pm_val = QLabel(pm)
        pm_val.setObjectName("paymentFieldValue")
        pm_val.setStyleSheet("color: #2563EB; font-size: 16px; font-weight: bold; background: transparent;")
        pm_col.addWidget(pm_val)
        pm_layout.addLayout(pm_col)

        pm_layout.addStretch()

        paid_col = QVBoxLayout()
        paid_col.setSpacing(2)
        paid_label = QLabel("Amount Paid")
        paid_label.setObjectName("paymentFieldLabel")
        paid_col.addWidget(paid_label)
        paid_val = QLabel(f"Rs. {paid:,.2f}")
        paid_val.setObjectName("paymentFieldValue")
        paid_col.addWidget(paid_val)
        pm_layout.addLayout(paid_col)

        if change_val > 0:
            change_col = QVBoxLayout()
            change_col.setSpacing(2)
            change_label = QLabel("Change")
            change_label.setObjectName("paymentFieldLabel")
            change_col.addWidget(change_label)
            change_val_lbl = QLabel(f"Rs. {change_val:,.2f}")
            change_val_lbl.setObjectName("paymentFieldValue")
            change_val_lbl.setStyleSheet("color: #10B981; font-size: 16px; font-weight: bold; background: transparent;")
            change_col.addWidget(change_val_lbl)
            pm_layout.addLayout(change_col)

        cl.addWidget(payment_card)

        cl.addSpacing(10)
        sep5 = QFrame()
        sep5.setObjectName("receiptSepLight")
        sep5.setFixedHeight(1)
        cl.addWidget(sep5)
        cl.addSpacing(8)

        thanks = QLabel("✨ Thank you for your purchase! ✨")
        thanks.setObjectName("receiptThanks")
        thanks.setAlignment(Qt.AlignCenter)
        cl.addWidget(thanks)

        visit = QLabel("Visit Again 😊")
        visit.setObjectName("receiptVisit")
        visit.setAlignment(Qt.AlignCenter)
        cl.addWidget(visit)

        cl.addSpacing(4)

        barcode_text = QLabel(inv)
        barcode_text.setObjectName("receiptBarcodeText")
        barcode_text.setAlignment(Qt.AlignCenter)
        cl.addWidget(barcode_text)

        cl.addSpacing(8)
        footer_sep = QFrame()
        footer_sep.setObjectName("receiptSepLight")
        footer_sep.setFixedHeight(1)
        cl.addWidget(footer_sep)
        cl.addSpacing(6)

        footer_note = QLabel("🔒 Items once sold are non-refundable unless sealed & unopened. Valid for 7 days only.")
        footer_note.setObjectName("receiptFooterNote")
        footer_note.setAlignment(Qt.AlignCenter)
        footer_note.setWordWrap(True)
        cl.addWidget(footer_note)

        footer_meta = QLabel("Software by Medical Store Management System")
        footer_meta.setObjectName("receiptBarcodeText")
        footer_meta.setAlignment(Qt.AlignCenter)
        cl.addWidget(footer_meta)

        cl.addStretch()
        scroll.setWidget(container)
        layout.addWidget(scroll, 1)

        btn_row = QHBoxLayout()
        btn_row.setContentsMargins(24, 12, 24, 16)
        btn_row.setSpacing(12)

        print_btn = QPushButton("🖨  Print Receipt")
        print_btn.setObjectName("receiptPrintBtn")
        print_btn.setFixedSize(160, 42)
        print_btn.setCursor(Qt.PointingHandCursor)
        print_btn.clicked.connect(self._print_receipt)
        btn_row.addWidget(print_btn)

        btn_row.addStretch()

        close_btn = QPushButton("Close")
        close_btn.setObjectName("receiptCloseBtn")
        close_btn.setFixedSize(120, 42)
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.clicked.connect(self.accept)
        btn_row.addWidget(close_btn)

        layout.addLayout(btn_row)
        self.apply_styles()

    def _meta_label(self, text="", bold=False):
        lbl = QLabel(text)
        lbl.setObjectName("receiptMetaValue")
        if bold:
            f = QFont()
            f.setPointSize(12)
            f.setBold(True)
            lbl.setFont(f)
        return lbl

    def _print_receipt(self):
        from PySide6.QtPrintSupport import QPrinter, QPrintDialog
        printer = QPrinter(QPrinter.HighResolution)
        dialog = QPrintDialog(printer, self)
        if dialog.exec() != QPrintDialog.Accepted:
            return
        painter = QPainter()
        painter.begin(printer)
        font = QFont("Segoe UI", 10)
        painter.setFont(font)
        for w in self.findChildren(QFrame):
            if w.objectName() == "receiptPaper":
                pix = w.grab()
                painter.drawPixmap(50, 50, pix)
                break
        painter.end()

    def apply_styles(self):
        from app.config import ThemeManager
        t = ThemeManager.current_theme()
        p = t["PRIMARY"]
        r, g, b = int(p[1:3], 16), int(p[3:5], 16), int(p[5:7], 16)
        p_light = f"#{min(255, r + 40):02X}{min(255, g + 40):02X}{min(255, b + 40):02X}"
        p_lighter = f"#{min(255, r + 110):02X}{min(255, g + 110):02X}{min(255, b + 110):02X}"
        p_dark = f"#{max(0, r - 30):02X}{max(0, g - 30):02X}{max(0, b - 30):02X}"
        self.setStyleSheet(f"""
            QDialog#receiptDialog {{ background-color: #F1F5F9; border-radius: 18px; }}
            QScrollArea#receiptScroll {{ background-color: transparent; border: none; }}
            QFrame#receiptPaper {{
                background-color: #FFFFFF; border: 1px solid #E2E8F0;
                border-radius: 14px; margin: 12px;
            }}
            QFrame#receiptLogoFrame {{
                background-color: #F0F5FF; border: 2px solid #DBEAFE;
                border-radius: 12px;
            }}
            QLabel#receiptLogoPlaceholder {{
                background-color: #F0F5FF; border: 2px solid #DBEAFE;
                border-radius: 12px; font-size: 28px;
            }}
            QLabel#receiptStoreName {{ color: #0F172A; font-size: 20px; font-weight: bold; background: transparent; letter-spacing: 1px; }}
            QLabel#receiptInfoLine {{ color: #475569; font-size: 10px; background: transparent; }}
            QLabel#receiptBadge {{
                color: {p_dark}; background-color: {p_lighter}25;
                border: 1px solid {p}55; border-radius: 4px;
                font-size: 9px; padding: 1px 6px;
            }}
            QFrame#receiptSep {{ background-color: {p}; border: none; border-radius: 1px; }}
            QFrame#receiptSepLight {{ background-color: #E2E8F0; border: none; }}
            QFrame#receiptSepThick {{ background-color: {p}; border: none; border-radius: 2px; }}
            QFrame#receiptTableHeader {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {p_light}, stop:0.5 {p}, stop:1 {p_dark});
                border-radius: 8px;
            }}
            QLabel#receiptColHeader {{ color: #FFFFFF; font-size: 10px; font-weight: bold; background: transparent; }}
            QFrame#receiptItemRow {{ background-color: transparent; }}
            QLabel#receiptItem {{ color: #1E293B; font-size: 11px; background: transparent; }}
            QLabel#receiptSubLine {{ color: #94A3B8; font-size: 9px; background: transparent; }}
            QLabel#receiptTotalLabel {{ color: #475569; font-size: 11px; background: transparent; }}
            QLabel#receiptTotalValue {{ color: #1E293B; font-size: 11px; font-weight: bold; background: transparent; }}
            QFrame#receiptGrandRow {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {p_lighter}15, stop:1 {p}15);
                border: 1px solid {p}55; border-radius: 10px;
            }}
            QLabel#receiptGrandLabel {{ color: #1E293B; font-size: 14px; font-weight: bold; background: transparent; }}
            QLabel#receiptGrandValue {{ color: {p}; font-size: 17px; font-weight: bold; background: transparent; }}
            QFrame#receiptSummaryRow {{ background-color: transparent; }}
            QFrame#receiptPaymentCard {{
                background-color: #F8FAFC; border: 1px solid #E2E8F0;
                border-radius: 10px;
            }}
            QLabel#paymentFieldLabel {{ color: #94A3B8; font-size: 9px; font-weight: bold; background: transparent; }}
            QLabel#paymentFieldValue {{ color: #1E293B; font-size: 16px; font-weight: bold; background: transparent; }}
            QFrame#qrFrame {{
                background-color: #FFFFFF; border: 2px solid #E2E8F0;
                border-radius: 10px;
            }}
            QLabel#receiptThanks {{ color: {p}; font-size: 14px; font-weight: bold; background: transparent; padding: 4px; }}
            QLabel#receiptVisit {{ color: #64748B; font-size: 11px; background: transparent; padding: 2px; }}
            QLabel#receiptBarcodeText {{ color: #94A3B8; font-size: 9px; font-family: monospace; background: transparent; }}
            QLabel#receiptFooterNote {{ color: #94A3B8; font-size: 9px; background: transparent; padding: 2px; }}
            QLabel#receiptMetaValue {{ color: #334155; font-size: 11px; background: transparent; }}
            QPushButton#receiptPrintBtn {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_light}, stop:0.3 {p}, stop:1 {p_dark});
                color: #FFFFFF; border: none;
                border-top: 1px solid {p_light};
                border-radius: 10px; font-size: 13px; font-weight: bold;
                padding: 0 24px;
            }}
            QPushButton#receiptPrintBtn:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_light}, stop:0.3 {p_light}, stop:1 {p});
            }}
            QPushButton#receiptPrintBtn:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_dark}, stop:1 {p_dark});
                padding-top: 2px;
            }}
            QPushButton#receiptTopPrintBtn {{
                background-color: #F1F5F9; color: #1E293B; border: 1px solid #E2E8F0;
                border-radius: 8px; font-size: 16px;
            }}
            QPushButton#receiptTopPrintBtn:hover {{ background-color: #DBEAFE; border-color: {p}; }}
            QPushButton#receiptCloseBtn {{
                background-color: #F1F5F9; color: #475569; border: 1px solid #E2E8F0;
                border-radius: 10px; font-size: 13px; font-weight: bold;
            }}
            QPushButton#receiptCloseBtn:hover {{ background-color: #E2E8F0; }}
        """)


class ProductCard(QFrame):
    clicked = Signal(object)

    def __init__(self, medicine, parent=None):
        super().__init__(parent)
        self.medicine = medicine
        self.is_dark = False
        self.build_ui()

    def update_theme(self, is_dark):
        from app.config import ThemeManager
        t = ThemeManager.current_theme()
        p = t["PRIMARY"]
        r, g, b = int(p[1:3], 16), int(p[3:5], 16), int(p[5:7], 16)
        p_light = f"#{min(255, r + 40):02X}{min(255, g + 40):02X}{min(255, b + 40):02X}"
        p_dark = f"#{max(0, r - 30):02X}{max(0, g - 30):02X}{max(0, b - 30):02X}"
        self.is_dark = is_dark
        if is_dark:
            surface = t["SURFACE_DARK"]
            hover = t["HOVER_DARK"]
            border = t["BORDER_DARK"]
            text = t["TEXT_DARK"]
            text_muted = t["TEXT_MUTED_DARK"]
        else:
            surface = t["SURFACE_LIGHT"]
            hover = t["HOVER_LIGHT"]
            border = t["BORDER_LIGHT"]
            text = t["TEXT_LIGHT"]
            text_muted = t["TEXT_MUTED_LIGHT"]
        self.setStyleSheet(f"""
            QFrame#productCard {{
                background-color: {surface};
                border: 1px solid {border};
                border-radius: 12px;
            }}
            QFrame#productCard:hover {{
                border: 1px solid {p};
                background-color: {hover};
            }}
            QLabel#productIcon {{ background: transparent; font-size: 32px; }}
            QLabel#productName {{ color: {text}; background: transparent; font-size: 11px; }}
            QLabel#productBrand {{ color: {text_muted}; background: transparent; font-size: 9px; }}
            QLabel#productPrice {{ color: {p}; background: transparent; font-size: 13px; }}
            QPushButton#addToCartBtn {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_light}, stop:0.3 {p}, stop:1 {p_dark});
                color: #FFFFFF; border: none;
                border-top: 1px solid {p_light};
                border-radius: 6px; font-size: 10px; font-weight: bold;
            }}
            QPushButton#addToCartBtn:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_light}, stop:0.3 {p_light}, stop:1 {p});
            }}
            QPushButton#addToCartBtn:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_dark}, stop:1 {p_dark});
                padding-top: 1px;
            }}
            QPushButton#addToCartBtn:disabled {{ background-color: {border}; color: {text_muted}; border: none; }}
        """)

    def build_ui(self):
        self.setObjectName("productCard")
        self.setFixedSize(180, 200)
        self.setCursor(Qt.PointingHandCursor)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(6)
        layout.setAlignment(Qt.AlignCenter)

        icon = QLabel(medicine_icon(self.medicine.dosage_form, self.medicine.unit_type))
        icon.setObjectName("productIcon")
        icon.setAlignment(Qt.AlignCenter)
        if_ = QFont()
        if_.setPointSize(32)
        icon.setFont(if_)
        layout.addWidget(icon)

        name = QLabel(self.medicine.name)
        name.setObjectName("productName")
        name.setAlignment(Qt.AlignCenter)
        name.setWordWrap(True)
        nf = QFont()
        nf.setPointSize(11)
        nf.setBold(True)
        name.setFont(nf)
        layout.addWidget(name)

        brand = QLabel(getattr(self.medicine, "brand", "") or "")
        brand.setObjectName("productBrand")
        brand.setAlignment(Qt.AlignCenter)
        bf = QFont()
        bf.setPointSize(9)
        brand.setFont(bf)
        layout.addWidget(brand)

        price = QLabel(f"Rs. {self.medicine.sale_price:.2f}")
        price.setObjectName("productPrice")
        price.setAlignment(Qt.AlignCenter)
        pf = QFont()
        pf.setPointSize(13)
        pf.setBold(True)
        price.setFont(pf)
        layout.addWidget(price)

        stock = self.medicine.quantity or 0
        min_stock = self.medicine.min_stock_level or 0
        if stock == 0:
            status_text = "Out of Stock"
            status_color = "#EF4444"
        elif stock <= min_stock:
            status_text = f"Low ({stock})"
            status_color = "#F59E0B"
        else:
            status_text = f"In Stock ({stock})"
            status_color = "#10B981"

        status = QLabel(status_text)
        status.setObjectName("productStatus")
        status.setAlignment(Qt.AlignCenter)
        sf = QFont()
        sf.setPointSize(9)
        status.setFont(sf)
        status.setStyleSheet(f"color: {status_color}; background: transparent; font-size: 9px; font-weight: bold;")
        layout.addWidget(status)

        self.add_btn = QPushButton("Add to Cart")
        self.add_btn.setObjectName("addToCartBtn")
        self.add_btn.setFixedHeight(30)
        self.add_btn.setCursor(Qt.PointingHandCursor)
        self.add_btn.clicked.connect(lambda: self.clicked.emit(self.medicine))
        self.add_btn.setEnabled(stock > 0)
        layout.addWidget(self.add_btn)

        self.update_theme(self.is_dark)


class POSView(QFrame):
    def __init__(self, medicine_controller, customer_controller, sale_controller, parent=None):
        super().__init__(parent)
        self.medicine_controller = medicine_controller
        self.customer_controller = customer_controller
        self.sale_controller = sale_controller
        self.settings_controller = None
        self.current_user = None
        self.current_user_id = 1
        self.cart_items = []
        self.held_bills = []
        self.selected_customer = None
        self.edit_invoice = None
        self.is_dark = False
        self.build_ui()

    def set_current_user(self, user):
        self.current_user = user
        self.current_user_id = user.user_id if hasattr(user, 'user_id') else 1

    def set_settings_controller(self, controller):
        self.settings_controller = controller

    def build_ui(self):
        self.setObjectName("posView")

        main = QHBoxLayout(self)
        main.setContentsMargins(0, 0, 0, 0)
        main.setSpacing(0)

        left_panel = QFrame()
        left_panel.setObjectName("posLeftPanel")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(16, 16, 16, 16)
        left_layout.setSpacing(8)

        title_row = QHBoxLayout()
        pos_title = QLabel("🛒 Point of Sale")
        pos_title.setObjectName("pageTitle")
        tf = QFont()
        tf.setPointSize(18)
        tf.setBold(True)
        pos_title.setFont(tf)
        title_row.addWidget(pos_title)
        title_row.addStretch()

        self.return_btn = QPushButton("🔄 Return Order")
        self.return_btn.setObjectName("returnBtn")
        self.return_btn.setFixedHeight(34)
        self.return_btn.setCursor(Qt.PointingHandCursor)
        self.return_btn.clicked.connect(self._open_return_dialog)
        title_row.addWidget(self.return_btn)
        left_layout.addLayout(title_row)

        customer_bar = QHBoxLayout()
        cust_label = QLabel("Customer:")
        cust_label.setObjectName("posLabel")
        cf = QFont()
        cf.setPointSize(11)
        cf.setBold(True)
        cust_label.setFont(cf)
        customer_bar.addWidget(cust_label)

        self.customer_search = QLineEdit()
        self.customer_search.setObjectName("posSearch")
        self.customer_search.setPlaceholderText("Search customer...")
        self.customer_search.setFixedHeight(32)
        self.customer_search.textChanged.connect(self._search_customer)
        customer_bar.addWidget(self.customer_search)

        self.customer_combo = QComboBox()
        self.customer_combo.setObjectName("posCombo")
        self.customer_combo.setFixedHeight(32)
        self.customer_combo.setMinimumWidth(140)
        self.customer_combo.addItem("Walk-in Customer", None)
        customer_bar.addWidget(self.customer_combo)

        new_cust_btn = QPushButton("➕")
        new_cust_btn.setObjectName("smallBtn")
        new_cust_btn.setFixedSize(32, 32)
        new_cust_btn.setCursor(Qt.PointingHandCursor)
        new_cust_btn.clicked.connect(self._add_new_customer)
        customer_bar.addWidget(new_cust_btn)

        left_layout.addLayout(customer_bar)

        cart_title = QLabel("🛒 Shopping Cart")
        cart_title.setObjectName("sectionTitle")
        ctf = QFont()
        ctf.setPointSize(13)
        ctf.setBold(True)
        cart_title.setFont(ctf)
        left_layout.addWidget(cart_title)

        self.status_flash = QLabel("")
        self.status_flash.setObjectName("cartStatus")
        self.status_flash.setStyleSheet("color: #059669; font-size: 11px; font-weight: bold; background: transparent;")
        self.status_flash.hide()
        left_layout.addWidget(self.status_flash)

        self.cart_table = QTableWidget()
        self.cart_table.setObjectName("cartTable")
        self.cart_table.setColumnCount(6)
        self.cart_table.setHorizontalHeaderLabels(["Item", "Qty", "Price", "Total", "", ""])
        self.cart_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.cart_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.cart_table.verticalHeader().setVisible(False)
        self.cart_table.horizontalHeader().setStretchLastSection(False)
        self.cart_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.cart_table.setAlternatingRowColors(True)
        self.cart_table.setShowGrid(False)
        left_layout.addWidget(self.cart_table, 1)

        totals_container = QFrame()
        totals_container.setObjectName("totalsContainer")
        totals_layout = QVBoxLayout(totals_container)
        totals_layout.setSpacing(4)

        row1 = QHBoxLayout()
        row1.addWidget(QLabel("Subtotal:"))
        row1.addStretch()
        self.subtotal_label = QLabel("")
        self.subtotal_label.setObjectName("totalValue")
        row1.addWidget(self.subtotal_label)
        totals_layout.addLayout(row1)

        tax_row = QHBoxLayout()
        tax_row.addWidget(QLabel("Tax %:"))
        self.tax_input = QDoubleSpinBox()
        self.tax_input.setObjectName("taxInput")
        self.tax_input.setRange(0, 100)
        self.tax_input.setSuffix("%")
        self.tax_input.setDecimals(2)
        self.tax_input.setValue(0)
        self.tax_input.setSpecialValueText(" ")
        self.tax_input.setFixedWidth(90)
        self.tax_input.valueChanged.connect(self.calculate_totals)
        tax_row.addWidget(self.tax_input)
        tax_row.addStretch()
        self.tax_amount_label = QLabel("")
        self.tax_amount_label.setObjectName("totalValue")
        tax_row.addWidget(self.tax_amount_label)
        totals_layout.addLayout(tax_row)

        disc_row = QHBoxLayout()
        disc_row.addWidget(QLabel("Discount:"))
        self.discount_type = QComboBox()
        self.discount_type.setObjectName("posCombo")
        self.discount_type.addItems(["Rs.", "%"])
        self.discount_type.setFixedHeight(32)
        self.discount_type.setFixedWidth(52)
        self.discount_type.currentIndexChanged.connect(self._on_discount_type_changed)
        disc_row.addWidget(self.discount_type)
        self.discount_input = QDoubleSpinBox()
        self.discount_input.setObjectName("discountInput")
        self.discount_input.setRange(0, 999999 if len(self.discount_type.currentText()) == 3 else 99.99)
        self.discount_input.setPrefix("Rs. ")
        self.discount_input.setSuffix("")
        self.discount_input.setDecimals(2)
        self.discount_input.setValue(0)
        self.discount_input.setSpecialValueText(" ")
        self.discount_input.setFixedWidth(110)
        self.discount_input.valueChanged.connect(self.calculate_totals)
        disc_row.addWidget(self.discount_input)
        disc_row.addStretch()
        self.discount_value_label = QLabel("")
        self.discount_value_label.setObjectName("totalValue")
        disc_row.addWidget(self.discount_value_label)
        totals_layout.addLayout(disc_row)

        sep = QFrame()
        sep.setFixedHeight(2)
        sep.setObjectName("totalSep")
        totals_layout.addWidget(sep)

        grand_row = QHBoxLayout()
        gl = QLabel("Grand Total:")
        gl.setObjectName("grandTotalLabel")
        gf = QFont()
        gf.setPointSize(15)
        gf.setBold(True)
        gl.setFont(gf)
        grand_row.addWidget(gl)
        grand_row.addStretch()
        self.grand_total_label = QLabel("")
        self.grand_total_label.setObjectName("grandTotalValue")
        self.grand_total_label.setFont(gf)
        grand_row.addWidget(self.grand_total_label)
        totals_layout.addLayout(grand_row)

        left_layout.addWidget(totals_container)

        payment_container = QFrame()
        payment_container.setObjectName("paymentContainer")
        payment_layout = QHBoxLayout(payment_container)
        payment_layout.setSpacing(8)

        pm_label = QLabel("Payment:")
        pm_label.setObjectName("posLabel")
        payment_layout.addWidget(pm_label)

        self.payment_method = QComboBox()
        self.payment_method.setObjectName("posCombo")
        self.payment_method.addItems(["Cash", "Card", "Bank Transfer", "Mobile Wallet"])
        self.payment_method.setFixedHeight(32)
        payment_layout.addWidget(self.payment_method)

        amt_label = QLabel("Paid:")
        payment_layout.addWidget(amt_label)

        self.amount_paid = QDoubleSpinBox()
        self.amount_paid.setObjectName("amountPaid")
        self.amount_paid.setRange(0, 9999999)
        self.amount_paid.setPrefix("Rs. ")
        self.amount_paid.setDecimals(2)
        self.amount_paid.setValue(0)
        self.amount_paid.setSpecialValueText(" ")
        self.amount_paid.setFixedWidth(110)
        self.amount_paid.setFixedHeight(32)
        self.amount_paid.valueChanged.connect(self.calculate_totals)
        payment_layout.addWidget(self.amount_paid)

        self.change_label = QLabel("Change: Rs. 0.00")
        self.change_label.setObjectName("changeLabel")
        payment_layout.addWidget(self.change_label)

        left_layout.addWidget(payment_container)

        action_row = QHBoxLayout()
        self.hold_btn = QPushButton("📌 Hold")
        self.hold_btn.setObjectName("holdBtn")
        self.hold_btn.setFixedHeight(42)
        self.hold_btn.setCursor(Qt.PointingHandCursor)
        self.hold_btn.clicked.connect(self.hold_sale)
        action_row.addWidget(self.hold_btn)

        self.complete_btn = QPushButton("✅ Complete Sale")
        self.complete_btn.setObjectName("completeBtn")
        self.complete_btn.setFixedHeight(42)
        self.complete_btn.setCursor(Qt.PointingHandCursor)
        self.complete_btn.clicked.connect(self.complete_sale)
        action_row.addWidget(self.complete_btn)

        self.clear_btn = QPushButton("🗑️ Clear")
        self.clear_btn.setObjectName("clearBtn")
        self.clear_btn.setFixedHeight(42)
        self.clear_btn.setCursor(Qt.PointingHandCursor)
        self.clear_btn.clicked.connect(self.clear_cart)
        action_row.addWidget(self.clear_btn)

        self.held_btn = QPushButton("🕓 Held Bills")
        self.held_btn.setObjectName("heldBtn")
        self.held_btn.setFixedHeight(42)
        self.held_btn.setCursor(Qt.PointingHandCursor)
        self.held_btn.clicked.connect(self._show_held_bills)
        action_row.addWidget(self.held_btn)

        left_layout.addLayout(action_row)

        right_panel = QFrame()
        right_panel.setObjectName("posRightPanel")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(12, 16, 12, 16)
        right_layout.setSpacing(8)

        search_row = QHBoxLayout()
        self.product_search = QLineEdit()
        self.product_search.setObjectName("posSearch")
        self.product_search.setPlaceholderText("🔍 Scan barcode or search name...")
        self.product_search.setFixedHeight(36)
        self.product_search.returnPressed.connect(self._search_products)
        search_row.addWidget(self.product_search)

        self.category_combo = QComboBox()
        self.category_combo.setObjectName("posCombo")
        self.category_combo.addItem("All Categories")
        self.category_combo.setFixedHeight(36)
        self.category_combo.setMinimumWidth(130)
        self.category_combo.currentTextChanged.connect(self._filter_products)
        search_row.addWidget(self.category_combo)

        right_layout.addLayout(search_row)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        self.products_grid = QWidget()
        self.products_grid.setObjectName("productsGrid")
        self.grid_layout = QGridLayout(self.products_grid)
        self.grid_layout.setSpacing(10)
        self.grid_layout.setContentsMargins(0, 0, 0, 0)

        scroll.setWidget(self.products_grid)
        right_layout.addWidget(scroll, 1)

        orders_frame = QFrame()
        orders_frame.setObjectName("recentOrdersFrame")
        orders_layout = QVBoxLayout(orders_frame)
        orders_layout.setContentsMargins(8, 8, 8, 8)
        orders_layout.setSpacing(4)

        orders_header = QHBoxLayout()
        ol = QLabel("📋 Recent Orders (7 days)")
        ol.setObjectName("sectionTitle")
        of = QFont()
        of.setPointSize(11)
        of.setBold(True)
        ol.setFont(of)
        orders_header.addWidget(ol)
        orders_header.addStretch()

        self.scan_input = QLineEdit()
        self.scan_input.setObjectName("posSearch")
        self.scan_input.setPlaceholderText("Scan invoice barcode...")
        self.scan_input.setFixedHeight(28)
        self.scan_input.setFixedWidth(160)
        self.scan_input.returnPressed.connect(self._lookup_invoice_by_barcode)
        orders_header.addWidget(self.scan_input)

        load_btn = QPushButton("Load")
        load_btn.setObjectName("smallBtn")
        load_btn.setFixedSize(50, 28)
        load_btn.setCursor(Qt.PointingHandCursor)
        load_btn.clicked.connect(self._lookup_invoice_by_barcode)
        orders_header.addWidget(load_btn)

        orders_layout.addLayout(orders_header)

        self.orders_table = QTableWidget()
        self.orders_table.setObjectName("ordersTable")
        self.orders_table.setColumnCount(5)
        self.orders_table.setHorizontalHeaderLabels(["Invoice", "Date", "Customer", "Total", "Status"])
        self.orders_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.orders_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.orders_table.verticalHeader().setVisible(False)
        self.orders_table.horizontalHeader().setStretchLastSection(True)
        self.orders_table.setAlternatingRowColors(True)
        self.orders_table.setShowGrid(False)
        self.orders_table.setMaximumHeight(160)
        self.orders_table.itemDoubleClicked.connect(self._on_order_double_click)
        orders_layout.addWidget(self.orders_table)

        right_layout.addWidget(orders_frame)

        main.addWidget(left_panel, 3)
        main.addWidget(right_panel, 2)

        self.apply_styles()

    def _get_store_info(self):
        if self.settings_controller:
            return self.settings_controller.get_store_info()
        return {}

    def load_invoice_for_edit(self, invoice_number):
        if not self.sale_controller:
            return
        sale = self.sale_controller.get_sale_with_items(invoice_number)
        if not sale:
            MessageDialog("Not Found", f"No order found with invoice: {invoice_number}", "error", self).exec()
            return
        self.clear_cart()
        self.edit_invoice = invoice_number
        for it in sale.get("items", []):
            med = self.medicine_controller.get_medicine(it["medicine_id"]) if self.medicine_controller else None
            if not med:
                continue
            self.cart_items.append({
                "medicine_id": it["medicine_id"],
                "name": it.get("name", med.name),
                "price": it.get("unit_price", med.sale_price or 0),
                "qty": it.get("quantity", 1),
                "total": it.get("total_price", it.get("unit_price", 0) * it.get("quantity", 1)),
                "icon": medicine_icon(med.dosage_form, med.unit_type),
            })
        self._update_cart_table()
        self.tax_input.setValue(sale.get("tax_percentage", 0) or 0)
        self.discount_input.setValue(sale.get("discount_amount", 0) or 0)
        self.amount_paid.setValue(sale.get("amount_paid", 0) or 0)
        cust_id = sale.get("customer_id")
        if cust_id:
            ci = self.customer_combo.findData(cust_id)
            if ci >= 0:
                self.customer_combo.setCurrentIndex(ci)
        pm = sale.get("payment_method")
        if pm:
            pmi = self.payment_method.findText(pm.title())
            if pmi >= 0:
                self.payment_method.setCurrentIndex(pmi)
        self.complete_btn.setText("💾 Update Sale")
        self._flash_cart_feedback(f"Editing {invoice_number}")
        self.calculate_totals()

    def _open_return_dialog(self):
        dialog = ReturnOrderDialog(self.sale_controller, self)
        if dialog.exec():
            self.load_data()

    def _lookup_invoice_by_barcode(self):
        invoice = self.scan_input.text().strip()
        if not invoice:
            return
        if not self.sale_controller:
            return
        sale = self.sale_controller.get_sale_with_items(invoice)
        if not sale:
            MessageDialog("Not Found", f"No order found with invoice: {invoice}", "error", self).exec()
            return
        dialog = ReturnOrderDialog(self.sale_controller, self, sale)
        if dialog.exec():
            self.load_data()

    def _on_order_double_click(self, item):
        row = item.row()
        inv_item = self.orders_table.item(row, 0)
        if not inv_item:
            return
        invoice = inv_item.text()
        sale = self.sale_controller.get_sale_with_items(invoice) if self.sale_controller else None
        if sale:
            dialog = ReturnOrderDialog(self.sale_controller, self, sale)
            if dialog.exec():
                self.load_data()

    def _load_recent_orders(self):
        if not self.sale_controller:
            return
        sales = self.sale_controller.get_recent_sales(7)
        self.orders_table.setRowCount(0)
        for s in sales:
            row = self.orders_table.rowCount()
            self.orders_table.insertRow(row)
            self.orders_table.setItem(row, 0, QTableWidgetItem(s["invoice_number"]))
            dt = s["sale_date"].strftime("%m/%d %H:%M") if s["sale_date"] else ""
            self.orders_table.setItem(row, 1, QTableWidgetItem(dt))
            self.orders_table.setItem(row, 2, QTableWidgetItem(s["customer_name"]))
            self.orders_table.setItem(row, 3, QTableWidgetItem(f"Rs. {s['total_amount']:.2f}"))
            status_item = QTableWidgetItem(s["status"])
            if s["status"] == "Returned":
                status_item.setForeground(QColor("#EF4444"))
            elif s["status"] == "Completed":
                status_item.setForeground(QColor("#10B981"))
            self.orders_table.setItem(row, 4, status_item)

    def load_data(self):
        self._load_customers()
        self._load_categories()
        self._load_products()
        self._load_recent_orders()

    def _load_customers(self):
        if not self.customer_controller:
            return
        customers = self.customer_controller.get_all_customers()
        self.customer_combo.blockSignals(True)
        current_id = self.customer_combo.currentData()
        self.customer_combo.clear()
        self.customer_combo.addItem("Walk-in Customer", None)
        for c in customers:
            self.customer_combo.addItem(f"{c.name} ({c.phone or 'N/A'})", c.customer_id)
        idx = self.customer_combo.findData(current_id)
        if idx >= 0:
            self.customer_combo.setCurrentIndex(idx)
        self.customer_combo.blockSignals(False)

    def _load_categories(self):
        if not self.medicine_controller:
            return
        cats = self.medicine_controller.get_categories()
        self.category_combo.blockSignals(True)
        current = self.category_combo.currentText()
        self.category_combo.clear()
        self.category_combo.addItem("All Categories")
        for c in cats:
            self.category_combo.addItem(c)
        idx = self.category_combo.findText(current)
        if idx >= 0:
            self.category_combo.setCurrentIndex(idx)
        self.category_combo.blockSignals(False)

    def _load_products(self, medicines=None):
        if medicines is None:
            if not self.medicine_controller:
                return
            medicines = self.medicine_controller.get_all_medicines()
        self._populate_products(medicines)

    def _populate_products(self, medicines):
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            if item and item.widget():
                item.widget().deleteLater()

        row = 0
        col = 0
        for med in medicines:
            if not getattr(med, "is_active", True):
                continue
            card = ProductCard(med)
            card.clicked.connect(self.add_to_cart)
            self.grid_layout.addWidget(card, row, col)
            col += 1
            if col >= 3:
                col = 0
                row += 1

    def search_products(self, text):
        if not self.medicine_controller or not text.strip():
            self._load_products()
            return
        results = self.medicine_controller.search_medicines(text)
        self._populate_products(results)

    def _search_products(self):
        text = self.product_search.text().strip()
        if not text:
            return
        med = None
        results = self.medicine_controller.search_medicines(text)
        if len(results) == 1:
            med = results[0]
        elif results:
            for m in results:
                if m.barcode and m.barcode == text:
                    med = m
                    break
        if med:
            self.add_to_cart(med)
            self.product_search.clear()
            self._flash_cart_feedback(med.name)
        else:
            self.search_products(text)

    def _filter_products(self, category):
        if category == "All Categories":
            self._load_products()
            return
        if self.medicine_controller:
            results = self.medicine_controller.filter_by_category(category)
            self._populate_products(results)

    def _search_customer(self, text):
        if not self.customer_controller or not text.strip():
            return
        results = self.customer_controller.search_customers(text)
        self.customer_combo.blockSignals(True)
        current_id = self.customer_combo.currentData()
        self.customer_combo.clear()
        self.customer_combo.addItem("Walk-in Customer", None)
        for c in results:
            self.customer_combo.addItem(f"{c.name} ({c.phone or 'N/A'})", c.customer_id)
        idx = self.customer_combo.findData(current_id)
        if idx >= 0:
            self.customer_combo.setCurrentIndex(idx)
        self.customer_combo.blockSignals(False)

    def _add_new_customer(self):
        dialog = CustomerFormDialog(parent=self)
        if dialog.exec():
            data = dialog.get_data()
            if self.customer_controller:
                mapped = {
                    "name": data.get("full_name"),
                    "phone": data.get("phone"),
                    "email": data.get("email"),
                    "address": data.get("address"),
                    "city": data.get("city"),
                }
                success, msg, customer = self.customer_controller.add_customer(mapped)
                if success and customer:
                    self._load_customers()
                    idx = self.customer_combo.findData(customer.customer_id)
                    if idx >= 0:
                        self.customer_combo.setCurrentIndex(idx)

    def _flash_cart_feedback(self, name):
        try:
            self.status_flash.setText(f"✅ Added: {name}")
            self.status_flash.show()
            from PySide6.QtCore import QTimer
            QTimer.singleShot(2000, self.status_flash.hide)
        except Exception:
            pass

    def add_to_cart(self, medicine):
        mid = medicine.medicine_id
        for item in self.cart_items:
            if item["medicine_id"] == mid:
                item["qty"] += 1
                item["total"] = item["qty"] * item["price"]
                self._update_cart_table()
                self.calculate_totals()
                return
        self.cart_items.append({
            "medicine_id": mid,
            "name": medicine.name,
            "price": medicine.sale_price or 0,
            "qty": 1,
            "total": medicine.sale_price or 0,
            "icon": medicine_icon(medicine.dosage_form, medicine.unit_type),
        })
        self._update_cart_table()
        self.calculate_totals()

    def remove_from_cart(self, row):
        if 0 <= row < len(self.cart_items):
            self.cart_items.pop(row)
            self._update_cart_table()
            self.calculate_totals()

    def _update_cart_table(self):
        self.cart_table.setRowCount(0)
        self.cart_table.setRowCount(len(self.cart_items))
        for i, item in enumerate(self.cart_items):
            self.cart_table.setItem(i, 0, QTableWidgetItem(f"{item.get('icon', '💊')}  {item['name']}"))
            qty_item = QTableWidgetItem(str(item["qty"]))
            qty_item.setTextAlignment(Qt.AlignCenter)
            self.cart_table.setItem(i, 1, qty_item)
            price_item = QTableWidgetItem(f"Rs. {item['price']:.2f}")
            price_item.setTextAlignment(Qt.AlignCenter)
            self.cart_table.setItem(i, 2, price_item)
            total_item = QTableWidgetItem(f"Rs. {item['total']:.2f}")
            total_item.setTextAlignment(Qt.AlignCenter)
            self.cart_table.setItem(i, 3, total_item)

            plus_btn = QPushButton("+")
            plus_btn.setObjectName("qtyBtn")
            plus_btn.setFixedSize(26, 26)
            plus_btn.clicked.connect(lambda checked, r=i: self._increment_qty(r))
            self.cart_table.setCellWidget(i, 4, plus_btn)

            minus_btn = QPushButton("−")
            minus_btn.setObjectName("qtyBtn")
            minus_btn.setFixedSize(26, 26)
            minus_btn.clicked.connect(lambda checked, r=i: self._decrement_qty(r))
            self.cart_table.setCellWidget(i, 5, minus_btn)

        self.cart_table.setColumnWidth(0, 160)
        self.cart_table.setColumnWidth(1, 45)
        self.cart_table.setColumnWidth(2, 85)
        self.cart_table.setColumnWidth(3, 95)
        self.cart_table.setColumnWidth(4, 32)
        self.cart_table.setColumnWidth(5, 32)

    def _increment_qty(self, row):
        if 0 <= row < len(self.cart_items):
            self.cart_items[row]["qty"] += 1
            self.cart_items[row]["total"] = self.cart_items[row]["qty"] * self.cart_items[row]["price"]
            self._update_cart_table()
            self.calculate_totals()

    def _decrement_qty(self, row):
        if 0 <= row < len(self.cart_items):
            if self.cart_items[row]["qty"] <= 1:
                self.remove_from_cart(row)
                return
            self.cart_items[row]["qty"] -= 1
            self.cart_items[row]["total"] = self.cart_items[row]["qty"] * self.cart_items[row]["price"]
            self._update_cart_table()
            self.calculate_totals()

    def calculate_totals(self):
        subtotal = sum(item["total"] for item in self.cart_items)
        tax_pct = self.tax_input.value()
        discount, discount_value = self._discount_value()
        tax_amount = subtotal * (tax_pct / 100)
        grand_total = subtotal + tax_amount - discount

        self.subtotal_label.setText(f"Rs. {subtotal:.2f}" if subtotal > 0 else "")
        self.tax_amount_label.setText(f"Rs. {tax_amount:.2f}" if subtotal > 0 else "")
        self.discount_value_label.setText(f"Rs. {discount:.2f}" if discount > 0 else "")
        self.grand_total_label.setText(f"Rs. {grand_total:.2f}" if subtotal > 0 else "")

        paid = self.amount_paid.value()
        change = paid - grand_total
        if change < 0:
            self.amount_paid.setStyleSheet("background-color: #FEE2E2;")
        else:
            self.amount_paid.setStyleSheet("")
        self.change_label.setText(f"Change: Rs. {max(0, change):.2f}" if paid > 0 else "Change: Rs. 0.00")

    def _discount_value(self):
        subtotal = sum(item["total"] for item in self.cart_items) if self.cart_items else 0
        entered = self.discount_input.value()
        if self.discount_type.currentText() == "%":
            return min(entered / 100.0 * subtotal, subtotal), entered
        return entered, entered

    def _on_discount_type_changed(self):
        if self.discount_type.currentText() == "%":
            self.discount_input.setRange(0, 99.99)
            self.discount_input.setPrefix("")
            self.discount_input.setSuffix("%")
        else:
            self.discount_input.setRange(0, 999999)
            self.discount_input.setPrefix("Rs. ")
            self.discount_input.setSuffix("")
        self.calculate_totals()

    def complete_sale(self):
        if not self.cart_items:
            MessageDialog("Empty Cart", "Add items to cart before completing sale.", "warning", self).exec()
            return

        grand_total = sum(item["total"] for item in self.cart_items)
        tax_pct = self.tax_input.value()
        discount, _ = self._discount_value()
        tax_amount = grand_total * (tax_pct / 100)
        total = grand_total + tax_amount - discount
        paid = self.amount_paid.value()
        change = paid - total

        if paid < total:
            MessageDialog("Insufficient Payment", f"Total is Rs. {total:.2f}. Please enter full payment.", "error", self).exec()
            return

        customer_id = self.customer_combo.currentData()

        sale_data = {
            "customer_id": customer_id,
            "user_id": self.current_user_id,
            "tax_percentage": tax_pct,
            "discount_amount": discount,
            "amount_paid": paid,
            "payment_method": self.payment_method.currentText().lower(),
        }

        items = []
        for item in self.cart_items:
            items.append({
                "medicine_id": item["medicine_id"],
                "quantity": item["qty"],
                "unit_price": item["price"],
            })

        if self.edit_invoice:
            edited_invoice = self.edit_invoice
            success, msg, sale = self.sale_controller.update_sale(self.edit_invoice, sale_data, items)
            if success:
                self.edit_invoice = None
                self.complete_btn.setText("✅ Complete Sale")
                MessageDialog("Sale Updated", f"Invoice {edited_invoice} updated successfully.", "success", self).exec()
                self.clear_cart()
                self._load_recent_orders()
            else:
                MessageDialog("Update Failed", msg, "error", self).exec()
            return

        success, msg, sale = self.sale_controller.create_sale(sale_data, items)
        if success:
            invoiced_items = [{"name": i["name"], "qty": i["qty"], "price": i["price"], "total": i["total"], "icon": i.get("icon", "💊")} for i in self.cart_items]
            invoice_number = sale.get("invoice_number", "") if isinstance(sale, dict) else (sale.invoice_number if sale else "")
            sale_date_str = ""
            cashier_name = ""
            if isinstance(sale, dict):
                sd = sale.get("sale_date")
                sale_date_str = sd.strftime("%Y-%m-%d %H:%M") if sd else ""
                cashier_name = str(sale.get("cashier_name", "") or sale.get("username", ""))
            elif sale and hasattr(sale, "sale_date"):
                sale_date_str = sale.sale_date.strftime("%Y-%m-%d %H:%M")
                cashier_name = getattr(sale, "cashier_name", "") or ""
            if not cashier_name and self.current_user:
                cashier_name = getattr(self.current_user, "username", "") or ""
            store = self._get_store_info()
            customer_name = self.customer_combo.currentText() if self.customer_combo.currentData() else "Walk-in Customer"
            receipt_data = {
                "invoice": invoice_number,
                "date": sale_date_str,
                "customer": customer_name,
                "cashier": cashier_name,
                "store": store.get("name", ""),
                "subtotal": sum(i["total"] for i in self.cart_items),
                "tax_percentage": tax_pct,
                "tax": tax_amount,
                "discount": discount,
                "total": total,
                "paid": paid,
                "change": max(0, change),
                "payment_method": self.payment_method.currentText(),
                "no_of_items": sum(i["qty"] for i in self.cart_items),
            }
            dialog = ProfessionalReceiptDialog(receipt_data, invoiced_items, store, self)
            dialog.exec()
            self.clear_cart()
            self._load_recent_orders()
        else:
            MessageDialog("Sale Failed", msg, "error", self).exec()

    def clear_cart(self):
        self.cart_items.clear()
        self.cart_table.setRowCount(0)
        self.tax_input.setValue(0)
        self.tax_amount_label.setText("")
        self.discount_input.setValue(0)
        self.discount_value_label.setText("")
        self.amount_paid.setValue(0)
        self.subtotal_label.setText("")
        self.grand_total_label.setText("")
        self.change_label.setText("Change: Rs. 0.00")
        self.edit_invoice = None
        self.complete_btn.setText("✅ Complete Sale")

    def hold_sale(self):
        if not self.cart_items:
            MessageDialog("Hold Sale", "Add items to cart before holding.", "warning", self).exec()
            return
        bill = {
            "id": len(self.held_bills) + 1,
            "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "customer": self.customer_combo.currentText(),
            "items": [dict(i) for i in self.cart_items],
            "tax": self.tax_input.value(),
            "discount_type": self.discount_type.currentText(),
            "discount": self.discount_input.value(),
            "subtotal": sum(i["total"] for i in self.cart_items),
        }
        self.held_bills.append(bill)
        self.clear_cart()
        self.held_btn.setText(f"🕓 Held Bills ({len(self.held_bills)})")
        self._flash_cart_feedback(f"Bill #{bill['id']} held")

    def _show_held_bills(self):
        if not self.held_bills:
            MessageDialog("Held Bills", "No held bills. Use Hold to suspend a sale.", "info", self).exec()
            return
        from PySide6.QtWidgets import QDialog, QListWidget, QListWidgetItem
        dialog = QDialog(self)
        dialog.setWindowTitle("Held Bills")
        dialog.setMinimumSize(520, 400)
        layout = QVBoxLayout(dialog)
        layout.setSpacing(10)
        lst = QListWidget()
        for b in reversed(self.held_bills):
            text = f"Bill #{b['id']}  •  {b['time']}  •  {b['customer']}  •  Rs. {b['subtotal']:.2f}  ({len(b['items'])} item)"
            lst.addItem(QListWidgetItem(text))
        layout.addWidget(lst)
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        resume_btn = QPushButton("Resume")
        resume_btn.setObjectName("primaryBtn")
        delete_btn = QPushButton("Delete")
        delete_btn.setObjectName("dialogCancelBtn")
        close_btn = QPushButton("Close")
        close_btn.setObjectName("dialogCancelBtn")
        btn_row.addWidget(resume_btn)
        btn_row.addWidget(delete_btn)
        btn_row.addWidget(close_btn)
        layout.addLayout(btn_row)

        def resume():
            row = lst.currentRow()
            if row < 0:
                return
            idx = len(self.held_bills) - 1 - row
            bill = self.held_bills[idx]
            self._restore_held_bill(bill)
            dialog.accept()

        def delete():
            row = lst.currentRow()
            if row < 0:
                return
            idx = len(self.held_bills) - 1 - row
            self.held_bills.pop(idx)
            self.held_btn.setText(f"🕓 Held Bills ({len(self.held_bills)})")
            item = lst.takeItem(row)
            if not self.held_bills:
                dialog.accept()

        resume_btn.clicked.connect(resume)
        delete_btn.clicked.connect(delete)
        close_btn.clicked.connect(dialog.reject)
        dialog.exec()

    def _restore_held_bill(self, bill):
        self.clear_cart()
        self.cart_items = [dict(i) for i in bill["items"]]
        self._update_cart_table()
        tax_val = bill.get("tax", 0)
        self.tax_input.setValue(tax_val)
        disc_type = bill.get("discount_type", "Rs.")
        idx = self.discount_type.findText(disc_type)
        if idx >= 0:
            self.discount_type.setCurrentIndex(idx)
        self.discount_input.setValue(bill.get("discount", 0))
        cust = bill.get("customer", "Walk-in Customer")
        ci = self.customer_combo.findText(cust)
        if ci >= 0:
            self.customer_combo.setCurrentIndex(ci)
        self.calculate_totals()
        self._flash_cart_feedback(f"Bill #{bill['id']} restored")

    def refresh(self):
        self.load_data()

    def apply_styles(self):
        from app.config import ThemeManager
        t = ThemeManager.current_theme()
        p = t["PRIMARY"]
        r, g, b = int(p[1:3], 16), int(p[3:5], 16), int(p[5:7], 16)
        p_light = f"#{min(255, r + 40):02X}{min(255, g + 40):02X}{min(255, b + 40):02X}"
        p_dark = f"#{max(0, r - 30):02X}{max(0, g - 30):02X}{max(0, b - 30):02X}"
        if self.is_dark:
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
            QFrame#posView {{ background-color: {bg}; }}
            QFrame#posLeftPanel {{
                background-color: {surface}; border-right: 1px solid {border};
            }}
            QFrame#posRightPanel {{ background-color: {bg}; }}
            QLabel#pageTitle {{ color: {text}; font-size: 18px; font-weight: bold; background: transparent; }}
            QLabel#sectionTitle {{
                color: {text}; font-size: 11px; font-weight: bold; background: transparent;
            }}
            QLabel#posLabel {{
                color: {text_muted}; font-size: 11px; font-weight: bold; background: transparent;
            }}
            QLineEdit#posSearch {{
                background-color: {hover}; color: {text}; border: 1px solid {border};
                border-radius: 8px; padding: 6px 12px; font-size: 12px;
            }}
            QLineEdit#posSearch:focus {{ border: 2px solid {p}; background-color: {surface}; }}
            QComboBox#posCombo {{
                background-color: {hover}; color: {text}; border: 1px solid {border};
                border-radius: 8px; padding: 4px 10px; font-size: 11px;
            }}
            QComboBox#posCombo:focus {{ border: 2px solid {p}; }}
            QPushButton#smallBtn {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_light}, stop:0.3 {p}, stop:1 {p_dark});
                color: #FFFFFF; border: none;
                border-top: 1px solid {p_light};
                border-radius: 8px; font-size: 14px;
            }}
            QPushButton#smallBtn:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_light}, stop:0.3 {p_light}, stop:1 {p});
            }}
            QPushButton#smallBtn:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_dark}, stop:1 {p_dark});
                padding-top: 1px;
            }}
            QPushButton#returnBtn {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #FBBF24, stop:0.3 #F59E0B, stop:1 #D97706);
                color: #FFFFFF; border: none;
                border-top: 1px solid #FCD34D;
                border-radius: 8px; padding: 6px 14px; font-size: 11px; font-weight: bold;
            }}
            QPushButton#returnBtn:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #FCD34D, stop:0.3 #FBBF24, stop:1 #F59E0B);
            }}
            QPushButton#returnBtn:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #D97706, stop:1 #B45309);
                padding-top: 1px;
            }}
            QTableWidget#cartTable {{
                background-color: {surface}; alternate-background-color: {bg};
                color: {text}; border: 1px solid {border}; border-radius: 10px; font-size: 12px;
            }}
            QTableWidget#cartTable::item {{ color: {text}; padding: 4px; }}
            QHeaderView::section {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_light}, stop:0.3 {p}, stop:1 {p_dark});
                color: #FFFFFF; padding: 6px;
                border: none; font-size: 11px; font-weight: bold;
            }}
            QPushButton#qtyBtn {{
                background-color: {hover}; color: {text_muted}; border: 1px solid {border};
                border-radius: 4px; font-size: 13px; font-weight: bold;
            }}
            QPushButton#qtyBtn:hover {{ background-color: {border}; }}
            QFrame#totalsContainer {{
                background-color: {bg}; border: 1px solid {border};
                border-radius: 10px; padding: 10px;
            }}
            QFrame#totalsContainer QLabel {{
                color: {text}; background: transparent; font-size: 12px;
            }}
            QFrame#paymentContainer QLabel {{
                color: {text}; background: transparent; font-size: 12px;
            }}
            QFrame#totalSep {{ background-color: {p}; border: none; border-radius: 1px; }}
            QLabel#totalValue {{
                color: {text}; font-size: 12px; font-weight: bold; background: transparent;
            }}
            QLabel#grandTotalLabel {{ color: {text}; background: transparent; }}
            QLabel#grandTotalValue {{ color: {p}; background: transparent; }}
            QDoubleSpinBox#taxInput, QDoubleSpinBox#discountInput, QDoubleSpinBox#amountPaid {{
                background-color: {surface}; color: {text}; border: 1px solid {border};
                border-radius: 6px; padding: 4px 8px; font-size: 12px;
            }}
            QDoubleSpinBox#taxInput:focus, QDoubleSpinBox#discountInput:focus, QDoubleSpinBox#amountPaid:focus {{
                border: 2px solid {p};
            }}
            QLabel#changeLabel {{
                color: #10B981; font-size: 12px; font-weight: bold; background: transparent;
            }}
            QPushButton#completeBtn {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #34D399, stop:0.3 #10B981, stop:1 #059669);
                color: #FFFFFF; border: none;
                border-top: 1px solid #6EE7B7;
                border-radius: 10px; font-size: 14px; font-weight: bold;
            }}
            QPushButton#completeBtn:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #6EE7B7, stop:0.3 #34D399, stop:1 #10B981);
            }}
            QPushButton#completeBtn:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #059669, stop:1 #047857);
                padding-top: 2px;
            }}
            QPushButton#clearBtn {{
                background-color: {surface}; color: #EF4444; border: 1px solid #EF4444;
                border-radius: 10px; font-size: 12px; font-weight: bold;
            }}
            QPushButton#clearBtn:hover {{ background-color: #FEE2E2; }}
            QPushButton#clearBtn:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #FCA5A5, stop:1 #F87171);
                padding-top: 2px;
            }}
            QPushButton#holdBtn {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #FBBF24, stop:0.3 #F59E0B, stop:1 #D97706);
                color: #FFFFFF; border: none;
                border-top: 1px solid #FCD34D;
                border-radius: 10px; font-size: 11px; font-weight: bold;
            }}
            QPushButton#holdBtn:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #FCD34D, stop:0.3 #FBBF24, stop:1 #F59E0B);
            }}
            QPushButton#holdBtn:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #D97706, stop:1 #B45309);
                padding-top: 2px;
            }}
            QPushButton#heldBtn {{
                background-color: {surface}; color: {p}; border: 1px solid {p};
                border-radius: 10px; font-size: 11px; font-weight: bold;
            }}
            QPushButton#heldBtn:hover {{ background-color: {hover}; }}
            QWidget#productsGrid {{ background-color: transparent; }}
            QFrame#recentOrdersFrame {{
                background-color: {surface}; border: 1px solid {border}; border-radius: 10px;
            }}
            QTableWidget#ordersTable {{
                background-color: {surface}; alternate-background-color: {bg};
                color: {text}; border: 1px solid {border}; border-radius: 8px; font-size: 11px;
            }}
            QTableWidget#ordersTable::item {{ color: {text}; padding: 4px; }}
        """)

    def update_theme(self, is_dark):
        self.is_dark = is_dark
        self.apply_styles()
        for card in self.findChildren(ProductCard):
            card.update_theme(is_dark)


class ReturnOrderDialog(QDialog):
    def __init__(self, sale_controller, parent=None, existing_sale=None):
        super().__init__(parent)
        self.sale_controller = sale_controller
        self.existing_sale = existing_sale
        self.setWindowTitle("Return Order" if existing_sale else "Find Order")
        self.setModal(True)
        self.setMinimumSize(550, 500)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        self.build_ui()

    def build_ui(self):
        self.setObjectName("returnDialog")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        self.proceed_btn = QPushButton("✅ Process Return")
        self.proceed_btn.setObjectName("dialogConfirmBtn")
        self.proceed_btn.setFixedSize(140, 36)
        self.proceed_btn.setCursor(Qt.PointingHandCursor)
        self.proceed_btn.clicked.connect(self._process_return)
        self.proceed_btn.setVisible(False)

        if not self.existing_sale:
            search_layout = QHBoxLayout()
            sl = QLabel("Enter Invoice Number:")
            sl.setObjectName("fieldLabel")
            search_layout.addWidget(sl)
            self.invoice_input = QLineEdit()
            self.invoice_input.setObjectName("fieldInput")
            self.invoice_input.setPlaceholderText("e.g. INV-20260724-1234")
            self.invoice_input.returnPressed.connect(self._search_invoice)
            search_layout.addWidget(self.invoice_input)
            find_btn = QPushButton("🔍 Find Order")
            find_btn.setObjectName("primaryBtn")
            find_btn.setFixedHeight(36)
            find_btn.setCursor(Qt.PointingHandCursor)
            find_btn.clicked.connect(self._search_invoice)
            search_layout.addWidget(find_btn)
            layout.addLayout(search_layout)
            self.result_area = QFrame()
            self.result_area.setObjectName("returnResultArea")
            self.result_area.hide()
            layout.addWidget(self.result_area, 1)
        else:
            self.proceed_btn.setVisible(True)
            self.result_area = QFrame()
            self.result_area.setObjectName("returnResultArea")
            layout.addWidget(self.result_area, 1)
            self._display_sale(self.existing_sale)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        close_btn = QPushButton("Close")
        close_btn.setObjectName("dialogCancelBtn")
        close_btn.setFixedSize(100, 36)
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.clicked.connect(self.reject)
        btn_layout.addWidget(close_btn)
        btn_layout.addWidget(self.proceed_btn)
        layout.addLayout(btn_layout)

    def apply_styles(self):
        from app.config import ThemeManager
        t = ThemeManager.current_theme()
        p = t["PRIMARY"]
        r, g, b = int(p[1:3], 16), int(p[3:5], 16), int(p[5:7], 16)
        p_light = f"#{min(255, r + 40):02X}{min(255, g + 40):02X}{min(255, b + 40):02X}"
        p_dark = f"#{max(0, r - 30):02X}{max(0, g - 30):02X}{max(0, b - 30):02X}"
        self.setStyleSheet(f"""
            QDialog#returnDialog {{ background-color: #FFFFFF; border-radius: 14px; }}
            QLabel#fieldLabel {{ color: #374151; font-size: 11px; font-weight: bold; background: transparent; }}
            QLineEdit#fieldInput {{
                background-color: #F9FAFB; color: #1E293B; border: 1px solid #E2E8F0;
                border-radius: 8px; padding: 8px 12px; font-size: 12px;
            }}
            QLineEdit#fieldInput:focus {{ border: 2px solid {p}; background-color: #FFFFFF; }}
            QPushButton#primaryBtn {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_light}, stop:0.3 {p}, stop:1 {p_dark});
                color: #FFFFFF; border: none;
                border-top: 1px solid {p_light};
                border-radius: 8px; padding: 8px 16px; font-size: 12px; font-weight: bold;
            }}
            QPushButton#primaryBtn:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_light}, stop:0.3 {p_light}, stop:1 {p});
            }}
            QPushButton#primaryBtn:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_dark}, stop:1 {p_dark});
                padding-top: 1px;
            }}
            QPushButton#dialogCancelBtn {{
                background-color: #F1F5F9; color: #475569; border: 1px solid #E2E8F0;
                border-radius: 8px; font-size: 12px; font-weight: bold;
            }}
            QPushButton#dialogCancelBtn:hover {{ background-color: #E2E8F0; }}
            QPushButton#dialogConfirmBtn {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #F87171, stop:0.3 #EF4444, stop:1 #DC2626);
                color: white; border: none;
                border-top: 1px solid #FCA5A5;
                border-radius: 8px; font-size: 12px; font-weight: bold;
            }}
            QPushButton#dialogConfirmBtn:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #FCA5A5, stop:0.3 #F87171, stop:1 #EF4444);
            }}
            QPushButton#dialogConfirmBtn:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #DC2626, stop:1 #B91C1C);
                padding-top: 1px;
            }}
            QFrame#returnResultArea {{ background-color: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 10px; padding: 12px; }}
        """)

    def _search_invoice(self):
        invoice = self.invoice_input.text().strip()
        if not invoice or not self.sale_controller:
            return
        sale = self.sale_controller.get_sale_with_items(invoice)
        if not sale:
            MessageDialog("Not Found", f"No order found with invoice: {invoice}", "error", self).exec()
            return
        self.existing_sale = sale
        self.proceed_btn.setVisible(True)
        self._display_sale(sale)

    def _display_sale(self, sale):
        area = self.result_area
        area.show()
        layout = area.layout()
        while layout and layout.count():
            item = layout.takeAt(0)
            if item and item.widget():
                item.widget().deleteLater()
        if layout:
            area.setLayout(None)

        vl = QVBoxLayout(area)
        vl.setSpacing(6)

        hl = QHBoxLayout()
        info = QLabel(f"Invoice: {sale['invoice_number']}  |  {sale['sale_date'].strftime('%Y-%m-%d %H:%M') if sale['sale_date'] else ''}  |  Customer: {sale['customer_name']}")
        info.setObjectName("fieldLabel")
        hl.addWidget(info)
        hl.addStretch()
        status_lbl = QLabel(sale["status"])
        status_lbl.setStyleSheet(f"color: {'#EF4444' if sale['status'] == 'Returned' else '#10B981'}; font-weight: bold; font-size: 11px; background: transparent;")
        hl.addWidget(status_lbl)
        vl.addLayout(hl)

        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet("background-color: #E2E8F0; border: none;")
        vl.addWidget(sep)

        header = QHBoxLayout()
        for h, w in [("Item", 180), ("Qty", 50), ("Price", 80), ("Return", 60)]:
            hlbl = QLabel(h)
            hlbl.setStyleSheet("font-weight: bold; font-size: 10px; color: #64748B; background: transparent;")
            hlbl.setFixedWidth(w)
            header.addWidget(hlbl)
        vl.addLayout(header)

        self.return_spinboxes = {}
        for item in sale["items"]:
            row = QHBoxLayout()
            n = QLabel(item["name"])
            n.setFixedWidth(180)
            n.setStyleSheet("font-size: 11px; color: #1E293B; background: transparent;")
            row.addWidget(n)
            q = QLabel(str(item["quantity"]))
            q.setFixedWidth(50)
            q.setAlignment(Qt.AlignCenter)
            q.setStyleSheet("font-size: 11px; background: transparent;")
            row.addWidget(q)
            p = QLabel(f"Rs. {item['unit_price']:.2f}")
            p.setFixedWidth(80)
            p.setAlignment(Qt.AlignRight)
            p.setStyleSheet("font-size: 11px; background: transparent;")
            row.addWidget(p)
            sb = QSpinBox()
            sb.setRange(0, item["quantity"])
            sb.setValue(0)
            sb.setFixedWidth(60)
            sb.setStyleSheet("font-size: 11px; padding: 2px;")
            row.addWidget(sb)
            self.return_spinboxes[item["medicine_id"]] = sb
            vl.addLayout(row)

        reason_row = QHBoxLayout()
        reason_row.addWidget(QLabel("Reason:"))
        self.reason_input = QLineEdit()
        self.reason_input.setPlaceholderText("Optional return reason")
        self.reason_input.setStyleSheet("font-size: 11px; padding: 4px 8px; border: 1px solid #E2E8F0; border-radius: 6px;")
        reason_row.addWidget(self.reason_input)
        vl.addLayout(reason_row)

        if sale["status"] == "Returned":
            already = QLabel("⚠️ This order has already been returned.")
            already.setStyleSheet("color: #EF4444; font-weight: bold; font-size: 11px; background: transparent;")
            vl.addWidget(already)
            self.proceed_btn.setEnabled(False)
        else:
            self.proceed_btn.setEnabled(True)

        vl.addStretch()

    def _process_return(self):
        if not self.existing_sale or not self.sale_controller:
            return
        invoice = self.existing_sale["invoice_number"]
        return_items = []
        for mid, sb in self.return_spinboxes.items():
            qty = sb.value()
            if qty > 0:
                for item in self.existing_sale["items"]:
                    if item["medicine_id"] == mid:
                        return_items.append({
                            "medicine_id": mid,
                            "quantity": qty,
                            "unit_price": item["unit_price"],
                        })
                        break

        if not return_items:
            MessageDialog("No Items", "Please select at least one item to return.", "warning", self).exec()
            return

        confirmed = ConfirmDialog.show_confirm(
            "Confirm Return",
            f"Return {sum(r['quantity'] for r in return_items)} item(s) from invoice {invoice}?",
            "question", self
        )
        if not confirmed:
            return

        reason = self.reason_input.text().strip()
        success, msg, ret_obj = self.sale_controller.process_return(invoice, return_items, reason)
        if success:
            msg_dlg = MessageDialog("Return Processed", msg, "success", self)
            msg_dlg.exec()
            self.accept()
        else:
            MessageDialog("Return Failed", msg, "error", self).exec()