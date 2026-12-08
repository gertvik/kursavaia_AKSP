"""Модель данных сервиса выдачи: бронь и выдача."""
from datetime import datetime

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base


class Reservation(Base):
    """Бронь читателя на издание (очередь к библиотекарю)."""

    __tablename__ = "reservations"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, index=True)
    book_id: Mapped[int] = mapped_column(Integer, index=True)
    book_title: Mapped[str] = mapped_column(String(300))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # active | fulfilled | cancelled
    status: Mapped[str] = mapped_column(String(20), default="active")


class Loan(Base):
    """Выдача конкретного экземпляра читателю."""

    __tablename__ = "loans"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, index=True)
    book_id: Mapped[int] = mapped_column(Integer)
    copy_id: Mapped[int] = mapped_column(Integer)
    inventory_number: Mapped[str] = mapped_column(String(30))
    book_title: Mapped[str] = mapped_column(String(300))
    issued_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    due_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    returned_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True)
    renewals: Mapped[int] = mapped_column(Integer, default=0)
    # active | returned
    status: Mapped[str] = mapped_column(String(20), default="active")
