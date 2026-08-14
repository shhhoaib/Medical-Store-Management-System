from PySide6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView, QPushButton, QLabel, QLineEdit, QAbstractItemView, QComboBox, QWidget, QSizePolicy, QFileDialog
from PySide6.QtCore import Qt, Signal, QSortFilterProxyModel, QRegularExpression
from PySide6.QtGui import QFont, QColor, QBrush, QPalette, QRegularExpressionValidator, QIcon
import csv


class DataTable(QFrame):
    selected_row_changed = Signal(dict)

    def __init__(self, headers, data=None, parent=None):
        super().__init__(parent)
        self.headers = headers
        self.table_data = data if data else []
        self.is_dark = False
        self.setup_ui()

    def setup_ui(self):
        self.setObjectName("dataTable")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)

        self.filter_input = QLineEdit()
        self.filter_input.setObjectName("filterInput")
        self.filter_input.setPlaceholderText("🔍 Filter...")
        self.filter_input.setFixedWidth(250)
        self.filter_input.setFixedHeight(34)
        self.filter_input.textChanged.connect(self.filter_rows)
        header_layout.addWidget(self.filter_input)

        header_layout.addStretch()

        self.export_btn = QPushButton("📥 Export CSV")
        self.export_btn.setObjectName("exportButton")
        self.export_btn.setFixedHeight(34)
        self.export_btn.setCursor(Qt.PointingHandCursor)
        self.export_btn.clicked.connect(self._export_csv)
        header_layout.addWidget(self.export_btn)

        layout.addLayout(header_layout)

        self.table = QTableWidget()
        self.table.setObjectName("tableView")
        self.table.setColumnCount(len(self.headers))
        self.table.setHorizontalHeaderLabels(self.headers)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setSortingEnabled(True)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        self.table.setShowGrid(False)

        self.table.itemSelectionChanged.connect(self._on_selection_changed)

        layout.addWidget(self.table, 1)

        footer = QHBoxLayout()
        self.row_count_label = QLabel("0 rows")
        self.row_count_label.setObjectName("rowCountLabel")
        footer.addWidget(self.row_count_label)
        footer.addStretch()
        layout.addLayout(footer)

        if self.table_data:
            self.set_data(self.table_data)

        self.apply_styles()

    def apply_styles(self):
        from app.config import ThemeManager
        t = ThemeManager.current_theme()
        p = t["PRIMARY"]
        if self.is_dark:
            bg = t["SURFACE_DARK"]
            alt_bg = t["SURFACE_DARK"]
            header_bg = p
            header_text = "#FFFFFF"
            text = t["TEXT_DARK"]
            border = t["BORDER_DARK"]
            hover_bg = t["HOVER_DARK"]
            selected_bg = p
            selected_text = "#FFFFFF"
            filter_bg = t["BORDER_DARK"]
            filter_text = t["TEXT_DARK"]
            filter_ph = t["TEXT_MUTED_DARK"]
        else:
            bg = t["SURFACE_LIGHT"]
            alt_bg = t["BG_LIGHT"]
            header_bg = p
            header_text = "#FFFFFF"
            text = t["TEXT_LIGHT"]
            border = t["BORDER_LIGHT"]
            hover_bg = "#EFF6FF"
            selected_bg = "#DBEAFE"
            selected_text = "#1E40AF"
            filter_bg = t["BG_LIGHT"]
            filter_text = t["TEXT_LIGHT"]
            filter_ph = "#94A3B8"

        p_hover = f"#{max(0, int(p[1:3], 16) - 20):02X}{max(0, int(p[3:5], 16) - 20):02X}{max(0, int(p[5:7], 16) - 20):02X}" if len(p) == 7 else "#1D4ED8"

        try:
            r, g, b = int(p[1:3], 16), int(p[3:5], 16), int(p[5:7], 16)
            p_light = f"#{min(255,r+50):02X}{min(255,g+50):02X}{min(255,b+50):02X}"
            p_dark = f"#{max(0,r-30):02X}{max(0,g-30):02X}{max(0,b-30):02X}"
        except Exception:
            p_light = p
            p_dark = p_hover

        self.setStyleSheet(f"""
            QFrame#dataTable {{
                background-color: transparent;
                border: none;
            }}
            QLineEdit#filterInput {{
                background-color: {filter_bg};
                color: {filter_text};
                border: 1px solid {border};
                border-radius: 8px;
                padding: 6px 12px;
                font-size: 12px;
            }}
            QLineEdit#filterInput:focus {{
                border: 2px solid {p};
            }}
            QLineEdit#filterInput::placeholder {{
                color: {filter_ph};
            }}
            QPushButton#exportButton {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_light}, stop:0.3 {p}, stop:1 {p_dark});
                color: white;
                border: none;
                border-top: 1px solid {p_light};
                border-radius: 8px;
                padding: 6px 16px;
                font-size: 12px;
                font-weight: bold;
            }}
            QPushButton#exportButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_light}, stop:0.3 {p_light}, stop:1 {p});
            }}
            QPushButton#exportButton:pressed {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_dark}, stop:1 {p_hover});
                padding-top: 1px;
            }}
            QTableWidget#tableView {{
                background-color: {bg};
                alternate-background-color: {alt_bg};
                color: {text};
                border: 1px solid {border};
                border-radius: 12px;
                gridline-color: transparent;
                font-size: 13px;
                outline: none;
            }}
            QTableWidget#tableView::item {{
                padding: 10px;
                border: none;
            }}
            QTableWidget#tableView::item:hover {{
                background-color: {hover_bg};
            }}
            QTableWidget#tableView::item:selected {{
                background-color: {selected_bg};
                color: {selected_text};
            }}
            QHeaderView::section {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {p_light}, stop:0.3 {p}, stop:1 {p_dark});
                color: {header_text};
                padding: 10px 14px;
                border: none;
                font-size: 13px;
                font-weight: bold;
                height: 44px;
                border-right: 1px solid rgba(255,255,255,0.15);
            }}
            QLabel#rowCountLabel {{
                color: #94A3B8;
                font-size: 11px;
                background: transparent;
            }}
        """)

        self.table.verticalHeader().setDefaultSectionSize(40)

    def set_data(self, data):
        self.table_data = [list(row) if isinstance(row, (list, tuple)) else list(row.values()) for row in data]
        self.table.setRowCount(0)
        self.table.setRowCount(len(self.table_data))
        for row_idx, row in enumerate(self.table_data):
            for col_idx, value in enumerate(row):
                if col_idx < self.table.columnCount():
                    item = QTableWidgetItem(str(value) if value is not None else "")
                    item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
                    self.table.setItem(row_idx, col_idx, item)
        self._update_row_count()

    def set_headers(self, headers):
        self.headers = headers
        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)

    def clear_data(self):
        self.table.setRowCount(0)
        self.table_data = []
        self._update_row_count()

    def get_selected_row(self):
        selected = self.table.selectedItems()
        if not selected:
            return None
        row = selected[0].row()
        row_data = {}
        for col_idx in range(self.table.columnCount()):
            item = self.table.item(row, col_idx)
            if item:
                header = self.headers[col_idx] if col_idx < len(self.headers) else f"col_{col_idx}"
                row_data[header] = item.text()
            else:
                header = self.headers[col_idx] if col_idx < len(self.headers) else f"col_{col_idx}"
                row_data[header] = ""
        return row_data

    def get_selected_rows(self):
        selected_ranges = self.table.selectedRanges()
        if not selected_ranges:
            return []
        rows = set()
        for rng in selected_ranges:
            for row in range(rng.topRow(), rng.bottomRow() + 1):
                rows.add(row)
        result = []
        for row in sorted(rows):
            row_data = {}
            for col_idx in range(self.table.columnCount()):
                item = self.table.item(row, col_idx)
                header = self.headers[col_idx] if col_idx < len(self.headers) else f"col_{col_idx}"
                row_data[header] = item.text() if item else ""
            result.append(row_data)
        return result

    def get_all_data(self):
        result = []
        for row in range(self.table.rowCount()):
            row_data = {}
            for col_idx in range(self.table.columnCount()):
                item = self.table.item(row, col_idx)
                header = self.headers[col_idx] if col_idx < len(self.headers) else f"col_{col_idx}"
                row_data[header] = item.text() if item else ""
            result.append(row_data)
        return result

    def set_column_width(self, col_index, width):
        if 0 <= col_index < self.table.columnCount():
            self.table.setColumnWidth(col_index, width)

    def add_row(self, row_data):
        row_data = list(row_data) if isinstance(row_data, (list, tuple)) else list(row_data.values())
        self.table_data.append(row_data)
        row = self.table.rowCount()
        self.table.insertRow(row)
        for col_idx, value in enumerate(row_data):
            if col_idx < self.table.columnCount():
                item = QTableWidgetItem(str(value) if value is not None else "")
                item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
                self.table.setItem(row, col_idx, item)
        self._update_row_count()

    def remove_selected_row(self):
        selected = self.table.selectedItems()
        if not selected:
            return
        rows = set(item.row() for item in selected)
        for row in sorted(rows, reverse=True):
            self.table.removeRow(row)
            if row < len(self.table_data):
                del self.table_data[row]
        self._update_row_count()

    def filter_rows(self, filter_text):
        for row in range(self.table.rowCount()):
            visible = False
            if not filter_text.strip():
                visible = True
            else:
                for col in range(self.table.columnCount()):
                    item = self.table.item(row, col)
                    if item and filter_text.lower() in item.text().lower():
                        visible = True
                        break
            self.table.setRowHidden(row, not visible)
        self._update_row_count()

    def export_to_csv(self, filename):
        data = self.get_all_data()
        if not data:
            return
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=self.headers)
            writer.writeheader()
            writer.writerows(data)

    def _export_csv(self):
        filename, _ = QFileDialog.getSaveFileName(self, "Export to CSV", "", "CSV Files (*.csv)")
        if filename:
            self.export_to_csv(filename)

    def _on_selection_changed(self):
        row = self.get_selected_row()
        if row:
            self.selected_row_changed.emit(row)

    def _update_row_count(self):
        visible = 0
        for row in range(self.table.rowCount()):
            if not self.table.isRowHidden(row):
                visible += 1
        total = self.table.rowCount()
        self.row_count_label.setText(f"{visible} of {total} rows")

    def update_theme(self, is_dark):
        self.is_dark = is_dark
        self.apply_styles()
