"""Хеширование паролей (PBKDF2-SHA256) и выпуск JWT."""
import hashlib
import hmac
import os
from datetime import datetime, timedelta, timezone

import jwt

from .config import JWT_SECRET, JWT_TTL_MIN

ALGORITHM = "HS256"
ITERATIONS = 200_000


def hash_password(password: str) -> str:
    """Возвращает строку «алгоритм$итерации$соль$хеш»."""
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt, ITERATIONS
    )
    return f"pbkdf2${ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    """Сравнивает пароль с сохранённым хешем за постоянное время."""
    try:
        _, iters, salt, digest = stored.split("$")
    except ValueError:
        return False
    check = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), bytes.fromhex(salt), int(iters)
    )
    return hmac.compare_digest(check.hex(), digest)


def create_token(user_id: int, role: str, now=None) -> str:
    """Выпускает подписанный JWT со сроком жизни JWT_TTL_MIN."""
    now = now or datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "role": role,
        "iat": now,
        "exp": now + timedelta(minutes=JWT_TTL_MIN),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=ALGORITHM)


def decode_token(token: str) -> tuple[int, str]:
    """Проверяет подпись и срок; возвращает (id пользователя, роль).

    При ошибке поднимает jwt.InvalidTokenError.
    """
    data = jwt.decode(token, JWT_SECRET, algorithms=[ALGORITHM])
    return int(data["sub"]), data["role"]
