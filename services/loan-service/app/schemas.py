"""DTO сервиса выдачи."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ReservationIn(BaseModel):
    book_id: int


class ReservationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    book_id: int
    book_title: str
    created_at: datetime
    expires_at: datetime
    status: str


class IssueIn(BaseModel):
    reservation_id: int


class LoanOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    book_id: int
    inventory_number: str
    book_title: str
    issued_at: datetime
    due_at: datetime
    returned_at: datetime | None
    renewals: int
    status: str
    overdue_days: int = 0
