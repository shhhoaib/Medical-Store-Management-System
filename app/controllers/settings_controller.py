import logging
import os
import shutil
from datetime import datetime, timedelta
from urllib.parse import urlparse

from app.config import Config
from app.database.models import Settings, Backup
from app.database.connection import DatabaseManager
from app.utils.validators import sanitize_input

logger = logging.getLogger(__name__)


class SettingsController:
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager

    def get_setting(self, key: str) -> str or None:
        session = self.db.get_session()
        try:
            setting = session.query(Settings).filter(Settings.key == key).first()
            return setting.value if setting else None
        except Exception as e:
            logger.error(f"Get setting error: {e}")
            return None
        finally:
            self.db.close_session(session)

    def set_setting(self, key: str, value: str):
        session = self.db.get_session()
        try:
            setting = session.query(Settings).filter(Settings.key == key).first()
            if setting:
                setting.value = str(value)
            else:
                setting = Settings(
                    key=key,
                    value=str(value),
                    created_at=datetime.now()
                )
                session.add(setting)
            session.commit()
            logger.info(f"Setting updated: {key} = {value}")
        except Exception as e:
            session.rollback()
            logger.error(f"Set setting error: {e}")
        finally:
            self.db.close_session(session)

    def get_all_settings(self) -> dict:
        session = self.db.get_session()
        try:
            settings = session.query(Settings).all()
            return {s.key: s.value for s in settings}
        except Exception as e:
            logger.error(f"Get all settings error: {e}")
            return {}
        finally:
            self.db.close_session(session)

    def update_store_info(self, data: dict) -> tuple:
        store_fields = [
            "store_name", "store_address", "store_city", "store_state",
            "store_postal_code", "store_phone", "store_email", "store_gst",
            "store_license", "store_website", "store_currency", "store_tax_rate"
        ]
        session = self.db.get_session()
        try:
            for field in store_fields:
                if field in data:
                    value = sanitize_input(str(data[field]))
                    setting = session.query(Settings).filter(Settings.key == field).first()
                    if setting:
                        setting.value = value
                    else:
                        setting = Settings(
                            key=field,
                            value=value,
                            created_at=datetime.now()
                        )
                        session.add(setting)
            session.commit()
            logger.info("Store info updated")
            return True, "Store information updated successfully"
        except Exception as e:
            session.rollback()
            logger.error(f"Update store info error: {e}")
            return False, f"An error occurred: {e}"
        finally:
            self.db.close_session(session)

    def get_store_info(self) -> dict:
        raw_keys = [
            "store_name", "store_logo", "store_address", "store_phone",
            "store_email", "store_city", "store_state",
            "store_postal_code", "store_gst", "store_license",
            "store_website", "store_currency", "store_tax_rate"
        ]
        session = self.db.get_session()
        try:
            settings = session.query(Settings).filter(Settings.key.in_(raw_keys)).all()
            raw = {s.key: s.value for s in settings}
            for key in raw_keys:
                raw.setdefault(key, "")
            city = raw.get("store_city", "")
            state = raw.get("store_state", "")
            postal = raw.get("store_postal_code", "")
            full_address = raw.get("store_address", "").strip()
            if city and city not in full_address:
                full_address = (full_address + ", " + city).strip(", ")
            if state and state not in full_address:
                full_address = (full_address + ", " + state).strip(", ")
            if postal and postal not in full_address:
                full_address = (full_address + " - " + postal).strip(", ")
            return {
                "name": raw.get("store_name", ""),
                "logo": raw.get("store_logo", ""),
                "address": full_address,
                "phone": raw.get("store_phone", ""),
                "email": raw.get("store_email", ""),
                "gst": raw.get("store_gst", ""),
                "license": raw.get("store_license", ""),
                "website": raw.get("store_website", ""),
                "currency": raw.get("store_currency", "Rs."),
                "tax_rate": raw.get("store_tax_rate", ""),
            }
        except Exception as e:
            logger.error(f"Get store info error: {e}")
            return {"name": "", "logo": "", "address": "", "phone": "", "email": "",
                    "gst": "", "license": "", "website": "", "currency": "Rs.", "tax_rate": ""}
        finally:
            self.db.close_session(session)

    def create_backup(self) -> tuple:
        session = self.db.get_session()
        try:
            backup_dir = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backups"
            )
            os.makedirs(backup_dir, exist_ok=True)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"backup_{timestamp}.sql"
            filepath = os.path.join(backup_dir, filename)

            db_url = self.db.get_database_url() if hasattr(self.db, "get_database_url") else ""
            if "sqlite" in str(db_url).lower():
                self._backup_sqlite(filepath)
            else:
                self._backup_mysql(filepath)

            if os.path.exists(filepath):
                backup = Backup(
                    filename=filename,
                    filepath=filepath,
                    file_size=os.path.getsize(filepath),
                    created_at=datetime.now()
                )
                session.add(backup)
                session.commit()
                logger.info(f"Backup created: {filepath}")
                return True, "Backup created successfully", filepath

            return False, "Backup file was not created", ""
        except Exception as e:
            session.rollback()
            logger.error(f"Create backup error: {e}")
            return False, f"An error occurred: {e}", ""
        finally:
            self.db.close_session(session)

    def _backup_sqlite(self, filepath: str):
        db_url = self.db.get_database_url() if hasattr(self.db, "get_database_url") else Config.DB_URL
        parsed = urlparse(db_url.replace("sqlite:///", "file:///"))
        db_path = parsed.path
        if not db_path or not os.path.exists(db_path):
            db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data", "medical_store.db")
        if os.path.exists(db_path):
            shutil.copy2(db_path, filepath)
            logger.info(f"SQLite database copied to {filepath}")

    def _backup_mysql(self, filepath: str):
        try:
            import subprocess
            db_url = self.db.get_database_url() if hasattr(self.db, "get_database_url") else ""
            parts = db_url.replace("mysql://", "").split("@")
            user_pass = parts[0].split(":")
            host_db = parts[1].split("/")

            username = user_pass[0]
            password = user_pass[1] if len(user_pass) > 1 else ""
            host = host_db[0]
            database = host_db[1].split("?")[0] if len(host_db) > 1 else "medical_store"

            cmd = f'mysqldump -h {host} -u {username} -p{password} {database} > "{filepath}"'
            subprocess.run(cmd, shell=True, check=True)
            logger.info(f"MySQL database dumped to {filepath}")
        except Exception as e:
            logger.error(f"MySQL backup error: {e}")
            raise

    def restore_backup(self, filepath: str) -> tuple:
        if not os.path.exists(filepath):
            return False, "Backup file not found"

        session = self.db.get_session()
        try:
            db_url = self.db.get_database_url() if hasattr(self.db, "get_database_url") else ""
            if "sqlite" in str(db_url).lower():
                db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data", "medical_store.db")
                shutil.copy2(filepath, db_path)
                logger.info(f"SQLite database restored from {filepath}")
            else:
                import subprocess
                parts = db_url.replace("mysql://", "").split("@")
                user_pass = parts[0].split(":")
                host_db = parts[1].split("/")

                username = user_pass[0]
                password = user_pass[1] if len(user_pass) > 1 else ""
                host = host_db[0]
                database = host_db[1].split("?")[0]

                cmd = f'mysql -h {host} -u {username} -p{password} {database} < "{filepath}"'
                subprocess.run(cmd, shell=True, check=True)

            return True, "Backup restored successfully"
        except Exception as e:
            logger.error(f"Restore backup error: {e}")
            return False, f"An error occurred: {e}"
        finally:
            self.db.close_session(session)

    def get_backups(self) -> list:
        session = self.db.get_session()
        try:
            return session.query(Backup).order_by(Backup.created_at.desc()).all()
        except Exception as e:
            logger.error(f"Get backups error: {e}")
            return []
        finally:
            self.db.close_session(session)

    def save_store_info(self, data: dict):
        keys_map = {
            "name": "store_name",
            "logo": "store_logo",
            "address": "store_address",
            "phone": "store_phone",
            "email": "store_email",
        }
        for view_key, db_key in keys_map.items():
            if view_key in data:
                self.set_setting(db_key, str(data[view_key]))

    def get_tax_settings(self) -> dict:
        return {
            "gst_percentage": self.get_setting("tax_rate") or "",
            "service_charge": self.get_setting("service_charge") or "",
        }

    def save_tax_settings(self, data: dict):
        self.set_setting("tax_rate", data.get("gst_percentage", ""))
        self.set_setting("service_charge", data.get("service_charge", ""))

    def get_backup_settings(self) -> dict:
        return {
            "auto_backup": self.get_setting("auto_backup") == "true",
            "interval": self.get_setting("backup_interval") or "Daily",
        }

    def save_backup_settings(self, data: dict) -> None:
        self.set_setting("auto_backup", "true" if data.get("auto_backup") else "false")
        self.set_setting("backup_interval", data.get("interval") or "Daily")

    def get_backup_history(self) -> list:
        backups = self.get_backups()
        result = []
        for b in backups:
            result.append({
                "filename": b.filename,
                "size": f"{b.file_size // 1024} KB" if b.file_size else "N/A",
                "date": b.created_at.strftime("%Y-%m-%d %H:%M") if b.created_at else "",
            })
        return result

    def reset_all_data(self) -> tuple:
        session = self.db.get_session()
        try:
            from app.database.models import (
                SaleItem, Sale, PurchaseItem, Purchase, MedicineBatch,
                Medicine, Supplier, Customer, ReturnItem, Return,
                Notification, ActivityLog
            )
            tables = [
                ReturnItem, Return, SaleItem, Sale,
                PurchaseItem, Purchase, MedicineBatch,
                Medicine, Supplier, Customer,
                Notification, ActivityLog
            ]
            for table in tables:
                session.query(table).delete()
            session.commit()
            logger.info("All business data has been reset successfully")
            return True, "All business data has been erased. Users and settings remain intact."
        except Exception as e:
            session.rollback()
            logger.error(f"Reset all data error: {e}")
            return False, f"An error occurred while resetting data: {e}"
        finally:
            self.db.close_session(session)

    def cleanup_old_backups(self, keep_days: int = 30) -> int:
        session = self.db.get_session()
        try:
            cutoff = datetime.now() - timedelta(days=keep_days)
            old_backups = session.query(Backup).filter(
                Backup.created_at < cutoff
            ).all()

            deleted_count = 0
            for backup in old_backups:
                try:
                    if os.path.exists(backup.filepath):
                        os.remove(backup.filepath)
                    session.delete(backup)
                    deleted_count += 1
                except Exception as e:
                    logger.warning(f"Failed to delete backup {backup.filename}: {e}")

            session.commit()
            if deleted_count > 0:
                logger.info(f"Cleaned up {deleted_count} old backup(s)")
            return deleted_count
        except Exception as e:
            session.rollback()
            logger.error(f"Cleanup old backups error: {e}")
            return 0
        finally:
            self.db.close_session(session)
