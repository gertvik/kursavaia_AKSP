"""Модульные тесты хеширования паролей и JWT."""
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.security import (create_token, decode_token, hash_password,
                          verify_password)


def test_hash_and_verify():
    stored = hash_password("secret-123")
    assert stored.startswith("pbkdf2$")
    assert verify_password("secret-123", stored)
    assert not verify_password("secret-124", stored)


def test_same_password_different_salt():
    assert hash_password("a" * 8) != hash_password("a" * 8)


def test_verify_broken_hash():
    assert not verify_password("x", "broken")


def test_token_roundtrip():
    token = create_token(7, "reader")
    assert decode_token(token) == (7, "reader")


def test_token_expired():
    old = datetime.now(timezone.utc) - timedelta(hours=2)
    token = create_token(7, "reader", now=old)
    with pytest.raises(jwt.ExpiredSignatureError):
        decode_token(token)
