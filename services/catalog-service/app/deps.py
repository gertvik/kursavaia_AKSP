"""Зависимости FastAPI: репозиторий и проверка ролей."""
from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from .config import INTERNAL_TOKEN
from .db import get_session
from .repository import BookRepository


def get_repo(s: Session = Depends(get_session)) -> BookRepository:
    return BookRepository(s)


def require_librarian(x_user_role: str = Header("anonymous")) -> None:
    """Роль передаёт шлюз после проверки JWT (заголовок X-User-Role)."""
    if x_user_role != "librarian":
        raise HTTPException(403, "Доступно только библиотекарю")


def require_internal(x_internal_token: str = Header("")) -> None:
    """Внутренние методы вызывает только сервис выдачи."""
    if x_internal_token != INTERNAL_TOKEN:
        raise HTTPException(403, "Внутренний метод")
