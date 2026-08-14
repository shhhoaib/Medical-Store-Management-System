import logging
from datetime import datetime, date, timedelta

from sqlalchemy import func, or_

from app.database.models import Medicine
from app.database.connection import DatabaseManager
from app.utils.validators import sanitize_input
from app.utils.helpers import parse_int, parse_float

logger = logging.getLogger(__name__)


class MedicineController:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def add_medicine(self, data: dict) -> tuple:
        name = sanitize_input(data.get("name", ""))
        if not name:
            return False, "Medicine name is required", None

        barcode = data.get("barcode", "")
        if barcode and self.check_barcode_exists(barcode):
            return False, "Barcode already exists", None

        session = self.db.get_session()
        try:
            medicine = Medicine(
                name=name,
                generic_name=sanitize_input(data.get("generic_name", "")),
                brand=sanitize_input(data.get("brand", "")),
                category=sanitize_input(data.get("category", "")),
                company=sanitize_input(data.get("company", "")),
                manufacturer=sanitize_input(data.get("manufacturer", "")),
                dosage_form=sanitize_input(data.get("dosage_form", "")),
                strength=sanitize_input(data.get("strength", "")),
                unit_type=sanitize_input(data.get("unit_type", "")),
                pack_size=parse_int(data.get("pack_size", 1)),
                price_per_unit=parse_float(data.get("price_per_unit", 0)),
                price_per_pack=parse_float(data.get("price_per_pack", 0)),
                purchase_price=parse_float(data.get("purchase_price", 0)),
                sale_price=parse_float(data.get("sale_price", 0)),
                discount=parse_float(data.get("discount", 0)),
                quantity=parse_int(data.get("quantity", 0)),
                min_stock_level=parse_int(data.get("min_stock_level", 10)),
                reorder_level=parse_int(data.get("reorder_level", 5)),
                manufacturing_date=data.get("manufacturing_date"),
                expiry_date=data.get("expiry_date"),
                barcode=barcode,
                batch_number=data.get("batch_number", ""),
                storage_instructions=sanitize_input(data.get("storage_instructions", "")),
                is_active=True,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            session.add(medicine)
            session.flush()
            if parse_int(data.get("quantity", 0)) > 0:
                from app.controllers.batch_controller import BatchController
                BatchController(self.db).add_batch(
                    session,
                    medicine,
                    data.get("batch_number", ""),
                    data.get("expiry_date"),
                    parse_int(data.get("quantity", 0)),
                )
            session.commit()
            logger.info(f"Medicine added: {medicine.name} (ID: {medicine.medicine_id})")
            return True, "Medicine added successfully", medicine
        except Exception as e:
            session.rollback()
            logger.error(f"Add medicine error: {e}")
            return False, f"An error occurred: {e}", None
        finally:
            self.db.close_session(session)

    def update_medicine(self, medicine_id: int, data: dict) -> tuple:
        session = self.db.get_session()
        try:
            medicine = session.query(Medicine).filter(Medicine.medicine_id == medicine_id).first()
            if not medicine:
                return False, "Medicine not found"

            barcode = data.get("barcode")
            if barcode and barcode != medicine.barcode and self.check_barcode_exists(barcode, medicine_id):
                return False, "Barcode already exists"

            updatable_fields = [
                "name", "generic_name", "brand", "category", "company",
                "manufacturer", "dosage_form", "strength", "unit_type",
                "pack_size", "price_per_unit", "price_per_pack",
                "purchase_price", "sale_price", "discount", "quantity",
                "min_stock_level", "reorder_level", "manufacturing_date",
                "expiry_date", "barcode", "batch_number", "storage_instructions", "is_active"
            ]
            for field in updatable_fields:
                if field in data:
                    setattr(medicine, field, data[field])

            medicine.updated_at = datetime.now()
            session.commit()
            logger.info(f"Medicine updated: {medicine.name} (ID: {medicine.medicine_id})")
            return True, "Medicine updated successfully"
        except Exception as e:
            session.rollback()
            logger.error(f"Update medicine error: {e}")
            return False, f"An error occurred: {e}"
        finally:
            self.db.close_session(session)

    def delete_medicine(self, medicine_id: int) -> tuple:
        session = self.db.get_session()
        try:
            medicine = session.query(Medicine).filter(Medicine.medicine_id == medicine_id).first()
            if not medicine:
                return False, "Medicine not found"

            session.delete(medicine)
            session.commit()
            logger.info(f"Medicine deleted: {medicine.name} (ID: {medicine.medicine_id})")
            return True, "Medicine deleted successfully"
        except Exception as e:
            session.rollback()
            logger.error(f"Delete medicine error: {e}")
            return False, f"An error occurred: {e}"
        finally:
            self.db.close_session(session)

    def get_medicine(self, medicine_id: int) -> Medicine or None:
        session = self.db.get_session()
        try:
            return session.query(Medicine).filter(Medicine.medicine_id == medicine_id).first()
        except Exception as e:
            logger.error(f"Get medicine error: {e}")
            return None
        finally:
            self.db.close_session(session)

    def search_medicines(self, query: str) -> list:
        if not query:
            return []

        q = f"%{query}%"
        session = self.db.get_session()
        try:
            return session.query(Medicine).filter(
                or_(
                    Medicine.name.ilike(q),
                    Medicine.generic_name.ilike(q),
                    Medicine.brand.ilike(q),
                    Medicine.category.ilike(q),
                    Medicine.barcode.ilike(q),
                    Medicine.batch_number.ilike(q)
                )
            ).order_by(Medicine.name).all()
        except Exception as e:
            logger.error(f"Search medicines error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def filter_by_category(self, category: str) -> list:
        session = self.db.get_session()
        try:
            return session.query(Medicine).filter(
                Medicine.category == category
            ).order_by(Medicine.name).all()
        except Exception as e:
            logger.error(f"Filter by category error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def filter_by_expiry(self, days: int = 30) -> list:
        cutoff = date.today() + timedelta(days=days)
        session = self.db.get_session()
        try:
            return session.query(Medicine).filter(
                Medicine.expiry_date <= cutoff,
                Medicine.expiry_date >= date.today()
            ).order_by(Medicine.expiry_date).all()
        except Exception as e:
            logger.error(f"Filter by expiry error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def get_expired_medicines(self) -> list:
        session = self.db.get_session()
        try:
            return session.query(Medicine).filter(
                Medicine.expiry_date < date.today()
            ).order_by(Medicine.expiry_date).all()
        except Exception as e:
            logger.error(f"Get expired medicines error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def get_low_stock(self) -> list:
        session = self.db.get_session()
        try:
            return session.query(Medicine).filter(
                Medicine.quantity <= Medicine.min_stock_level,
                Medicine.quantity > 0
            ).order_by(Medicine.quantity).all()
        except Exception as e:
            logger.error(f"Get low stock error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def get_out_of_stock(self) -> list:
        session = self.db.get_session()
        try:
            return session.query(Medicine).filter(Medicine.quantity == 0).order_by(Medicine.name).all()
        except Exception as e:
            logger.error(f"Get out of stock error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def get_all_medicines(self) -> list:
        session = self.db.get_session()
        try:
            return session.query(Medicine).order_by(Medicine.name).all()
        except Exception as e:
            logger.error(f"Get all medicines error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def get_categories(self) -> list:
        session = self.db.get_session()
        try:
            results = session.query(Medicine.category).filter(
                Medicine.category.isnot(None),
                Medicine.category != ""
            ).distinct().order_by(Medicine.category).all()
            return [r[0] for r in results]
        except Exception as e:
            logger.error(f"Get categories error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def get_total_count(self) -> int:
        session = self.db.get_session()
        try:
            return session.query(func.count(Medicine.medicine_id)).scalar() or 0
        except Exception as e:
            logger.error(f"Get total count error: {e}")
            return 0
        finally:
            self.db.close_session(session)

    def get_total_stock_value(self) -> float:
        session = self.db.get_session()
        try:
            result = session.query(
                func.sum(Medicine.quantity * Medicine.purchase_price)
            ).scalar()
            return float(result or 0)
        except Exception as e:
            logger.error(f"Get total stock value error: {e}")
            return 0.0
        finally:
            self.db.close_session(session)

    def get_medicine_stats(self) -> dict:
        session = self.db.get_session()
        try:
            total = session.query(func.count(Medicine.medicine_id)).scalar() or 0
            low_stock = session.query(func.count(Medicine.medicine_id)).filter(
                Medicine.quantity <= Medicine.min_stock_level,
                Medicine.quantity > 0
            ).scalar() or 0
            expired = session.query(func.count(Medicine.medicine_id)).filter(
                Medicine.expiry_date < date.today()
            ).scalar() or 0
            out_of_stock = session.query(func.count(Medicine.medicine_id)).filter(
                Medicine.quantity == 0
            ).scalar() or 0
            return {
                "total": total,
                "low_stock": low_stock,
                "expired": expired,
                "out_of_stock": out_of_stock
            }
        except Exception as e:
            logger.error(f"Get medicine stats error: {e}")
            return {"total": 0, "low_stock": 0, "expired": 0, "out_of_stock": 0}
        finally:
            self.db.close_session(session)

    def check_barcode_exists(self, barcode: str, exclude_id: int = None) -> bool:
        if not barcode:
            return False

        session = self.db.get_session()
        try:
            query = session.query(Medicine).filter(Medicine.barcode == barcode)
            if exclude_id:
                query = query.filter(Medicine.medicine_id != exclude_id)
            return query.first() is not None
        except Exception as e:
            logger.error(f"Check barcode exists error: {e}")
            return False
        finally:
            self.db.close_session(session)

    def adjust_stock(self, medicine_id: int, quantity_change: int, reason: str = "") -> tuple:
        session = self.db.get_session()
        try:
            medicine = session.query(Medicine).filter(Medicine.medicine_id == medicine_id).first()
            if not medicine:
                return False, "Medicine not found"

            new_quantity = medicine.quantity + quantity_change
            if new_quantity < 0:
                return False, "Insufficient stock"

            medicine.quantity = new_quantity
            medicine.updated_at = datetime.now()
            session.commit()
            logger.info(f"Stock adjusted for {medicine.name}: {quantity_change:+d} (reason: {reason})")
            return True, f"Stock adjusted successfully. New quantity: {new_quantity}"
        except Exception as e:
            session.rollback()
            logger.error(f"Adjust stock error: {e}")
            return False, f"An error occurred: {e}"
        finally:
            self.db.close_session(session)
