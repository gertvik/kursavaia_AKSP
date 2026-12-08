"""Клиент Catalog Service (адаптер внешнего API с повтором запроса)."""
import time

import httpx

from .config import CATALOG_URL, INTERNAL_TOKEN


class CatalogError(Exception):
    """Ошибка или недоступность сервиса каталога."""

    def __init__(self, status: int, detail: str):
        super().__init__(detail)
        self.status = status
        self.detail = detail


class CatalogClient:
    def __init__(self, base_url: str = CATALOG_URL, retries: int = 3):
        self.base = base_url.rstrip("/")
        self.retries = retries
        self.headers = {"X-Internal-Token": INTERNAL_TOKEN}

    def _call(self, method: str, path: str) -> dict:
        """HTTP-запрос с повтором при сетевой ошибке (Retry)."""
        for attempt in range(1, self.retries + 1):
            try:
                r = httpx.request(method, self.base + path,
                                  headers=self.headers, timeout=3.0)
                break
            except httpx.TransportError:
                if attempt == self.retries:
                    raise CatalogError(503, "Каталог недоступен")
                time.sleep(0.2 * attempt)
        if r.status_code >= 400:
            detail = r.json().get("detail", "Ошибка каталога")
            raise CatalogError(r.status_code, detail)
        return r.json()

    def get_book(self, book_id: int) -> dict:
        return self._call("GET", f"/books/{book_id}")

    def take_copy(self, book_id: int) -> dict:
        return self._call("POST", f"/internal/books/{book_id}/take-copy")

    def release_copy(self, copy_id: int) -> dict:
        return self._call("POST", f"/internal/copies/{copy_id}/release")


def get_catalog() -> CatalogClient:
    return CatalogClient()
