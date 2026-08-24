from PySide6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea,
    QWidget, QGridLayout, QSizePolicy
)
from PySide6.QtCore import Qt, QSize, Signal, QTimer
from PySide6.QtGui import QFont, QColor

from app.views.components.cards import StatCard, ActionCard, AlertCard
from app.views.components.charts import SalesChart, PieChart
from app.views.components.dialogs import ConfirmDialog


class DashboardView(QFrame):
    navigate_requested = Signal(int)

    def __init__(self, report_controller, medicine_controller, sale_controller,
                 supplier_controller, customer_controller, settings_controller=None, parent=None):
        super().__init__(parent)
        self.report_controller = report_controller
        self.medicine_controller = medicine_controller
        self.sale_controller = sale_controller
        self.supplier_controller = supplier_controller
        self.customer_controller = customer_controller
        self.settings_controller = settings_controller
        self.is_dark = False
        self.build_ui()
        self._refresh_timer = QTimer(self)
        self._refresh_timer.setInterval(30000)
        self._refresh_timer.timeout.connect(self.refresh)
        self._refresh_timer.start()

    def build_ui(self):
        self.setObjectName("dashboardView")

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setObjectName("dashScroll")

        container = QWidget()
        container.setObjectName("dashContainer")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        header = QHBoxLayout()
        title = QLabel("Dashboard")
        title.setObjectName("pageTitle")
        tf = QFont()
        tf.setPointSize(22)
        tf.setBold(True)
        title.setFont(tf)
        header.addWidget(title)

        self.live_dot = QLabel("●")
        self.live_dot.setObjectName("liveDot")
        self.live_dot.setToolTip("Live auto-refresh every 30s")
        header.addWidget(self.live_dot)
        self.live_label = QLabel("LIVE")
        self.live_label.setObjectName("liveLabel")
        header.addWidget(self.live_label)

        header.addStretch()

        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.setObjectName("refreshBtn")
        refresh_btn.setCursor(Qt.PointingHandCursor)
        refresh_btn.clicked.connect(self.refresh)
        header.addWidget(refresh_btn)

        reset_btn = QPushButton("🗑 Reset All Data")
        reset_btn.setObjectName("resetDataBtn")
        reset_btn.setCursor(Qt.PointingHandCursor)
        reset_btn.clicked.connect(self._confirm_reset_data)
        header.addWidget(reset_btn)

        layout.addLayout(header)

        from app.config import ThemeManager
        t = ThemeManager.current_theme()
        p = t["PRIMARY"]

        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(16)
        self.today_sales_card = StatCard("Today's Sales", "Rs. 0", "💰", p)
        self.monthly_sales_card = StatCard("Monthly Sales", "Rs. 0", "📈", t["SUCCESS"])
        self.total_medicines_card = StatCard("Total Medicines", "0", "💊", t["SECONDARY"])
        self.low_stock_card = StatCard("Low Stock Items", "0", "⚠️", t["WARNING"])
        for c in [self.today_sales_card, self.monthly_sales_card, self.total_medicines_card, self.low_stock_card]:
            kpi_row.addWidget(c)
        layout.addLayout(kpi_row)

        kpi_row2 = QHBoxLayout()
        kpi_row2.setSpacing(16)
        self.today_profit_card = StatCard("Today's Profit", "Rs. 0", "💵", t["SUCCESS"])
        self.today_transactions_card = StatCard("Today's Bills", "0", "🧾", "#8B5CF6")
        self.out_of_stock_card = StatCard("Out of Stock", "0", "🚫", t["DANGER"] if "DANGER" in t else "#EF4444")
        self.expiring_card = StatCard("Expiring (30d)", "0", "⏳", "#F59E0B")
        for c in [self.today_profit_card, self.today_transactions_card, self.out_of_stock_card, self.expiring_card]:
            kpi_row2.addWidget(c)
        layout.addLayout(kpi_row2)

        kpi_row3 = QHBoxLayout()
        kpi_row3.setSpacing(16)
        self.total_suppliers_card = StatCard("Total Suppliers", "0", "🚚", t["SECONDARY"])
        self.total_customers_card = StatCard("Total Customers", "0", "👥", "#EC4899")
        self.expired_card = StatCard("Expired Items", "0", "❌", "#EF4444")
        kpi_row3.addWidget(self.total_suppliers_card)
        kpi_row3.addWidget(self.total_customers_card)
        kpi_row3.addWidget(self.expired_card)
        kpi_row3.addStretch()
        layout.addLayout(kpi_row3)

        charts_row = QHBoxLayout()
        charts_row.setSpacing(20)

        chart_container = QFrame()
        chart_container.setObjectName("chartContainer")
        chart_layout = QVBoxLayout(chart_container)
        chart_layout.setContentsMargins(16, 16, 16, 16)
        chart_title = QLabel("Sales Trend (Last 7 Days)")
        chart_title.setObjectName("sectionTitle")
        ctf = QFont()
        ctf.setPointSize(14)
        ctf.setBold(True)
        chart_title.setFont(ctf)
        chart_layout.addWidget(chart_title)

        self.sales_chart = SalesChart()
        self.sales_chart.setMinimumHeight(300)
        chart_layout.addWidget(self.sales_chart)
        charts_row.addWidget(chart_container, 3)

        pie_container = QFrame()
        pie_container.setObjectName("chartContainer")
        pie_layout = QVBoxLayout(pie_container)
        pie_layout.setContentsMargins(16, 16, 16, 16)
        pie_title = QLabel("Category Distribution")
        pie_title.setObjectName("sectionTitle")
        pie_title.setFont(ctf)
        pie_layout.addWidget(pie_title)

        self.pie_chart = PieChart()
        self.pie_chart.setMinimumHeight(300)
        pie_layout.addWidget(self.pie_chart)
        charts_row.addWidget(pie_container, 2)

        layout.addLayout(charts_row)

        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(20)

        actions_container = QFrame()
        actions_container.setObjectName("actionsContainer")
        actions_layout = QVBoxLayout(actions_container)
        actions_layout.setContentsMargins(16, 16, 16, 16)
        actions_title = QLabel("Quick Actions")
        actions_title.setObjectName("sectionTitle")
        actions_title.setFont(ctf)
        actions_layout.addWidget(actions_title)

        actions_grid = QGridLayout()
        actions_grid.setSpacing(12)

        self.new_sale_card = ActionCard("New Sale", "🛒", p)
        self.add_medicine_card = ActionCard("Add Medicine", "💊", t["SUCCESS"])
        self.purchase_stock_card = ActionCard("Purchase Stock", "📦", t["WARNING"])
        self.generate_report_card = ActionCard("Generate Report", "📈", t["SECONDARY"])

        self.new_sale_card.clicked.connect(lambda: self.navigate_requested.emit(3))
        self.add_medicine_card.clicked.connect(lambda: self.navigate_requested.emit(1))
        self.purchase_stock_card.clicked.connect(lambda: self.navigate_requested.emit(7))
        self.generate_report_card.clicked.connect(lambda: self.navigate_requested.emit(9))

        actions_grid.addWidget(self.new_sale_card, 0, 0)
        actions_grid.addWidget(self.add_medicine_card, 0, 1)
        actions_grid.addWidget(self.purchase_stock_card, 1, 0)
        actions_grid.addWidget(self.generate_report_card, 1, 1)
        actions_layout.addLayout(actions_grid)
        actions_layout.addStretch()
        bottom_row.addWidget(actions_container, 1)

        alerts_container = QFrame()
        alerts_container.setObjectName("alertsContainer")
        alerts_layout = QVBoxLayout(alerts_container)
        alerts_layout.setContentsMargins(16, 16, 16, 16)
        alerts_title = QLabel("Alerts & Notifications")
        alerts_title.setObjectName("sectionTitle")
        alerts_title.setFont(ctf)
        alerts_layout.addWidget(alerts_title)

        self.alerts_area = QVBoxLayout()
        self.alerts_area.setSpacing(8)
        alerts_layout.addLayout(self.alerts_area)
        alerts_layout.addStretch()
        bottom_row.addWidget(alerts_container, 1)

        layout.addLayout(bottom_row)

        scroll.setWidget(container)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)

        self.apply_styles()

    def load_data(self):
        self.load_dashboard_data()

    def load_dashboard_data(self):
        stats = self.report_controller.get_dashboard_stats() if self.report_controller else {}

        self.today_sales_card.set_value(
            f"Rs. {stats.get('today_sales', 0):,.2f}"
        )
        self.monthly_sales_card.set_value(
            f"Rs. {stats.get('monthly_sales', 0):,.2f}"
        )
        self.total_medicines_card.set_value(str(stats.get("total_medicines", 0)))
        self.low_stock_card.set_value(str(stats.get("low_stock", 0)))

        self.today_profit_card.set_value(f"Rs. {stats.get('today_profit', 0):,.2f}")
        self.today_transactions_card.set_value(str(stats.get("today_transactions", 0)))
        self.out_of_stock_card.set_value(str(stats.get("out_of_stock", 0)))
        self.expiring_card.set_value(str(stats.get("expiring_soon", 0)))
        self.expired_card.set_value(str(stats.get("expired", 0)))

        if self.supplier_controller:
            count = self.supplier_controller.get_supplier_count()
            self.total_suppliers_card.set_value(str(count))
        if self.customer_controller:
            count = self.customer_controller.get_customer_count()
            self.total_customers_card.set_value(str(count))

        sales_data = stats.get("sales_chart_data", {})
        if sales_data:
            chart_items = [
                {"label": d, "value": a}
                for d, a in zip(sales_data.get("dates", []), sales_data.get("amounts", []))
            ]
            self.sales_chart.update_chart(chart_items, "daily")

        cat_data = stats.get("category_distribution", [])
        if cat_data:
            labels = [c["name"] for c in cat_data]
            counts = [c["count"] for c in cat_data]
            self.pie_chart.update_chart(labels, counts, "Categories")

        self._load_alerts(stats)

    def _load_alerts(self, stats):
        while self.alerts_area.count():
            item = self.alerts_area.takeAt(0)
            if item and item.widget():
                item.widget().deleteLater()

        low = stats.get("low_stock", 0)
        expired = stats.get("expired", 0)
        out = stats.get("out_of_stock", 0)
        expiring = stats.get("expiring_soon", 0)

        if low > 0:
            alert = AlertCard(
                "Low Stock Alert",
                f"{low} medicine(s) are running low on stock. Please reorder soon.",
                "warning"
            )
            self.alerts_area.addWidget(alert)

        if out > 0:
            alert = AlertCard(
                "Out of Stock",
                f"{out} medicine(s) are completely out of stock. Restock immediately.",
                "danger"
            )
            self.alerts_area.addWidget(alert)

        if expiring > 0:
            alert = AlertCard(
                "Expiring Soon",
                f"{expiring} medicine(s) expire within the next 30 days. Plan a sale or return.",
                "warning"
            )
            self.alerts_area.addWidget(alert)

        if expired > 0:
            alert = AlertCard(
                "Expired Medicines",
                f"{expired} medicine(s) have expired. Please remove from inventory.",
                "danger"
            )
            self.alerts_area.addWidget(alert)

        if low == 0 and expired == 0 and out == 0 and expiring == 0:
            alert = AlertCard(
                "All Clear",
                "No alerts at this time. Everything looks good!",
                "success"
            )
            self.alerts_area.addWidget(alert)

        self.alerts_area.addStretch()

    def refresh(self):
        self.load_dashboard_data()

    def _confirm_reset_data(self):
        if not self.settings_controller:
            return
        confirmed = ConfirmDialog.show_confirm(
            "Reset All Data",
            "This will permanently erase all medicines, sales, purchases,\nsuppliers, customers, and transaction history.\n\nUser accounts and settings will be kept.\n\nAre you sure?",
            "danger",
            self
        )
        if not confirmed:
            return
        confirmed2 = ConfirmDialog.show_confirm(
            "Final Confirmation",
            "This action CANNOT be undone. All business data will be lost.\n\nProceed with reset?",
            "danger",
            self
        )
        if not confirmed2:
            return
        success, msg = self.settings_controller.reset_all_data()
        if success:
            ConfirmDialog.show_confirm("Success", msg, "info", self)
            self.refresh()
        else:
            ConfirmDialog.show_confirm("Error", msg, "danger", self)

    def apply_styles(self):
        from app.config import ThemeManager
        t = ThemeManager.current_theme()
        p = t["PRIMARY"]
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

        r, g, b = int(p[1:3], 16), int(p[3:5], 16), int(p[5:7], 16)
        p_light = f"#{min(255, r + 40):02X}{min(255, g + 40):02X}{min(255, b + 40):02X}"
        p_dark = f"#{max(0, r - 30):02X}{max(0, g - 30):02X}{max(0, b - 30):02X}"

        self.setStyleSheet(f"""
            QFrame#dashboardView {{ background-color: {bg}; }}
            QScrollArea#dashScroll {{ background-color: transparent; border: none; }}
            QWidget#dashContainer {{ background-color: transparent; }}
            QLabel#pageTitle {{ color: {text}; font-size: 24px; font-weight: bold; background: transparent; }}
            QPushButton#refreshBtn {{
                background-color: {surface}; color: {text_muted}; border: 1px solid {border};
                border-radius: 10px; padding: 8px 20px; font-size: 12px; font-weight: bold;
            }}
            QPushButton#refreshBtn:hover {{ background-color: {hover}; border-color: {p}; color: {p}; }}
            QPushButton#resetDataBtn {{
                background-color: {surface}; color: #EF4444; border: 1px solid #EF4444;
                border-radius: 10px; padding: 8px 20px; font-size: 12px; font-weight: bold;
            }}
            QPushButton#resetDataBtn:hover {{ background-color: #EF4444; color: #FFFFFF; }}
            QFrame#chartContainer, QFrame#actionsContainer, QFrame#alertsContainer {{
                background-color: {surface}; border: 1px solid {border}; border-radius: 16px;
            }}
            QLabel#sectionTitle {{
                color: {text}; font-size: 14px; font-weight: bold; background: transparent;
            }}
            QLabel#liveDot {{
                color: #22C55E; font-size: 14px; background: transparent;
            }}
            QLabel#liveLabel {{
                color: {text_muted}; font-size: 10px; font-weight: bold; background: transparent;
                border: 1px solid {border}; border-radius: 8px; padding: 3px 8px;
            }}
        """)

    def update_theme(self, is_dark):
        self.is_dark = is_dark
        self.apply_styles()
        for card in [self.today_sales_card, self.monthly_sales_card, self.total_medicines_card,
                     self.low_stock_card, self.today_profit_card, self.today_transactions_card,
                     self.out_of_stock_card, self.expiring_card, self.expired_card,
                     self.total_suppliers_card, self.total_customers_card,
                     self.new_sale_card, self.add_medicine_card, self.purchase_stock_card,
                     self.generate_report_card]:
            card.update_theme(is_dark)
        self.sales_chart.update_theme(is_dark)
        self.pie_chart.update_theme(is_dark)
