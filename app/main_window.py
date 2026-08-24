import os
import sys

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QStackedWidget,
    QApplication, QFrame
)
from PySide6.QtCore import Qt, QSize, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QFont, QPalette, QColor, QIcon

from app.config import Config, ThemeConfig, ThemeManager, APP_NAME
from app.database.connection import DatabaseManager
from app.database.seed import seed_database
from app.controllers.auth_controller import AuthController
from app.controllers.medicine_controller import MedicineController
from app.controllers.supplier_controller import SupplierController
from app.controllers.customer_controller import CustomerController
from app.controllers.sale_controller import SaleController
from app.controllers.purchase_controller import PurchaseController
from app.controllers.batch_controller import BatchController
from app.controllers.report_controller import ReportController
from app.controllers.user_controller import UserController
from app.controllers.settings_controller import SettingsController
from app.views.components.sidebar import Sidebar
from app.views.components.navbar import Navbar
from app.views.login_view import LoginView
from app.views.dashboard_view import DashboardView
from app.views.medicine_view import MedicineView
from app.views.inventory_view import InventoryView
from app.views.supplier_view import SupplierView
from app.views.customer_view import CustomerView
from app.views.sales_history_view import SalesHistoryView
from app.views.pos_view import POSView
from app.views.purchase_view import PurchaseView
from app.views.report_view import ReportView
from app.views.user_view import UserView
from app.views.settings_view import SettingsView
from app.views.components.dialogs import ConfirmDialog
from app.views.components.theme_selector import ThemeSelectorDialog


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.is_dark = False
        self.current_user = None

        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(QIcon(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources", "icon.png")))
        self.setMinimumSize(1280, 800)
        self.resize(1440, 900)

        self.db_manager = DatabaseManager()
        self.db_manager.init_db()

        session = self.db_manager.get_session()
        try:
            seed_database(session)
        finally:
            self.db_manager.close_session(session)

        self.auth_controller = AuthController(self.db_manager)
        self.medicine_controller = MedicineController(self.db_manager)
        self.supplier_controller = SupplierController(self.db_manager)
        self.customer_controller = CustomerController(self.db_manager)
        self.sale_controller = SaleController(self.db_manager)
        self.purchase_controller = PurchaseController(self.db_manager)
        self.report_controller = ReportController(self.db_manager)
        self.user_controller = UserController(self.db_manager)
        self.settings_controller = SettingsController(self.db_manager)

        self.container = QWidget()
        self.setCentralWidget(self.container)
        self.container_layout = QStackedWidget(self.container)
        self.container_layout.setObjectName("mainContainer")

        outer_layout = QHBoxLayout(self.container)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)
        outer_layout.addWidget(self.container_layout)

        self.login_view = LoginView(self.auth_controller)
        self.login_view.login_successful.connect(self.on_login_success)
        self.login_view.set_settings_controller(self.settings_controller)
        self.container_layout.addWidget(self.login_view)

        self.main_app_widget = QWidget()
        self.main_app_widget.setObjectName("mainAppWidget")
        self.main_app_layout = QVBoxLayout(self.main_app_widget)
        self.main_app_layout.setContentsMargins(0, 0, 0, 0)
        self.main_app_layout.setSpacing(0)

        self.content_area = QHBoxLayout()
        self.content_area.setContentsMargins(0, 0, 0, 0)
        self.content_area.setSpacing(0)

        self.sidebar = Sidebar()
        self.sidebar.connect_navigation(self.on_navigation)

        self.navbar = Navbar()
        self.navbar.connect_theme_toggle(self.toggle_theme)
        self.navbar.connect_theme_selector(self.open_theme_selector)
        self.navbar.connect_menu_toggle(self.toggle_sidebar)
        self.navbar.logout_requested.connect(self.logout)

        self.views_stack = QStackedWidget()
        self.views_stack.setObjectName("viewsStack")

        self.dashboard_view = DashboardView(
            self.report_controller, self.medicine_controller,
            self.sale_controller, self.supplier_controller,
            self.customer_controller, self.settings_controller
        )
        self.dashboard_view.navigate_requested.connect(self.on_navigation)
        self.medicine_view = MedicineView(self.medicine_controller)
        self.batch_controller = BatchController(self.db_manager)
        try:
            self.batch_controller.backfill_batches()
        except Exception:
            pass
        self.inventory_view = InventoryView(self.medicine_controller, self.batch_controller)
        self.supplier_view = SupplierView(self.supplier_controller)
        self.customer_view = CustomerView(self.customer_controller)
        self.sales_history_view = SalesHistoryView(self.sale_controller)
        self.pos_view = POSView(
            self.medicine_controller, self.customer_controller,
            self.sale_controller
        )
        self.pos_view.set_settings_controller(self.settings_controller)
        self.purchase_view = PurchaseView(
            self.purchase_controller, self.medicine_controller,
            self.supplier_controller
        )
        self.report_view = ReportView(self.report_controller, self.medicine_controller, self.sale_controller, self.supplier_controller)
        self.user_view = UserView(self.user_controller, self.auth_controller)
        self.settings_view = SettingsView(settings_controller=self.settings_controller)

        from PySide6.QtCore import QTimer
        self.auto_backup_timer = QTimer(self)
        self.auto_backup_timer.timeout.connect(self._run_auto_backup_check)
        self.auto_backup_timer.start(5 * 60 * 1000)

        self.views = [
            self.dashboard_view,
            self.medicine_view,
            self.inventory_view,
            self.pos_view,
            self.supplier_view,
            self.customer_view,
            self.sales_history_view,
            self.purchase_view,
            self.report_view,
            self.user_view,
            self.settings_view,
        ]

        for v in self.views:
            self.views_stack.addWidget(v)

        self.sales_history_view.invoice_edit_requested.connect(self._edit_invoice_in_pos)

        self.nav_content = QVBoxLayout()
        self.nav_content.setContentsMargins(0, 0, 0, 0)
        self.nav_content.setSpacing(0)
        self.nav_content.addWidget(self.navbar)
        self.nav_content.addWidget(self.views_stack, 1)

        self.content_area.addWidget(self.sidebar)
        self.content_area.addLayout(self.nav_content, 1)

        self.main_app_layout.addLayout(self.content_area)
        self.container_layout.addWidget(self.main_app_widget)

        self.container_layout.setCurrentWidget(self.login_view)
        self.apply_theme()

    def on_login_success(self, user):
        self.current_user = user
        self.navbar.set_user_info(user.username, user.role)
        self.navbar.update_notification_badge(0)
        self.container_layout.setCurrentWidget(self.main_app_widget)
        self.sidebar.set_active_item(0)
        self.views_stack.setCurrentIndex(0)
        self.pos_view.set_current_user(user)
        self.purchase_view.set_current_user(user)
        self.dashboard_view.load_data()
        self.apply_theme()

    def logout(self):
        confirmed = ConfirmDialog.show_confirm(
            "Logout",
            "Are you sure you want to logout?",
            "question",
            self
        )
        if confirmed:
            self.current_user = None
            self.container_layout.setCurrentWidget(self.login_view)
            self.login_view.clear_fields()
            self.sidebar.set_active_item(-1)

    def on_navigation(self, index):
        if 0 <= index < len(self.views):
            self.views_stack.setCurrentIndex(index)
            view = self.views[index]
            view.load_data()
            view.refresh()

    def _edit_invoice_in_pos(self, invoice_number):
        self.views_stack.setCurrentIndex(3)
        self.sidebar.set_active_item(3)
        self.pos_view.load_invoice_for_edit(invoice_number)

    def toggle_theme(self):
        self.is_dark = not self.is_dark
        self.apply_theme()

    def open_theme_selector(self):
        if ThemeSelectorDialog.select_theme(self):
            self.apply_theme()

    def toggle_sidebar(self):
        self.sidebar.toggle_collapse()

    def apply_theme(self):
        t = ThemeManager.current_theme()
        p = t["PRIMARY"]
        if self.is_dark:
            bg = t["BG_DARK"]
            surface = t["SURFACE_DARK"]
            text = t["TEXT_DARK"]
            border = t["BORDER_DARK"]
        else:
            bg = t["BG_LIGHT"]
            surface = t["SURFACE_LIGHT"]
            text = t["TEXT_LIGHT"]
            border = t["BORDER_LIGHT"]

        self.setStyleSheet(f"""
            QMainWindow {{ background-color: {bg}; }}
            QWidget#mainAppWidget {{ background-color: {bg}; }}
            QStackedWidget#viewsStack {{ background-color: {bg}; border: none; }}
            QWidget#mainContainer {{ background-color: {bg}; }}
        """)

        self.sidebar.update_theme(self.is_dark)
        self.navbar.update_theme(self.is_dark)
        for v in self.views:
            if hasattr(v, 'update_theme'):
                v.update_theme(self.is_dark)
            if hasattr(v, 'apply_styles'):
                v.apply_styles()

    def apply_styles(self):
        self.apply_theme()

    def _run_auto_backup_check(self):
        if not self.settings_controller or not hasattr(self, "current_user") or not self.current_user:
            return
        try:
            backup = self.settings_controller.get_backup_settings()
            if not backup.get("auto_backup"):
                return
            interval = backup.get("interval", "Daily")
            hours = {"Daily": 24, "Weekly": 168, "Monthly": 720}.get(interval, 24)
            interval_ms = hours * 60 * 60 * 1000
            now_ms = __import__("time").time() * 1000
            if not hasattr(self, "_last_auto_backup_ms"):
                self._last_auto_backup_ms = now_ms
            if now_ms - self._last_auto_backup_ms >= interval_ms:
                self.settings_controller.create_backup()
                self._last_auto_backup_ms = now_ms
        except Exception:
            import traceback
            traceback.print_exc()


def run_app():
    app = QApplication(sys.argv)

    font = QFont("Segoe UI", 10)
    font.setStyleStrategy(QFont.PreferAntialias)
    app.setFont(font)

    app.setStyle("Fusion")

    window = MainWindow()
    window.show()
    window.raise_()
    window.activateWindow()

    sys.exit(app.exec())
