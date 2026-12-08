"""Зависимости FastAPI: текущий пользователь из заголовков шлюза."""
from dataclasses import dataclass

from fastapi import Depends, Header, HTTPException


@dataclass
class CurrentUser:
    id: int
    role: str


def current_user(x_user_id: str = Header(""),
                 x_user_role: str = Header("anonymous")) -> CurrentUser:
    if not x_user_id or x_user_role == "anonymous":
        raise HTTPException(401, "Требуется вход в систему")
    return CurrentUser(int(x_user_id), x_user_role)


def librarian(user: CurrentUser = Depends(current_user)) -> CurrentUser:
    if user.role != "librarian":
        raise HTTPException(403, "Доступно только библиотекарю")
    return user
