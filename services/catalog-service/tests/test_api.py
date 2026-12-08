"""Интеграционные тесты HTTP API каталога (SQLite в памяти)."""
from fastapi.testclient import TestClient

from app.main import app

LIB = {"X-User-Role": "librarian"}
INTERNAL = {"X-Internal-Token": "dev-internal-token"}
NEW_BOOK = {"isbn": "978-5-00000-000-1", "title": "Тестовая книга",
            "authors": ["Иван Иванов"], "year": 2024,
            "publisher": "Тест", "genre": "Информатика"}


def test_search_by_author_and_title():
    with TestClient(app) as c:
        r = c.get("/books", params={"q": "ньюмен"})
        assert r.status_code == 200
        assert r.json()["items"][0]["title"] == "Создание микросервисов"
        r = c.get("/books", params={"q": "мастер"})
        assert r.json()["total"] == 1


def test_pagination_and_genre_filter():
    with TestClient(app) as c:
        r = c.get("/books", params={"size": 3, "page": 2})
        body = r.json()
        assert len(body["items"]) == 3 and body["total"] >= 8
        r = c.get("/books", params={"genre": "Научно-популярная"})
        assert all(b["genre"] == "Научно-популярная"
                   for b in r.json()["items"])


def test_create_book_requires_librarian():
    with TestClient(app) as c:
        r = c.post("/books", json=NEW_BOOK,
                   headers={"X-User-Role": "reader"})
        assert r.status_code == 403
        r = c.post("/books", json=NEW_BOOK, headers=LIB)
        assert r.status_code == 201
        book_id = r.json()["id"]
        r = c.post(f"/books/{book_id}/copies",
                   json={"inventory_number": "Т-1"}, headers=LIB)
        assert r.status_code == 201
        assert c.get(f"/books/{book_id}").json()["available"] == 1


def test_take_and_release_copy():
    with TestClient(app) as c:
        book = c.get("/books", params={"q": "Sapiens"}).json()["items"][0]
        url = f"/internal/books/{book['id']}/take-copy"
        assert c.post(url).status_code == 403
        r = c.post(url, headers=INTERNAL)
        assert r.status_code == 200 and r.json()["status"] == "loaned"
        assert c.post(url, headers=INTERNAL).status_code == 409
        copy_id = r.json()["id"]
        r = c.post(f"/internal/copies/{copy_id}/release", headers=INTERNAL)
        assert r.json()["status"] == "available"
