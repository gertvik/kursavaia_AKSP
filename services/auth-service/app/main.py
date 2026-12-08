"""Auth Service: регистрация, вход и проверка токена для шлюза."""
from contextlib import asynccontextmanager

import jwt
from fastapi import Depends, FastAPI, Header, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import config
from .db import Base, SessionLocal, engine, get_session
from .models import User
from .schemas import LoginIn, RegisterIn, TokenOut, UserOut
from .security import (create_token, decode_token, hash_password,
                       verify_password)


def seed_librarian() -> None:
    """Создаёт учётную запись библиотекаря при первом запуске."""
    with SessionLocal() as s:
        q = select(User).where(User.email == config.LIBRARIAN_EMAIL)
        if s.scalar(q) is None:
            s.add(User(email=config.LIBRARIAN_EMAIL,
                       full_name="Библиотекарь",
                       password_hash=hash_password(
                           config.LIBRARIAN_PASSWORD),
                       role="librarian"))
            s.commit()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(engine)
    seed_librarian()
    yield


app = FastAPI(title="Auth Service", version="1.0.0",
              lifespan=lifespan)


@app.post("/register", response_model=UserOut, status_code=201)
def register(data: RegisterIn, s: Session = Depends(get_session)):
    email = data.email.lower()
    if s.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "Пользователь уже существует")
    user = User(email=email, full_name=data.full_name,
                password_hash=hash_password(data.password))
    s.add(user)
    s.commit()
    return user


@app.post("/login", response_model=TokenOut)
def login(data: LoginIn, s: Session = Depends(get_session)):
    user = s.scalar(select(User).where(User.email == data.email.lower()))
    if user is None or not verify_password(data.password,
                                           user.password_hash):
        raise HTTPException(401, "Неверный e-mail или пароль")
    return TokenOut(access_token=create_token(user.id, user.role),
                    role=user.role, full_name=user.full_name)


@app.get("/verify", status_code=200)
def verify(response: Response, authorization: str | None = Header(None)):
    """Вызывается шлюзом Nginx (auth_request) перед каждым запросом.

    Без токена — анонимный пользователь, с неверным токеном — 401.
    """
    if not authorization:
        response.headers["X-User-Id"] = ""
        response.headers["X-User-Role"] = "anonymous"
        return {"role": "anonymous"}
    scheme, _, token = authorization.partition(" ")
    try:
        if scheme.lower() != "bearer":
            raise jwt.InvalidTokenError("bad scheme")
        user_id, role = decode_token(token)
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Недействительный токен")
    response.headers["X-User-Id"] = str(user_id)
    response.headers["X-User-Role"] = role
    return {"user_id": user_id, "role": role}


@app.get("/me", response_model=UserOut)
def me(x_user_id: str = Header(""), s: Session = Depends(get_session)):
    user = s.get(User, int(x_user_id)) if x_user_id else None
    if user is None:
        raise HTTPException(401, "Требуется вход")
    return user


@app.get("/health")
def health():
    return {"status": "ok"}
