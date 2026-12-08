"""Демонстрационное наполнение каталога при первом запуске."""
from sqlalchemy import func, select

from .db import SessionLocal
from .models import Book
from .repository import BookRepository
from .schemas import BookIn, CopyIn

DEMO = [
    ("978-5-17-090334-4", "Мастер и Маргарита", ["Михаил Булгаков"],
     2015, "АСТ", "Художественная литература", 3),
    ("978-5-389-07435-4", "Преступление и наказание",
     ["Фёдор Достоевский"], 2016, "Азбука", "Художественная литература",
     2),
    ("978-5-4461-1145-9", "Создание микросервисов", ["Сэм Ньюмен"],
     2023, "Питер", "Информатика", 2),
    ("978-5-4461-1842-7", "Фундаментальный подход к программной "
     "архитектуре", ["Марк Ричардс", "Нил Форд"], 2023, "Питер",
     "Информатика", 1),
    ("978-5-4461-0772-8", "Чистая архитектура", ["Роберт Мартин"],
     2022, "Питер", "Информатика", 2),
    ("978-5-97060-555-6", "Изучаем SQL", ["Алан Бьюли"], 2021,
     "ДМК Пресс", "Информатика", 0),
    ("978-5-04-116894-2", "Краткая история времени",
     ["Стивен Хокинг"], 2021, "АСТ", "Научно-популярная", 2),
    ("978-5-91671-920-2", "Sapiens. Краткая история человечества",
     ["Юваль Ной Харари"], 2022, "Синдбад", "Научно-популярная", 1),
]


def seed_demo() -> None:
    with SessionLocal() as s:
        if s.scalar(select(func.count()).select_from(Book)):
            return
        repo = BookRepository(s)
        for n, (isbn, title, authors, year, pub, genre, k) in \
                enumerate(DEMO, 1):
            book = repo.create(BookIn(isbn=isbn, title=title,
                                      authors=authors, year=year,
                                      publisher=pub, genre=genre))
            for i in range(1, k + 1):
                repo.add_copy(book, CopyIn(
                    inventory_number=f"ИН-{n:03d}-{i:02d}",
                    location=f"Зал {1 + n % 2}, стеллаж {n}"))
