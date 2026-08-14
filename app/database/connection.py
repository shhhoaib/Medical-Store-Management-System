import logging
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import Config, BASE_DIR

logger = logging.getLogger(__name__)

Base = declarative_base()


class DatabaseManager:
    def __init__(self, db_url=None):
        self.db_url = db_url or Config.DB_URL
        self._engine = None
        self._session_factory = None

    def get_database_url(self):
        return self.db_url

    def get_engine(self):
        if self._engine is None:
            self._engine = create_engine(
                self.db_url,
                echo=False,
                pool_pre_ping=True,
                connect_args={"check_same_thread": False}
                if "sqlite" in self.db_url
                else {},
            )
        return self._engine

    def get_session(self):
        if self._session_factory is None:
            engine = self.get_engine()
            self._session_factory = sessionmaker(bind=engine)
        return self._session_factory()

    def init_db(self):
        engine = self.get_engine()
        Base.metadata.create_all(engine)
        self._migrate_schema(engine)

    def _migrate_schema(self, engine):
        if "sqlite" not in self.db_url:
            return
        inspector = __import__("sqlalchemy").inspect(engine)
        tables = inspector.get_table_names()
        migrations = {
            "medicines": [
                ("company", "VARCHAR(200)"),
                ("dosage_form", "VARCHAR(50)"),
                ("strength", "VARCHAR(100)"),
                ("unit_type", "VARCHAR(50)"),
                ("pack_size", "INTEGER DEFAULT 1"),
                ("price_per_unit", "FLOAT DEFAULT 0.0"),
                ("price_per_pack", "FLOAT DEFAULT 0.0"),
            ],
            "users": [
                ("full_name", "VARCHAR(200)"),
                ("phone", "VARCHAR(50)"),
            ],
            "suppliers": [
                ("contact_person", "VARCHAR(200)"),
                ("city", "VARCHAR(100)"),
                ("gst_number", "VARCHAR(100)"),
            ],
            "customers": [
                ("email", "VARCHAR(150)"),
                ("city", "VARCHAR(100)"),
            ],
        }
        with engine.connect() as conn:
            for table, columns in migrations.items():
                if table not in tables:
                    continue
                existing = {c["name"] for c in inspector.get_columns(table)}
                for col_name, col_type in columns:
                    if col_name not in existing:
                        try:
                            conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {col_name} {col_type}"))
                            logger.info(f"Added column {table}.{col_name}")
                        except Exception as e:
                            logger.warning(f"Could not add {table}.{col_name}: {e}")
            conn.commit()

    def drop_db(self):
        engine = self.get_engine()
        Base.metadata.drop_all(engine)

    def close_session(self, session):
        if session:
            try:
                session.close()
            except Exception:
                pass

    def dispose(self):
        if self._engine:
            self._engine.dispose()
            self._engine = None
            self._session_factory = None
