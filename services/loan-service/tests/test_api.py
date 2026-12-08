"""Интеграционные тесты API выдачи с подменой клиента каталога."""
from fastapi.testclient import TestClient

from app.catalog_client import CatalogError, get_catalog
from app.main import app

READER = {"X-User-Id": "10", "X-User-Role": "reader"}
LIB = {"X-User-Id": "1", "X-User-Role": "librarian"}


class FakeCatalog:
    """Заглушка каталога: у книги 1 один экземпляр, у книги 2 — ноль."""

    def __init__(self):
        self.free = {1: [101], 2: []}

    def get_book(self, book_id):
        if book_id not in self.free:
            raise CatalogError(404, "Книга не найдена")
        return {"id": book_id, "title": f"Книга {book_id}"}

    def take_copy(self, book_id):
        if not self.free[book_id]:
            raise CatalogError(409, "Нет свободных экземпляров")
        cid = self.free[book_id].pop()
        return {"id": cid, "inventory_number": f"ИН-{cid}"}

    def release_copy(self, copy_id):
        self.free[1].append(copy_id)
        return {"id": copy_id, "status": "available"}


fake = FakeCatalog()
app.dependency_overrides[get_catalog] = lambda: fake


def test_full_cycle():
    with TestClient(app) as c:
        assert c.get("/loans/my").status_code == 401
        r = c.post("/reservations", json={"book_id": 1}, headers=READER)
        assert r.status_code == 201
        res_id = r.json()["id"]
        r = c.post("/reservations", json={"book_id": 1}, headers=READER)
        assert r.status_code == 409
        assert c.post("/loans", json={"reservation_id": res_id},
                      headers=READER).status_code == 403
        r = c.post("/loans", json={"reservation_id": res_id}, headers=LIB)
        assert r.status_code == 201
        loan = r.json()
        assert loan["inventory_number"] == "ИН-101"
        r = c.post(f"/loans/{loan['id']}/renew", headers=READER)
        assert r.status_code == 200 and r.json()["renewals"] == 1
        r = c.post(f"/loans/{loan['id']}/renew", headers=READER)
        assert r.status_code == 409
        r = c.post(f"/loans/{loan['id']}/return", headers=LIB)
        assert r.json()["status"] == "returned"
        assert fake.free[1] == [101]


def test_issue_without_free_copy():
    with TestClient(app) as c:
        r = c.post("/reservations", json={"book_id": 2}, headers=READER)
        res_id = r.json()["id"]
        r = c.post("/loans", json={"reservation_id": res_id}, headers=LIB)
        assert r.status_code == 409
        assert "Нет свободных" in r.json()["detail"]
