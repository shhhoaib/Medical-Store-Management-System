import logging
from datetime import datetime, date

from sqlalchemy import func
from sqlalchemy.orm import joinedload

from app.database.models import Purchase, PurchaseItem, Medicine, Supplier
from app.database.connection import DatabaseManager
from app.controllers.batch_controller import BatchController
from app.utils.helpers import generate_po_number, parse_int, parse_float

logger = logging.getLogger(__name__)


class PurchaseController:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def create_purchase_order(self, purchase_data: dict, items: list[dict]) -> tuple:
        if not items:
            return False, "Purchase must have at least one item", None

        session = self.db.get_session()
        try:
            po_number = generate_po_number()

            total_amount = 0.0

            purchase_items = []
            for item in items:
                medicine = session.query(Medicine).filter(Medicine.medicine_id == item["medicine_id"]).first()
                if not medicine:
                    return False, f"Medicine ID {item['medicine_id']} not found", None

                quantity = parse_int(item.get("quantity", 1))
                if quantity <= 0:
                    return False, "Invalid quantity", None

                unit_cost = parse_float(item.get("unit_cost", 0))
                if unit_cost <= 0:
                    return False, f"Invalid unit cost for {medicine.name}", None

                total_cost = unit_cost * quantity

                purchase_item = PurchaseItem(
                    medicine_id=medicine.medicine_id,
                    quantity=quantity,
                    unit_cost=unit_cost,
                    total_cost=total_cost
                )
                purchase_items.append(purchase_item)

                total_amount += total_cost

            purchase = Purchase(
                po_number=po_number,
                supplier_id=purchase_data.get("supplier_id"),
                user_id=purchase_data.get("user_id"),
                total_amount=total_amount,
                status="Pending",
                notes=purchase_data.get("notes", ""),
                order_date=datetime.now()
            )
            purchase.items = purchase_items
            session.add(purchase)
            session.flush()
            session.commit()
            logger.info(
                f"Purchase order created: {po_number} | Items: {len(items)} | Total: {total_amount:.2f}"
            )
            return True, f"Purchase order created. PO: {po_number}", purchase
        except Exception as e:
            session.rollback()
            logger.error(f"Create purchase order error: {e}")
            return False, f"An error occurred: {e}", None
        finally:
            self.db.close_session(session)

    def receive_stock(self, purchase_id: int) -> tuple:
        session = self.db.get_session()
        try:
            purchase = session.query(Purchase).filter(Purchase.purchase_id == purchase_id).first()
            if not purchase:
                return False, "Purchase order not found"
            if purchase.status != "Pending":
                return False, f"Cannot receive stock. Status is '{purchase.status}'"

            for item in purchase.items:
                medicine = session.query(Medicine).filter(Medicine.medicine_id == item.medicine_id).first()
                if medicine:
                    medicine.quantity = (medicine.quantity or 0) + item.quantity
                    medicine.purchase_price = item.unit_cost
                    medicine.updated_at = datetime.now()
                    batch_controller = BatchController(self.db)
                    batch_controller.add_batch(
                        session,
                        medicine,
                        medicine.batch_number or f"BATCH-{purchase.purchase_id}",
                        medicine.expiry_date,
                        item.quantity,
                    )

            purchase.status = "Received"
            purchase.received_date = datetime.now()
            session.commit()
            logger.info(f"Stock received for purchase order: {purchase.po_number}")
            return True, f"Stock received for PO: {purchase.po_number}"
        except Exception as e:
            session.rollback()
            logger.error(f"Receive stock error: {e}")
            return False, f"An error occurred: {e}"
        finally:
            self.db.close_session(session)

    def get_purchase(self, purchase_id: int) -> Purchase or None:
        session = self.db.get_session()
        try:
            return session.query(Purchase).options(
                joinedload(Purchase.supplier),
                joinedload(Purchase.items).joinedload(PurchaseItem.medicine)
            ).filter(Purchase.purchase_id == purchase_id).first()
        except Exception as e:
            logger.error(f"Get purchase error: {e}")
            return None
        finally:
            self.db.close_session(session)

    def get_purchase_by_po(self, po_number: str) -> Purchase or None:
        session = self.db.get_session()
        try:
            return session.query(Purchase).options(
                joinedload(Purchase.supplier),
                joinedload(Purchase.items).joinedload(PurchaseItem.medicine)
            ).filter(Purchase.po_number == po_number).first()
        except Exception as e:
            logger.error(f"Get purchase by PO error: {e}")
            return None
        finally:
            self.db.close_session(session)

    def get_all_purchases(self) -> list:
        session = self.db.get_session()
        try:
            return session.query(Purchase).options(
                joinedload(Purchase.supplier),
                joinedload(Purchase.items)
            ).order_by(Purchase.order_date.desc()).all()
        except Exception as e:
            logger.error(f"Get all purchases error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def get_purchases_by_date_range(self, start_date, end_date) -> list:
        session = self.db.get_session()
        try:
            return session.query(Purchase).options(
                joinedload(Purchase.supplier),
                joinedload(Purchase.items)
            ).filter(
                func.date(Purchase.order_date).between(start_date, end_date)
            ).order_by(Purchase.order_date.desc()).all()
        except Exception as e:
            logger.error(f"Get purchases by date range error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def get_pending_purchases(self) -> list:
        session = self.db.get_session()
        try:
            return session.query(Purchase).options(
                joinedload(Purchase.supplier),
                joinedload(Purchase.items)
            ).filter(
                Purchase.status == "Pending"
            ).order_by(Purchase.order_date.asc()).all()
        except Exception as e:
            logger.error(f"Get pending purchases error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def cancel_purchase(self, purchase_id: int, reason: str = "") -> tuple:
        session = self.db.get_session()
        try:
            purchase = session.query(Purchase).filter(Purchase.purchase_id == purchase_id).first()
            if not purchase:
                return False, "Purchase order not found"
            if purchase.status == "Received":
                return False, "Cannot cancel a received purchase order"

            purchase.status = "Cancelled"
            purchase.notes = f"{purchase.notes or ''} | Cancelled: {reason}".strip()
            session.commit()
            logger.info(f"Purchase cancelled: {purchase.po_number} (reason: {reason})")
            return True, f"Purchase order {purchase.po_number} cancelled"
        except Exception as e:
            session.rollback()
            logger.error(f"Cancel purchase error: {e}")
            return False, f"An error occurred: {e}"
        finally:
            self.db.close_session(session)

    def get_total_purchases(self, start_date=None, end_date=None) -> float:
        session = self.db.get_session()
        try:
            query = session.query(func.coalesce(func.sum(Purchase.total_amount), 0))
            if start_date:
                query = query.filter(Purchase.order_date >= start_date)
            if end_date:
                query = query.filter(Purchase.order_date <= end_date)
            return float(query.scalar() or 0)
        except Exception as e:
            logger.error(f"Get total purchases error: {e}")
            return 0.0
        finally:
            self.db.close_session(session)

    def get_purchase_count(self, start_date=None, end_date=None) -> int:
        session = self.db.get_session()
        try:
            query = session.query(func.count(Purchase.purchase_id))
            if start_date:
                query = query.filter(Purchase.order_date >= start_date)
            if end_date:
                query = query.filter(Purchase.order_date <= end_date)
            return query.scalar() or 0
        except Exception as e:
            logger.error(f"Get purchase count error: {e}")
            return 0
        finally:
            self.db.close_session(session)

    def get_reorder_suggestions(self) -> list:
        session = self.db.get_session()
        try:
            medicines = session.query(Medicine).filter(
                Medicine.quantity <= Medicine.min_stock_level
            ).order_by(Medicine.name).all()

            suggestions = []
            for m in medicines:
                supplier_id = None
                supplier_name = ""
                unit_cost = m.purchase_price or 0.0
                px = session.query(Purchase).options(
                    joinedload(Purchase.items).joinedload(PurchaseItem.medicine),
                    joinedload(Purchase.supplier)
                ).filter(
                    Purchase.status.in_(["Received", "Pending"])
                ).join(PurchaseItem, PurchaseItem.purchase_id == Purchase.purchase_id).filter(
                    PurchaseItem.medicine_id == m.medicine_id
                ).order_by(Purchase.order_date.desc()).first()
                if px:
                    if px.supplier:
                        supplier_id = px.supplier.supplier_id
                        supplier_name = px.supplier.name
                    for pi in px.items:
                        if pi.medicine_id == m.medicine_id and pi.unit_cost:
                            unit_cost = pi.unit_cost
                            break

                needed = (m.min_stock_level or 10) - (m.quantity or 0)
                reorder_qty = max(m.reorder_level or 10, needed, 10)
                suggestions.append({
                    "medicine_id": m.medicine_id,
                    "name": m.name,
                    "quantity": m.quantity or 0,
                    "min_stock": m.min_stock_level or 0,
                    "suggested_qty": reorder_qty,
                    "unit_cost": unit_cost,
                    "supplier_id": supplier_id,
                    "supplier_name": supplier_name or "No supplier on file",
                })
            return suggestions
        except Exception as e:
            logger.error(f"Get reorder suggestions error: {e}")
            return []
        finally:
            self.db.close_session(session)
