"""Модель данных каталога: автор, книга, экземпляр."""
from sqlalchemy import Column, ForeignKey, Integer, String, Table, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base

book_authors = Table(
    "book_authors", Base.metadata,
    Column("book_id", ForeignKey("books.id", ondelete="CASCADE"),
           primary_key=True),
    Column("author_id", ForeignKey("authors.id"), primary_key=True),
)


class Author(Base):
    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(150), unique=True)


class Book(Base):
    """Издание (библиографическая запись)."""

    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    isbn: Mapped[str] = mapped_column(String(17), unique=True)
    title: Mapped[str] = mapped_column(String(300), index=True)
    year: Mapped[int] = mapped_column(Integer)
    publisher: Mapped[str] = mapped_column(String(150))
    genre: Mapped[str] = mapped_column(String(60), index=True)
    description: Mapped[str] = mapped_column(Text, default="")
    authors: Mapped[list[Author]] = relationship(
        secondary=book_authors, lazy="selectin")
    copies: Mapped[list["Copy"]] = relationship(
        back_populates="book", lazy="selectin",
        cascade="all, delete-orphan")


class Copy(Base):
    """Физический экземпляр книги с инвентарным номером."""

    __tablename__ = "copies"

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(
        ForeignKey("books.id", ondelete="CASCADE"))
    inventory_number: Mapped[str] = mapped_column(String(30), unique=True)
    location: Mapped[str] = mapped_column(String(60), default="")
    # available | loaned | written_off
    status: Mapped[str] = mapped_column(String(20), default="available")
    book: Mapped[Book] = relationship(back_populates="copies")
