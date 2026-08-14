import logging
from datetime import datetime

import bcrypt
from sqlalchemy import func, or_

from app.database.models import User
from app.database.connection import DatabaseManager
from app.utils.validators import sanitize_input, validate_email, validate_username, validate_password

logger = logging.getLogger(__name__)


class UserController:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def add_user(self, data: dict) -> tuple:
        username = data.get("username", "")
        if not validate_username(username):
            return False, "Invalid username (3-50 alphanumeric characters)", None

        email = data.get("email", "")
        if email and not validate_email(email):
            return False, "Invalid email format", None

        password = data.get("password", "")
        is_valid, msg = validate_password(password)
        if not is_valid:
            return False, msg, None

        session = self.db.get_session()
        try:
            existing = session.query(User).filter(
                (User.username == username) | (User.email == email)
            ).first()
            if existing:
                if existing.username == username:
                    return False, "Username already exists", None
                return False, "Email already exists", None

            hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())

            user = User(
                username=username,
                email=email,
                password_hash=hashed.decode("utf-8"),
                role=data.get("role", "cashier"),
                is_active=True,
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
            session.add(user)
            session.flush()
            session.commit()
            logger.info(f"User added: {user.username} (ID: {user.user_id})")
            return True, "User added successfully", user
        except Exception as e:
            session.rollback()
            logger.error(f"Add user error: {e}")
            return False, f"An error occurred: {e}", None
        finally:
            self.db.close_session(session)

    def update_user(self, user_id: int, data: dict) -> tuple:
        session = self.db.get_session()
        try:
            user = session.query(User).filter(User.user_id == user_id).first()
            if not user:
                return False, "User not found"

            username = data.get("username", user.username)
            email = data.get("email", user.email)

            existing = session.query(User).filter(
                (User.username == username) | (User.email == email),
                User.user_id != user_id
            ).first()
            if existing:
                if existing.username == username:
                    return False, "Username already exists", None
                return False, "Email already exists", None

            if email and not validate_email(email):
                return False, "Invalid email format"

            updatable_fields = ["username", "email", "role", "is_active"]
            for field in updatable_fields:
                if field in data:
                    setattr(user, field, data[field])

            password = data.get("password")
            if password:
                is_valid, msg = validate_password(password)
                if not is_valid:
                    return False, msg
                hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
                user.password_hash = hashed.decode("utf-8")

            user.updated_at = datetime.now()
            session.commit()
            logger.info(f"User updated: {user.username} (ID: {user.user_id})")
            return True, "User updated successfully"
        except Exception as e:
            session.rollback()
            logger.error(f"Update user error: {e}")
            return False, f"An error occurred: {e}"
        finally:
            self.db.close_session(session)

    def delete_user(self, user_id: int, current_user_id: int = None) -> tuple:
        if current_user_id and user_id == current_user_id:
            return False, "You cannot delete your own account"

        session = self.db.get_session()
        try:
            user = session.query(User).filter(User.user_id == user_id).first()
            if not user:
                return False, "User not found"

            session.delete(user)
            session.commit()
            logger.info(f"User deleted: {user.username} (ID: {user.user_id})")
            return True, "User deleted successfully"
        except Exception as e:
            session.rollback()
            logger.error(f"Delete user error: {e}")
            return False, f"An error occurred: {e}"
        finally:
            self.db.close_session(session)

    def get_user(self, user_id: int) -> User or None:
        session = self.db.get_session()
        try:
            return session.query(User).filter(User.user_id == user_id).first()
        except Exception as e:
            logger.error(f"Get user error: {e}")
            return None
        finally:
            self.db.close_session(session)

    def search_users(self, query: str) -> list:
        if not query:
            return []

        q = f"%{query}%"
        session = self.db.get_session()
        try:
            return session.query(User).filter(
                or_(
                    User.username.ilike(q),
                    User.email.ilike(q),
                    User.role.ilike(q)
                )
            ).order_by(User.username).all()
        except Exception as e:
            logger.error(f"Search users error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def get_all_users(self) -> list:
        session = self.db.get_session()
        try:
            return session.query(User).order_by(User.username).all()
        except Exception as e:
            logger.error(f"Get all users error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def get_user_count(self) -> int:
        session = self.db.get_session()
        try:
            return session.query(func.count(User.user_id)).scalar() or 0
        except Exception as e:
            logger.error(f"Get user count error: {e}")
            return 0
        finally:
            self.db.close_session(session)

    def get_users_by_role(self, role: str) -> list:
        session = self.db.get_session()
        try:
            return session.query(User).filter(
                User.role == role
            ).order_by(User.username).all()
        except Exception as e:
            logger.error(f"Get users by role error: {e}")
            return []
        finally:
            self.db.close_session(session)
