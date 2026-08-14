import logging
from datetime import datetime

from sqlalchemy import func, or_

from app.database.models import Supplier, Purchase
from app.database.connection import DatabaseManager
from app.utils.validators import sanitize_input, validate_email, validate_phone

logger = logging.getLogger(__name__)


class SupplierController:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def add_supplier(self, data: dict) -> tuple:
        name = sanitize_input(data.get("name", ""))
        if not name:
            return False, "Supplier name is required", None

        email = data.get("email", "")
        if email and not validate_email(email):
            return False, "Invalid email format", None

        contact_number = data.get("contact_number", "")
        if contact_number and not validate_phone(contact_number):
            return False, "Invalid contact number format", None

        session = self.db.get_session()
        try:
            supplier = Supplier(
                name=name,
                contact_number=contact_number,
                email=email,
                address=sanitize_input(data.get("address", "")),
                ntn_number=data.get("ntn_number", ""),
                is_active=True,
                created_at=datetime.now()
            )
            session.add(supplier)
            session.flush()
            session.commit()
            logger.info(f"Supplier added: {supplier.name} (ID: {supplier.supplier_id})")
            return True, "Supplier added successfully", supplier
        except Exception as e:
            session.rollback()
            logger.error(f"Add supplier error: {e}")
            return False, f"An error occurred: {e}", None
        finally:
            self.db.close_session(session)

    def update_supplier(self, supplier_id: int, data: dict) -> tuple:
        session = self.db.get_session()
        try:
            supplier = session.query(Supplier).filter(Supplier.supplier_id == supplier_id).first()
            if not supplier:
                return False, "Supplier not found"

            email = data.get("email", supplier.email)
            if email and not validate_email(email):
                return False, "Invalid email format"

            contact_number = data.get("contact_number", supplier.contact_number)
            if contact_number and not validate_phone(contact_number):
                return False, "Invalid contact number format"

            updatable_fields = [
                "name", "contact_number", "email", "address", "ntn_number", "is_active"
            ]
            for field in updatable_fields:
                if field in data:
                    setattr(supplier, field, data[field] if field in ("is_active",) else sanitize_input(str(data[field])))

            session.commit()
            logger.info(f"Supplier updated: {supplier.name} (ID: {supplier.supplier_id})")
            return True, "Supplier updated successfully"
        except Exception as e:
            session.rollback()
            logger.error(f"Update supplier error: {e}")
            return False, f"An error occurred: {e}"
        finally:
            self.db.close_session(session)

    def delete_supplier(self, supplier_id: int) -> tuple:
        session = self.db.get_session()
        try:
            supplier = session.query(Supplier).filter(Supplier.supplier_id == supplier_id).first()
            if not supplier:
                return False, "Supplier not found"

            session.delete(supplier)
            session.commit()
            logger.info(f"Supplier deleted: {supplier.name} (ID: {supplier.supplier_id})")
            return True, "Supplier deleted successfully"
        except Exception as e:
            session.rollback()
            logger.error(f"Delete supplier error: {e}")
            return False, f"An error occurred: {e}"
        finally:
            self.db.close_session(session)

    def get_supplier(self, supplier_id: int) -> Supplier or None:
        session = self.db.get_session()
        try:
            return session.query(Supplier).filter(Supplier.supplier_id == supplier_id).first()
        except Exception as e:
            logger.error(f"Get supplier error: {e}")
            return None
        finally:
            self.db.close_session(session)

    def search_suppliers(self, query: str) -> list:
        if not query:
            return []

        q = f"%{query}%"
        session = self.db.get_session()
        try:
            return session.query(Supplier).filter(
                or_(
                    Supplier.name.ilike(q),
                    Supplier.contact_number.ilike(q),
                    Supplier.email.ilike(q),
                    Supplier.ntn_number.ilike(q)
                )
            ).order_by(Supplier.name).all()
        except Exception as e:
            logger.error(f"Search suppliers error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def get_all_suppliers(self) -> list:
        session = self.db.get_session()
        try:
            return session.query(Supplier).order_by(Supplier.name).all()
        except Exception as e:
            logger.error(f"Get all suppliers error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def get_supplier_count(self) -> int:
        session = self.db.get_session()
        try:
            return session.query(func.count(Supplier.supplier_id)).scalar() or 0
        except Exception as e:
            logger.error(f"Get supplier count error: {e}")
            return 0
        finally:
            self.db.close_session(session)

    def get_supplier_purchase_history(self, supplier_id: int) -> list:
        session = self.db.get_session()
        try:
            return session.query(Purchase).filter(
                Purchase.supplier_id == supplier_id
            ).order_by(Purchase.order_date.desc()).all()
        except Exception as e:
            logger.error(f"Get supplier purchase history error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def get_supplier_ledger(self, supplier_id: int) -> dict:
        session = self.db.get_session()
        try:
            result = session.query(
                func.count(Purchase.purchase_id),
                func.coalesce(func.sum(Purchase.total_amount), 0)
            ).filter(Purchase.supplier_id == supplier_id).first()

            last_purchase = session.query(Purchase).filter(
                Purchase.supplier_id == supplier_id
            ).order_by(Purchase.order_date.desc()).first()

            return {
                "total_purchases": result[0] or 0,
                "total_amount": float(result[1] or 0),
                "last_purchase_date": last_purchase.order_date if last_purchase else None
            }
        except Exception as e:
            logger.error(f"Get supplier ledger error: {e}")
            return {"total_purchases": 0, "total_amount": 0.0, "last_purchase_date": None}
        finally:
            self.db.close_session(session)
