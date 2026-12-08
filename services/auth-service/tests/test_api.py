"""Интеграционные тесты HTTP API сервиса аутентификации."""
from fastapi.testclient import TestClient

from app.main import app


def test_register_login_verify():
    with TestClient(app) as c:
        r = c.post("/register", json={"email": "Ivan@Mail.ru",
                                      "full_name": "Иван Петров",
                                      "password": "password1"})
        assert r.status_code == 201
        assert r.json()["role"] == "reader"
        r = c.post("/register", json={"email": "ivan@mail.ru",
                                      "full_name": "Дубль",
                                      "password": "password1"})
        assert r.status_code == 409
        r = c.post("/login", json={"email": "ivan@mail.ru",
                                   "password": "password1"})
        token = r.json()["access_token"]
        r = c.get("/verify", headers={"Authorization": f"Bearer {token}"})
        assert r.status_code == 200
        assert r.headers["X-User-Role"] == "reader"


def test_login_wrong_password():
    with TestClient(app) as c:
        r = c.post("/login", json={"email": "librarian@library.local",
                                   "password": "wrong"})
        assert r.status_code == 401


def test_verify_anonymous_and_bad_token():
    with TestClient(app) as c:
        r = c.get("/verify")
        assert r.headers["X-User-Role"] == "anonymous"
        r = c.get("/verify", headers={"Authorization": "Bearer xxx"})
        assert r.status_code == 401
