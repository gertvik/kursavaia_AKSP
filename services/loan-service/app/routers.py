"""Контроллеры сервиса выдачи."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import domain, services
from .catalog_client import CatalogClient, get_catalog
from .db import get_session
from .deps import CurrentUser, current_user, librarian
from .models import Loan, Reservation
from .schemas import IssueIn, LoanOut, ReservationIn, ReservationOut

reader = APIRouter(tags=["Читатель"])
staff = APIRouter(tags=["Библиотекарь"])


def loan_out(loan: Loan) -> LoanOut:
    out = LoanOut.model_validate(loan)
    if loan.status == "active":
        out.overdue_days = domain.overdue_days(
            services.aware(loan.due_at), services.now_utc())
    return out


def _get(s: Session, model, obj_id: int):
    obj = s.get(model, obj_id)
    if obj is None:
        raise HTTPException(404, "Запись не найдена")
    return obj


@reader.post("/reservations", response_model=ReservationOut,
             status_code=201)
def create_reservation(data: ReservationIn,
                       user: CurrentUser = Depends(current_user),
                       s: Session = Depends(get_session),
                       catalog: CatalogClient = Depends(get_catalog)):
    return services.reserve(s, catalog, user.id, data.book_id)


@reader.get("/reservations/my", response_model=list[ReservationOut])
def my_reservations(user: CurrentUser = Depends(current_user),
                    s: Session = Depends(get_session)):
    q = select(Reservation).where(Reservation.user_id == user.id)
    return s.scalars(q.order_by(Reservation.id.desc())).all()


@reader.delete("/reservations/{res_id}", response_model=ReservationOut)
def cancel_reservation(res_id: int,
                       user: CurrentUser = Depends(current_user),
                       s: Session = Depends(get_session)):
    res = _get(s, Reservation, res_id)
    if res.user_id != user.id or res.status != "active":
        raise HTTPException(409, "Бронь нельзя отменить")
    res.status = "cancelled"
    s.commit()
    return res


@reader.get("/loans/my", response_model=list[LoanOut])
def my_loans(user: CurrentUser = Depends(current_user),
             s: Session = Depends(get_session)):
    q = select(Loan).where(Loan.user_id == user.id)
    return [loan_out(x) for x in s.scalars(q.order_by(Loan.id.desc()))]


@reader.post("/loans/{loan_id}/renew", response_model=LoanOut)
def renew_loan(loan_id: int, user: CurrentUser = Depends(current_user),
               s: Session = Depends(get_session)):
    loan = _get(s, Loan, loan_id)
    if loan.user_id != user.id or loan.status != "active":
        raise HTTPException(409, "Продление недоступно")
    return loan_out(services.renew(s, loan))


@staff.get("/reservations", response_model=list[ReservationOut])
def reservation_queue(_: CurrentUser = Depends(librarian),
                      s: Session = Depends(get_session)):
    q = select(Reservation).where(Reservation.status == "active")
    return s.scalars(q.order_by(Reservation.created_at)).all()


@staff.post("/loans", response_model=LoanOut, status_code=201)
def issue_loan(data: IssueIn, _: CurrentUser = Depends(librarian),
               s: Session = Depends(get_session),
               catalog: CatalogClient = Depends(get_catalog)):
    res = _get(s, Reservation, data.reservation_id)
    if res.status != "active":
        raise HTTPException(409, "Бронь уже обработана")
    return loan_out(services.issue(s, catalog, res))


@staff.get("/loans", response_model=list[LoanOut])
def active_loans(_: CurrentUser = Depends(librarian),
                 s: Session = Depends(get_session)):
    q = select(Loan).where(Loan.status == "active").order_by(Loan.due_at)
    return [loan_out(x) for x in s.scalars(q)]


@staff.post("/loans/{loan_id}/return", response_model=LoanOut)
def return_loan(loan_id: int, _: CurrentUser = Depends(librarian),
                s: Session = Depends(get_session),
                catalog: CatalogClient = Depends(get_catalog)):
    loan = _get(s, Loan, loan_id)
    if loan.status != "active":
        raise HTTPException(409, "Книга уже возвращена")
    return loan_out(services.return_book(s, catalog, loan))
