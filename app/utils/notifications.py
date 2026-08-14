import logging
from datetime import date, timedelta
from typing import Any, Dict, List, Optional

from app.database.models import Medicine, Notification, User

logger = logging.getLogger(__name__)

try:
    from plyer import notification as plyer_notification

    PLYER_AVAILABLE = True
except ImportError:
    PLYER_AVAILABLE = False


def send_desktop_notification(title: str, message: str, urgency: str = "normal") -> None:
    if PLYER_AVAILABLE:
        try:
            plyer_notification.notify(
                title=title,
                message=message,
                app_name="Medical Store Management System",
                timeout=5,
            )
            return
        except Exception as exc:
            logger.warning("plyer notification failed: %s", exc)
    logger.info("Desktop notification: [%s] %s - %s", urgency, title, message)


class NotificationManager:
    def __init__(self, db_session):
        self.db = db_session

    def check_low_stock(self) -> List[Medicine]:
        try:
            return (
                self.db.query(Medicine)
                .filter(
                    Medicine.quantity <= Medicine.min_stock_level,
                    Medicine.is_active == True,
                )
                .all()
            )
        except Exception as exc:
            logger.error("Error checking low stock: %s", exc)
            return []

    def check_expiry_30_days(self) -> List[Medicine]:
        try:
            today = date.today()
            cutoff = today + timedelta(days=30)
            return (
                self.db.query(Medicine)
                .filter(
                    Medicine.expiry_date >= today,
                    Medicine.expiry_date <= cutoff,
                    Medicine.is_active == True,
                )
                .all()
            )
        except Exception as exc:
            logger.error("Error checking 30-day expiry: %s", exc)
            return []

    def check_expired(self) -> List[Medicine]:
        try:
            today = date.today()
            return (
                self.db.query(Medicine)
                .filter(
                    Medicine.expiry_date < today,
                    Medicine.is_active == True,
                )
                .all()
            )
        except Exception as exc:
            logger.error("Error checking expired medicines: %s", exc)
            return []

    def send_low_stock_alerts(self) -> List[Notification]:
        notifications: List[Notification] = []
        low_stock_items = self.check_low_stock()
        admin_users = self._get_admin_users()

        for medicine in low_stock_items:
            title = "Low Stock Alert"
            message = (
                f"Medicine '{medicine.name}' is low on stock. "
                f"Current quantity: {medicine.quantity}, "
                f"Minimum level: {medicine.min_stock_level}."
            )

            for user in admin_users:
                notif = self.create_notification(
                    user_id=user.id,
                    title=title,
                    message=message,
                    notif_type="low_stock",
                )
                notifications.append(notif)

            send_desktop_notification(title, message, urgency="critical")

        return notifications

    def send_expiry_alerts(self) -> List[Notification]:
        notifications: List[Notification] = []
        admin_users = self._get_admin_users()

        expiring_soon = self.check_expiry_30_days()
        for medicine in expiring_soon:
            title = "Medicine Expiry Warning"
            message = (
                f"Medicine '{medicine.name}' (Batch: {medicine.batch_number}) "
                f"expires on {medicine.expiry_date}."
            )
            for user in admin_users:
                notif = self.create_notification(
                    user_id=user.id,
                    title=title,
                    message=message,
                    notif_type="expiry_warning",
                )
                notifications.append(notif)
            send_desktop_notification(title, message, urgency="normal")

        expired = self.check_expired()
        for medicine in expired:
            title = "Medicine Expired"
            message = (
                f"Medicine '{medicine.name}' (Batch: {medicine.batch_number}) "
                f"expired on {medicine.expiry_date}."
            )
            for user in admin_users:
                notif = self.create_notification(
                    user_id=user.id,
                    title=title,
                    message=message,
                    notif_type="expired",
                )
                notifications.append(notif)
            send_desktop_notification(title, message, urgency="critical")

        return notifications

    def create_notification(
        self,
        user_id: int,
        title: str,
        message: str,
        notif_type: str = "info",
    ) -> Optional[Notification]:
        try:
            notif = Notification(
                user_id=user_id,
                title=title,
                message=message,
                type=notif_type,
                is_read=False,
            )
            self.db.add(notif)
            self.db.commit()
            self.db.refresh(notif)
            return notif
        except Exception as exc:
            self.db.rollback()
            logger.error("Failed to create notification: %s", exc)
            return None

    def get_unread_notifications(self, user_id: int) -> List[Notification]:
        try:
            return (
                self.db.query(Notification)
                .filter(
                    Notification.user_id == user_id,
                    Notification.is_read == False,
                )
                .order_by(Notification.created_at.desc())
                .all()
            )
        except Exception as exc:
            logger.error("Error fetching unread notifications: %s", exc)
            return []

    def mark_as_read(self, notification_id: int) -> bool:
        try:
            notif = self.db.query(Notification).filter_by(id=notification_id).first()
            if notif:
                notif.is_read = True
                self.db.commit()
                return True
            return False
        except Exception as exc:
            self.db.rollback()
            logger.error("Error marking notification as read: %s", exc)
            return False

    def dismiss_notification(self, notification_id: int) -> bool:
        try:
            notif = self.db.query(Notification).filter_by(id=notification_id).first()
            if notif:
                self.db.delete(notif)
                self.db.commit()
                return True
            return False
        except Exception as exc:
            self.db.rollback()
            logger.error("Error dismissing notification: %s", exc)
            return False

    def get_all_notifications(
        self, user_id: int, limit: int = 50
    ) -> List[Notification]:
        try:
            return (
                self.db.query(Notification)
                .filter(Notification.user_id == user_id)
                .order_by(Notification.created_at.desc())
                .limit(limit)
                .all()
            )
        except Exception as exc:
            logger.error("Error fetching all notifications: %s", exc)
            return []

    def _get_admin_users(self) -> List[User]:
        try:
            return self.db.query(User).filter(User.role == "admin").all()
        except Exception as exc:
            logger.error("Error fetching admin users: %s", exc)
            return []
