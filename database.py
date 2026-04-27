import logging

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from models import Base

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("sqlalchemy.engine").setLevel(logging.INFO)

SQLITE_URL = "sqlite:///shop.db"

engine = create_engine(SQLITE_URL, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, future=True)


def create_database() -> None:
    """Создаёт SQLite базу данных и все таблицы из моделей."""
    Base.metadata.create_all(bind=engine)
