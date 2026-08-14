import logging
from datetime import datetime, date

from sqlalchemy import func, or_

from app.database.models import Medicine, MedicineBatch
from app.database.connection import DatabaseManager

logger = logging.getLogger(__name__)


class BatchController:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def get_batches(self, medicine_id=None) -> list:
        session = self.db.get_session()
        try:
            query = session.query(MedicineBatch)
            if medicine_id:
                query = query.filter(MedicineBatch.medicine_id == medicine_id)
            return query.order_by(MedicineBatch.expiry_date, MedicineBatch.received_date).all()
        except Exception as e:
            logger.error(f"Get batches error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def get_batches_with_medicine(self) -> list:
        session = self.db.get_session()
        try:
            results = session.query(
                MedicineBatch, Medicine.name, Medicine.medicine_id
            ).join(Medicine, Medicine.medicine_id == MedicineBatch.medicine_id).order_by(
                MedicineBatch.expiry_date
            ).all()
            return [
                {
                    "batch_id": b.batch_id,
                    "medicine_id": med_id,
                    "medicine_name": name,
                    "batch_number": b.batch_number or "",
                    "expiry_date": b.expiry_date,
                    "quantity": b.quantity,
                    "received_date": b.received_date,
                }
                for b, name, med_id in results
            ]
        except Exception as e:
            logger.error(f"Get batches with medicine error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def add_batch(self, session, medicine, batch_number, expiry_date, quantity):
        if not medicine:
            return None
        if quantity <= 0:
            return None

        existing = None
        if batch_number and expiry_date:
            existing = session.query(MedicineBatch).filter(
                MedicineBatch.medicine_id == medicine.medicine_id,
                MedicineBatch.batch_number == batch_number,
                MedicineBatch.expiry_date == expiry_date,
            ).first()
        elif batch_number:
            existing = session.query(MedicineBatch).filter(
                MedicineBatch.medicine_id == medicine.medicine_id,
                MedicineBatch.batch_number == batch_number,
            ).first()

        if existing:
            existing.quantity = (existing.quantity or 0) + quantity
            if expiry_date:
                existing.expiry_date = expiry_date
            return existing

        batch = MedicineBatch(
            medicine_id=medicine.medicine_id,
            batch_number=batch_number,
            expiry_date=expiry_date,
            quantity=quantity,
            received_date=datetime.now(),
        )
        session.add(batch)
        session.flush()
        return batch

    def deduct_fifo(self, session, medicine, quantity):
        if not medicine or quantity <= 0:
            return
        batches = session.query(MedicineBatch).filter(
            MedicineBatch.medicine_id == medicine.medicine_id,
            MedicineBatch.quantity > 0,
        ).order_by(
            MedicineBatch.expiry_date.is_(None),
            MedicineBatch.expiry_date,
            MedicineBatch.received_date,
        ).all()
        remaining = quantity
        for batch in batches:
            if remaining <= 0:
                break
            take = min(batch.quantity, remaining)
            batch.quantity -= take
            remaining -= take
        if remaining > 0:
            logger.warning(
                f"Batch FIFO shortage: medicine {medicine.medicine_id} had {quantity - remaining} batched, {remaining} un-tracked; Medicine.quantity adjusted separately"
            )

    def restore_to_batch(self, session, medicine, quantity):
        if not medicine or quantity <= 0:
            return
        batches = session.query(MedicineBatch).filter(
            MedicineBatch.medicine_id == medicine.medicine_id,
        ).order_by(
            MedicineBatch.expiry_date.is_(None),
            MedicineBatch.expiry_date.desc(),
            MedicineBatch.received_date.desc(),
        ).all()
        if batches:
            target = batches[0]
            target.quantity = (target.quantity or 0) + quantity
            return
        self.add_batch(session, medicine, medicine.batch_number or None, medicine.expiry_date, quantity)

    def backfill_batches(self):
        session = self.db.get_session()
        try:
            medicines = session.query(Medicine).filter(Medicine.quantity > 0).all()
            created = 0
            for med in medicines:
                has_batch = session.query(MedicineBatch).filter(
                    MedicineBatch.medicine_id == med.medicine_id
                ).first()
                if has_batch:
                    continue
                self.add_batch(
                    session,
                    med,
                    med.batch_number or f"BATCH-{med.medicine_id}",
                    med.expiry_date,
                    med.quantity,
                )
                created += 1
            session.commit()
            if created:
                logger.info(f"Backfilled {created} medicine batches from existing stock")
            return created
        except Exception as e:
            session.rollback()
            logger.error(f"Backfill batches error: {e}")
            return 0
        finally:
            self.db.close_session(session)

    def get_expiry_summary(self) -> dict:
        session = self.db.get_session()
        try:
            today = date.today()
            from datetime import timedelta
            expired = session.query(func.count(MedicineBatch.batch_id)).filter(
                MedicineBatch.expiry_date.isnot(None),
                MedicineBatch.expiry_date < today,
                MedicineBatch.quantity > 0,
            ).scalar() or 0
            expiring_soon = session.query(func.count(MedicineBatch.batch_id)).filter(
                MedicineBatch.expiry_date.isnot(None),
                MedicineBatch.expiry_date.between(today + timedelta(days=1), today + timedelta(days=30)),
                MedicineBatch.quantity > 0,
            ).scalar() or 0
            return {"expired_batches": expired, "expiring_soon_batches": expiring_soon}
        except Exception as e:
            logger.error(f"Get expiry summary error: {e}")
            return {"expired_batches": 0, "expiring_soon_batches": 0}
        finally:
            self.db.close_session(session)