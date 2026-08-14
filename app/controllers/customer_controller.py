import logging
from datetime import datetime

from sqlalchemy import func, or_, desc

from app.database.models import Customer, Sale
from app.database.connection import DatabaseManager
from app.utils.validators import sanitize_input, validate_phone

logger = logging.getLogger(__name__)


class CustomerController:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def add_customer(self, data: dict) -> tuple:
        name = sanitize_input(data.get("name", ""))
        if not name:
            return False, "Customer name is required", None

        phone = data.get("phone", "")
        if phone and not validate_phone(phone):
            return False, "Invalid phone number format", None

        session = self.db.get_session()
        try:
            customer = Customer(
                name=name,
                phone=phone,
                address=sanitize_input(data.get("address", "")),
                loyalty_points=int(data.get("loyalty_points", 0)),
                is_active=True,
                created_at=datetime.now()
            )
            session.add(customer)
            session.flush()
            session.commit()
            logger.info(f"Customer added: {customer.name} (ID: {customer.customer_id})")
            return True, "Customer added successfully", customer
        except Exception as e:
            session.rollback()
            logger.error(f"Add customer error: {e}")
            return False, f"An error occurred: {e}", None
        finally:
            self.db.close_session(session)

    def update_customer(self, customer_id: int, data: dict) -> tuple:
        session = self.db.get_session()
        try:
            customer = session.query(Customer).filter(Customer.customer_id == customer_id).first()
            if not customer:
                return False, "Customer not found"

            phone = data.get("phone", customer.phone)
            if phone and not validate_phone(phone):
                return False, "Invalid phone number format"

            updatable_fields = [
                "name", "phone", "address", "loyalty_points", "is_active"
            ]
            for field in updatable_fields:
                if field in data:
                    value = data[field]
                    if field not in ("loyalty_points", "is_active"):
                        value = sanitize_input(str(value))
                    setattr(customer, field, value)

            session.commit()
            logger.info(f"Customer updated: {customer.name} (ID: {customer.customer_id})")
            return True, "Customer updated successfully"
        except Exception as e:
            session.rollback()
            logger.error(f"Update customer error: {e}")
            return False, f"An error occurred: {e}"
        finally:
            self.db.close_session(session)

    def delete_customer(self, customer_id: int) -> tuple:
        session = self.db.get_session()
        try:
            customer = session.query(Customer).filter(Customer.customer_id == customer_id).first()
            if not customer:
                return False, "Customer not found"

            session.delete(customer)
            session.commit()
            logger.info(f"Customer deleted: {customer.name} (ID: {customer.customer_id})")
            return True, "Customer deleted successfully"
        except Exception as e:
            session.rollback()
            logger.error(f"Delete customer error: {e}")
            return False, f"An error occurred: {e}"
        finally:
            self.db.close_session(session)

    def get_customer(self, customer_id: int) -> Customer or None:
        session = self.db.get_session()
        try:
            return session.query(Customer).filter(Customer.customer_id == customer_id).first()
        except Exception as e:
            logger.error(f"Get customer error: {e}")
            return None
        finally:
            self.db.close_session(session)

    def search_customers(self, query: str) -> list:
        if not query:
            return []

        q = f"%{query}%"
        session = self.db.get_session()
        try:
            return session.query(Customer).filter(
                or_(
                    Customer.name.ilike(q),
                    Customer.phone.ilike(q)
                )
            ).order_by(Customer.name).all()
        except Exception as e:
            logger.error(f"Search customers error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def get_all_customers(self) -> list:
        session = self.db.get_session()
        try:
            return session.query(Customer).order_by(Customer.name).all()
        except Exception as e:
            logger.error(f"Get all customers error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def get_customer_count(self) -> int:
        session = self.db.get_session()
        try:
            return session.query(func.count(Customer.customer_id)).scalar() or 0
        except Exception as e:
            logger.error(f"Get customer count error: {e}")
            return 0
        finally:
            self.db.close_session(session)

    def get_customer_purchase_history(self, customer_id: int) -> list:
        session = self.db.get_session()
        try:
            return session.query(Sale).filter(
                Sale.customer_id == customer_id
            ).order_by(Sale.sale_date.desc()).all()
        except Exception as e:
            logger.error(f"Get customer purchase history error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def get_customer_total_spent(self, customer_id: int) -> float:
        session = self.db.get_session()
        try:
            result = session.query(
                func.coalesce(func.sum(Sale.total_amount), 0)
            ).filter(
                Sale.customer_id == customer_id,
                Sale.status == "Completed"
            ).scalar()
            return float(result or 0)
        except Exception as e:
            logger.error(f"Get customer total spent error: {e}")
            return 0.0
        finally:
            self.db.close_session(session)

    def add_loyalty_points(self, customer_id: int, points: int):
        session = self.db.get_session()
        try:
            customer = session.query(Customer).filter(Customer.customer_id == customer_id).first()
            if customer:
                customer.loyalty_points = (customer.loyalty_points or 0) + points
                session.commit()
                logger.info(f"Loyalty points added to {customer.name}: +{points}")
        except Exception as e:
            session.rollback()
            logger.error(f"Add loyalty points error: {e}")
        finally:
            self.db.close_session(session)

    def top_customers(self, limit: int = 10) -> list:
        session = self.db.get_session()
        try:
            return session.query(Customer).filter(
                Customer.is_active == True
            ).order_by(Customer.loyalty_points.desc()).limit(limit).all()
        except Exception as e:
            logger.error(f"Top customers error: {e}")
            return []
        finally:
            self.db.close_session(session)
