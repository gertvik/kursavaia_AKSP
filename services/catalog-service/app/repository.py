"""Репозиторий каталога: весь доступ к БД сосредоточен здесь."""
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from .models import Author, Book, Copy
from .schemas import BookIn, CopyIn


class BookRepository:
    def __init__(self, session: Session):
        self.s = session

    def search(self, q: str | None, genre: str | None,
               page: int, size: int) -> tuple[list[Book], int]:
        """Поиск по названию, автору или ISBN с постраничным выводом."""
        stmt = select(Book)
        if q:
            like = f"%{q.lower()}%"
            stmt = stmt.where(or_(
                func.lower(Book.title).like(like),
                Book.isbn.like(like),
                Book.authors.any(func.lower(Author.full_name).like(like)),
            ))
        if genre:
            stmt = stmt.where(Book.genre == genre)
        total = self.s.scalar(
            select(func.count()).select_from(stmt.subquery()))
        rows = self.s.scalars(stmt.order_by(Book.title)
                              .offset((page - 1) * size).limit(size))
        return list(rows), total

    def get(self, book_id: int) -> Book | None:
        return self.s.get(Book, book_id)

    def genres(self) -> list[str]:
        return list(self.s.scalars(
            select(Book.genre).distinct().order_by(Book.genre)))

    def isbn_exists(self, isbn: str) -> bool:
        return self.s.scalar(select(Book.id).where(Book.isbn == isbn)) \
            is not None

    def _author(self, name: str) -> Author:
        author = self.s.scalar(
            select(Author).where(Author.full_name == name))
        if author is None:
            author = Author(full_name=name)
            self.s.add(author)
        return author

    def create(self, data: BookIn) -> Book:
        book = Book(**data.model_dump(exclude={"authors"}))
        book.authors = [self._author(n.strip()) for n in data.authors]
        self.s.add(book)
        self.s.commit()
        return book

    def add_copy(self, book: Book, data: CopyIn) -> Copy:
        copy = Copy(book_id=book.id, **data.model_dump())
        self.s.add(copy)
        self.s.commit()
        self.s.refresh(book)
        return copy

    def inventory_exists(self, number: str) -> bool:
        q = select(Copy.id).where(Copy.inventory_number == number)
        return self.s.scalar(q) is not None

    def take_available_copy(self, book_id: int) -> Copy | None:
        """Атомарно переводит первый свободный экземпляр в «выдан».

        FOR UPDATE SKIP LOCKED исключает выдачу одного экземпляра
        двум читателям при параллельных запросах (в PostgreSQL).
        """
        stmt = (select(Copy)
                .where(Copy.book_id == book_id,
                       Copy.status == "available")
                .order_by(Copy.id).limit(1)
                .with_for_update(skip_locked=True))
        copy = self.s.scalar(stmt)
        if copy is None:
            return None
        copy.status = "loaned"
        self.s.commit()
        return copy

    def release_copy(self, copy_id: int) -> Copy | None:
        copy = self.s.get(Copy, copy_id)
        if copy is not None:
            copy.status = "available"
            self.s.commit()
        return copy
