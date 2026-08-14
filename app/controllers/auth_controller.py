import logging
from datetime import datetime, timedelta

import bcrypt

from app.database.models import User, ActivityLog
from app.database.connection import DatabaseManager
from app.utils.validators import validate_username, validate_password

logger = logging.getLogger(__name__)


class AuthController:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def authenticate(self, username_or_email: str, password: str) -> tuple:
        session = self.db.get_session()
        try:
            user = session.query(User).filter(
                (User.username == username_or_email) | (User.email == username_or_email)
            ).first()

            if not user:
                logger.warning(f"Login attempt for unknown user: {username_or_email}")
                return False, "Invalid username/email or password", None

            if self.check_account_locked(username_or_email):
                return False, "Account is locked. Try again later.", None

            if bcrypt.checkpw(password.encode("utf-8"), user.password_hash.encode("utf-8")):
                user.login_attempts = 0
                user.locked_until = None
                user.last_login = datetime.now()
                session.commit()
                self.log_activity(user.user_id, "login", "User", user.user_id, "User logged in")
                logger.info(f"User {user.username} logged in successfully")
                return True, "Login successful", user
            else:
                user.login_attempts = (user.login_attempts or 0) + 1
                if user.login_attempts >= 5:
                    user.locked_until = datetime.now() + timedelta(minutes=15)
                    logger.warning(f"Account {user.username} locked due to too many failed attempts")
                session.commit()
                return False, "Invalid username/email or password", None
        except Exception as e:
            session.rollback()
            logger.error(f"Authentication error: {e}")
            return False, "An error occurred during authentication", None
        finally:
            self.db.close_session(session)

    def change_password(self, user_id: int, old_password: str, new_password: str) -> tuple:
        is_valid, msg = validate_password(new_password)
        if not is_valid:
            return False, msg

        session = self.db.get_session()
        try:
            user = session.query(User).filter(User.user_id == user_id).first()
            if not user:
                return False, "User not found"

            if not bcrypt.checkpw(old_password.encode("utf-8"), user.password_hash.encode("utf-8")):
                return False, "Current password is incorrect"

            hashed = bcrypt.hashpw(new_password.encode("utf-8"), bcrypt.gensalt())
            user.password_hash = hashed.decode("utf-8")
            session.commit()
            self.log_activity(user_id, "password_change", "User", user_id, "Password changed")
            logger.info(f"Password changed for user {user.username}")
            return True, "Password changed successfully"
        except Exception as e:
            session.rollback()
            logger.error(f"Change password error: {e}")
            return False, "An error occurred while changing password"
        finally:
            self.db.close_session(session)

    def reset_password(self, user_id: int, new_password: str) -> tuple:
        is_valid, msg = validate_password(new_password)
        if not is_valid:
            return False, msg

        session = self.db.get_session()
        try:
            user = session.query(User).filter(User.user_id == user_id).first()
            if not user:
                return False, "User not found"

            hashed = bcrypt.hashpw(new_password.encode("utf-8"), bcrypt.gensalt())
            user.password_hash = hashed.decode("utf-8")
            session.commit()
            self.log_activity(user_id, "password_reset", "User", user_id, "Password reset by admin")
            logger.info(f"Password reset for user {user.username}")
            return True, "Password reset successfully"
        except Exception as e:
            session.rollback()
            logger.error(f"Reset password error: {e}")
            return False, "An error occurred while resetting password"
        finally:
            self.db.close_session(session)

    def check_account_locked(self, username_or_email: str) -> bool:
        session = self.db.get_session()
        try:
            user = session.query(User).filter(
                (User.username == username_or_email) | (User.email == username_or_email)
            ).first()

            if not user or user.locked_until is None:
                return False

            if datetime.now() > user.locked_until:
                user.locked_until = None
                user.login_attempts = 0
                session.commit()
                return False

            return True
        except Exception as e:
            logger.error(f"Check account locked error: {e}")
            return False
        finally:
            self.db.close_session(session)

    def unlock_account(self, user_id: int) -> tuple:
        session = self.db.get_session()
        try:
            user = session.query(User).filter(User.user_id == user_id).first()
            if not user:
                return False, "User not found"

            user.locked_until = None
            user.login_attempts = 0
            session.commit()
            logger.info(f"Account unlocked for user {user.username}")
            return True, "Account unlocked successfully"
        except Exception as e:
            session.rollback()
            logger.error(f"Unlock account error: {e}")
            return False, "An error occurred while unlocking account"
        finally:
            self.db.close_session(session)

    def log_activity(self, user_id: int, action: str, entity_type: str = None, entity_id: int = None, details: str = None):
        session = self.db.get_session()
        try:
            activity = ActivityLog(
                user_id=user_id,
                action=action,
                entity_type=entity_type,
                entity_id=entity_id,
                details=details,
                created_at=datetime.now()
            )
            session.add(activity)
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Log activity error: {e}")
        finally:
            self.db.close_session(session)

    def get_user_by_id(self, user_id: int) -> User or None:
        session = self.db.get_session()
        try:
            return session.query(User).filter(User.user_id == user_id).first()
        except Exception as e:
            logger.error(f"Get user by id error: {e}")
            return None
        finally:
            self.db.close_session(session)
