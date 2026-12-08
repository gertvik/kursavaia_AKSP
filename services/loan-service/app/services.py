"""Сценарии выдачи: связывают правила, БД и каталог."""
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import domain
from .catalog_client import CatalogClient
from .models import Loan, Reservation


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def aware(dt: datetime) -> datetime:
    """SQLite возвращает даты без пояса — приводим к UTC."""
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def active_loans(s: Session, user_id: int) -> list[Loan]:
    return list(s.scalars(select(Loan).where(
        Loan.user_id == user_id, Loan.status == "active")))


def active_reservations(s: Session, user_id: int) -> list[Reservation]:
    return list(s.scalars(select(Reservation).where(
        Reservation.user_id == user_id, Reservation.status == "active")))


def reserve(s: Session, catalog: CatalogClient, user_id: int,
            book_id: int) -> Reservation:
    book = catalog.get_book(book_id)
    domain.check_can_reserve(
        book_id,
        [r.book_id for r in active_reservations(s, user_id)],
        [loan.book_id for loan in active_loans(s, user_id)])
    now = now_utc()
    res = Reservation(user_id=user_id, book_id=book_id,
                      book_title=book["title"], created_at=now,
                      expires_at=domain.reservation_expires(now))
    s.add(res)
    s.commit()
    return res


def issue(s: Session, catalog: CatalogClient,
          reservation: Reservation) -> Loan:
    """Выдача по брони: правила, затем экземпляр, затем запись."""
    now = now_utc()
    due = [aware(x.due_at) for x in active_loans(s, reservation.user_id)]
    domain.check_can_borrow(due, now)
    copy = catalog.take_copy(reservation.book_id)
    loan = Loan(user_id=reservation.user_id, book_id=reservation.book_id,
                copy_id=copy["id"],
                inventory_number=copy["inventory_number"],
                book_title=reservation.book_title, issued_at=now,
                due_at=domain.due_date(now))
    reservation.status = "fulfilled"
    s.add(loan)
    try:
        s.commit()
    except Exception:
        # компенсирующее действие: вернуть экземпляр в фонд
        s.rollback()
        catalog.release_copy(copy["id"])
        raise
    return loan


def renew(s: Session, loan: Loan) -> Loan:
    queue = s.scalar(select(func.count()).select_from(Reservation).where(
        Reservation.book_id == loan.book_id,
        Reservation.status == "active"))
    domain.check_can_renew(aware(loan.due_at), loan.renewals, queue,
                           now_utc())
    loan.due_at = domain.renewed_due(aware(loan.due_at))
    loan.renewals += 1
    s.commit()
    return loan


def return_book(s: Session, catalog: CatalogClient, loan: Loan) -> Loan:
    catalog.release_copy(loan.copy_id)
    loan.status = "returned"
    loan.returned_at = now_utc()
    s.commit()
    return loan
