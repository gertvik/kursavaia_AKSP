"""Правила выдачи книг (сервисный слой без зависимостей от БД и HTTP).

Значения параметров — условные правила пользования библиотекой,
принятые для прототипа.
"""
from datetime import datetime, timedelta

MAX_ACTIVE_LOANS = 5      # книг на руках у одного читателя
LOAN_DAYS = 14            # срок выдачи
MAX_RENEWALS = 1          # продлений на одну выдачу
MAX_RESERVATIONS = 3      # активных броней у читателя
HOLD_DAYS = 3             # срок действия брони


class RuleViolation(Exception):
    """Нарушение правил пользования библиотекой (HTTP 409)."""


def check_can_borrow(active_due: list[datetime], now: datetime) -> None:
    """Проверяет, можно ли выдать читателю ещё одну книгу.

    active_due — сроки возврата книг, которые сейчас у читателя.
    """
    if len(active_due) >= MAX_ACTIVE_LOANS:
        raise RuleViolation(
            f"У читателя уже {MAX_ACTIVE_LOANS} книг на руках")
    if any(due < now for due in active_due):
        raise RuleViolation("Есть просроченные книги — выдача закрыта")


def due_date(issued_at: datetime) -> datetime:
    return issued_at + timedelta(days=LOAN_DAYS)


def check_can_renew(due_at: datetime, renewals: int,
                    queue_length: int, now: datetime) -> None:
    """Продление возможно один раз, до срока и если книгу не ждут."""
    if renewals >= MAX_RENEWALS:
        raise RuleViolation("Лимит продлений исчерпан")
    if due_at < now:
        raise RuleViolation("Срок возврата истёк — продление невозможно")
    if queue_length > 0:
        raise RuleViolation("Книгу ожидают другие читатели")


def renewed_due(due_at: datetime) -> datetime:
    return due_at + timedelta(days=LOAN_DAYS)


def overdue_days(due_at: datetime, now: datetime) -> int:
    """Число полных суток просрочки (0, если срок не истёк)."""
    return max(0, (now - due_at).days)


def check_can_reserve(book_id: int, reserved_books: list[int],
                      loaned_books: list[int]) -> None:
    """Бронь: не больше MAX_RESERVATIONS и без дублей по книге."""
    if book_id in reserved_books:
        raise RuleViolation("Эта книга уже забронирована вами")
    if book_id in loaned_books:
        raise RuleViolation("Эта книга уже у вас на руках")
    if len(reserved_books) >= MAX_RESERVATIONS:
        raise RuleViolation(
            f"Не больше {MAX_RESERVATIONS} активных броней")


def reservation_expires(created_at: datetime) -> datetime:
    return created_at + timedelta(days=HOLD_DAYS)
