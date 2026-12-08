"""Контроллеры (маршруты) сервиса каталога."""
from fastapi import APIRouter, Depends, HTTPException, Query

from .deps import get_repo, require_internal, require_librarian
from .repository import BookRepository
from .schemas import BookIn, BookOut, BookPage, CopyIn, CopyOut, book_out

public = APIRouter(tags=["Каталог"])
librarian = APIRouter(tags=["Фонд (библиотекарь)"],
                      dependencies=[Depends(require_librarian)])
internal = APIRouter(prefix="/internal", tags=["Внутренние"],
                     dependencies=[Depends(require_internal)])


def _book_or_404(repo: BookRepository, book_id: int):
    book = repo.get(book_id)
    if book is None:
        raise HTTPException(404, "Книга не найдена")
    return book


@public.get("/books", response_model=BookPage)
def search_books(q: str | None = None, genre: str | None = None,
                 page: int = Query(1, ge=1),
                 size: int = Query(10, ge=1, le=50),
                 repo: BookRepository = Depends(get_repo)):
    items, total = repo.search(q, genre, page, size)
    return BookPage(items=[book_out(b) for b in items], total=total,
                    page=page, size=size)


@public.get("/books/{book_id}", response_model=BookOut)
def get_book(book_id: int, repo: BookRepository = Depends(get_repo)):
    return book_out(_book_or_404(repo, book_id))


@public.get("/genres", response_model=list[str])
def genres(repo: BookRepository = Depends(get_repo)):
    return repo.genres()


@librarian.post("/books", response_model=BookOut, status_code=201)
def create_book(data: BookIn, repo: BookRepository = Depends(get_repo)):
    if repo.isbn_exists(data.isbn):
        raise HTTPException(409, "Книга с таким ISBN уже есть")
    return book_out(repo.create(data))


@librarian.post("/books/{book_id}/copies", response_model=CopyOut,
                status_code=201)
def add_copy(book_id: int, data: CopyIn,
             repo: BookRepository = Depends(get_repo)):
    book = _book_or_404(repo, book_id)
    if repo.inventory_exists(data.inventory_number):
        raise HTTPException(409, "Инвентарный номер занят")
    return repo.add_copy(book, data)


@librarian.get("/books/{book_id}/copies", response_model=list[CopyOut])
def list_copies(book_id: int, repo: BookRepository = Depends(get_repo)):
    return _book_or_404(repo, book_id).copies


@internal.post("/books/{book_id}/take-copy", response_model=CopyOut)
def take_copy(book_id: int, repo: BookRepository = Depends(get_repo)):
    _book_or_404(repo, book_id)
    copy = repo.take_available_copy(book_id)
    if copy is None:
        raise HTTPException(409, "Нет свободных экземпляров")
    return copy


@internal.post("/copies/{copy_id}/release", response_model=CopyOut)
def release_copy(copy_id: int, repo: BookRepository = Depends(get_repo)):
    copy = repo.release_copy(copy_id)
    if copy is None:
        raise HTTPException(404, "Экземпляр не найден")
    return copy
