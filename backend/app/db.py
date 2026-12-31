from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings


class Base(DeclarativeBase):
    pass


def _ensure_sqlite_dir(database_url: str) -> None:
    if database_url.startswith("sqlite:///"):
        db_path = Path(database_url.replace("sqlite:///", "", 1))
        db_path.parent.mkdir(parents=True, exist_ok=True)


_ensure_sqlite_dir(settings.database_url)

engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if settings.database_url.startswith("sqlite") else {},
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def ensure_schema() -> None:
    if not settings.database_url.startswith("sqlite"):
        return
    statements = {
        "meetings": {
            "pinned": "ALTER TABLE meetings ADD COLUMN pinned BOOLEAN DEFAULT 0 NOT NULL",
            "sort_order": "ALTER TABLE meetings ADD COLUMN sort_order INTEGER DEFAULT 0 NOT NULL",
            "audio_path": "ALTER TABLE meetings ADD COLUMN audio_path VARCHAR(260)",
        },
        "todos": {
            "due_at": "ALTER TABLE todos ADD COLUMN due_at DATETIME",
        },
    }
    with engine.begin() as conn:
        for table, columns in statements.items():
            existing = {row[1] for row in conn.exec_driver_sql(f"PRAGMA table_info({table})")}
            if not existing:
                continue
            for name, sql in columns.items():
                if name not in existing:
                    conn.exec_driver_sql(sql)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
