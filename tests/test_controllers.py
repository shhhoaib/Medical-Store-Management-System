import os
import sys
import unittest
from datetime import datetime, date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.database.connection import DatabaseManager
from app.database.seed import seed_database
from app.controllers.auth_controller import AuthController
from app.controllers.medicine_controller import MedicineController
from app.controllers.supplier_controller import SupplierController
from app.controllers.customer_controller import CustomerController
from app.controllers.sale_controller import SaleController
from app.controllers.purchase_controller import PurchaseController
from app.controllers.user_controller import UserController
from app.controllers.settings_controller import SettingsController


class TestControllers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_path = os.path.join("data", "test_medical_store.db")
        if os.path.exists(db_path):
            os.remove(db_path)
        cls.db_url = f"sqlite:///{db_path.replace(os.sep, '/')}"
        cls.db = DatabaseManager(cls.db_url)
        cls.db.init_db()
        session = cls.db.get_session()
        seed_database(session)
        cls.db.close_session(session)

        cls.auth = AuthController(cls.db)
        cls.medicine = MedicineController(cls.db)
        cls.supplier = SupplierController(cls.db)
        cls.customer = CustomerController(cls.db)
        cls.sale = SaleController(cls.db)
        cls.purchase = PurchaseController(cls.db)
        cls.user = UserController(cls.db)
        cls.settings = SettingsController(cls.db)

    def test_01_auth_login_success(self):
        success, msg, user = self.auth.authenticate("admin", "admin123")
        self.assertTrue(success)
        self.assertIsNotNone(user)
        self.assertEqual(user.role, "Admin")

    def test_02_auth_login_failure(self):
        success, msg, _ = self.auth.authenticate("admin", "wrongpassword")
        self.assertFalse(success)

    def test_03_auth_login_nonexistent(self):
        success, msg, _ = self.auth.authenticate("nonexistent", "password")
        self.assertFalse(success)

    def test_04_medicine_count(self):
        meds = self.medicine.get_all_medicines()
        self.assertGreaterEqual(len(meds), 20)

    def test_05_medicine_search(self):
        results = self.medicine.search_medicines("Paracetamol")
        self.assertGreaterEqual(len(results), 1)
        self.assertEqual(results[0].name, "Paracetamol")

    def test_06_medicine_low_stock(self):
        low = self.medicine.get_low_stock()
        self.assertIsInstance(low, list)

    def test_07_medicine_add(self):
        data = {
            "name": "TestMed", "category": "Test", "generic_name": "TestGen",
            "brand": "TestBrand", "manufacturer": "TestMfg",
            "purchase_price": 10.0, "sale_price": 25.0,
            "quantity": 100, "min_stock_level": 10,
            "expiry_date": date(2027, 12, 31)
        }
        success, msg, med = self.medicine.add_medicine(data)
        self.assertTrue(success, msg)
        self.assertIsNotNone(med)

    def test_08_medicine_update(self):
        data = {"sale_price": 30.0}
        success, msg = self.medicine.update_medicine(1, data)
        self.assertTrue(success, msg)

    def test_09_supplier_count(self):
        suppliers = self.supplier.get_all_suppliers()
        self.assertGreaterEqual(len(suppliers), 5)

    def test_10_supplier_add(self):
        data = {"name": "Test Supplier", "contact_number": "1234567890", "email": "test@supplier.com"}
        success, msg, sup = self.supplier.add_supplier(data)
        self.assertTrue(success, msg)

    def test_11_customer_count(self):
        customers = self.customer.get_all_customers()
        self.assertGreaterEqual(len(customers), 5)

    def test_12_customer_add(self):
        data = {"name": "Test Customer", "phone": "1234567890"}
        success, msg, cust = self.customer.add_customer(data)
        self.assertTrue(success, msg)

    def test_13_customer_search(self):
        results = self.customer.search_customers("Ahmed")
        self.assertGreaterEqual(len(results), 1)

    def test_14_daily_sales(self):
        total = self.sale.get_daily_sales_total()
        self.assertGreaterEqual(total, 0)

    def test_15_monthly_sales(self):
        total = self.sale.get_monthly_sales_total()
        self.assertGreater(total, 0)

    def test_16_create_sale(self):
        sale_data = {
            "user_id": 1, "customer_id": 1, "payment_method": "Cash",
            "tax_percentage": 0, "discount_amount": 0, "amount_paid": 100.0
        }
        items = [{"medicine_id": 1, "quantity": 2, "unit_price": 15.0}]
        success, msg, sale = self.sale.create_sale(sale_data, items)
        self.assertTrue(success, msg)

    def test_17_top_selling(self):
        top = self.sale.get_top_selling_medicines(5)
        self.assertIsInstance(top, list)

    def test_18_purchase_count(self):
        purchases = self.purchase.get_all_purchases()
        self.assertGreaterEqual(len(purchases), 5)

    def test_19_create_purchase(self):
        data = {"supplier_id": 1, "user_id": 1, "notes": "Test order"}
        items = [{"medicine_id": 1, "quantity": 50, "unit_cost": 12.0}]
        success, msg, po = self.purchase.create_purchase_order(data, items)
        self.assertTrue(success, msg)

    def test_20_user_count(self):
        users = self.user.get_all_users()
        self.assertGreaterEqual(len(users), 3)

    def test_21_user_add(self):
        data = {"username": "testuser", "email": "test@user.com", "password": "Test@1234", "role": "Pharmacist"}
        success, msg, u = self.user.add_user(data)
        self.assertTrue(success, msg)

    def test_22_settings(self):
        self.settings.set_setting("test_key", "test_value")
        val = self.settings.get_setting("test_key")
        self.assertEqual(val, "test_value")

    def test_23_medicine_stats(self):
        stats = self.medicine.get_medicine_stats()
        self.assertIn("total", stats)
        self.assertIn("low_stock", stats)
        self.assertIn("expired", stats)
        self.assertGreater(stats["total"], 0)

    def test_24_top_customers(self):
        top = self.customer.top_customers(5)
        self.assertIsInstance(top, list)


if __name__ == "__main__":
    unittest.main()
