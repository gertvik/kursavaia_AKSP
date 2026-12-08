"""Подключение к базе данных сервиса (Database per Service)."""
from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy.pool import StaticPool

from .config import DATABASE_URL

if DATABASE_URL.startswith("sqlite"):
    # SQLite используется только в автотестах
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def _unicode_lower(dbapi_conn, _record):
        # встроенная lower() в SQLite не знает кириллицу
        dbapi_conn.create_function("lower", 1,
                                   lambda s: s.lower() if s else s)
else:
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)

SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    """Базовый класс моделей SQLAlchemy."""


def get_session():
    """Зависимость FastAPI: сессия БД на время одного запроса."""
    with SessionLocal() as session:
        yield session
