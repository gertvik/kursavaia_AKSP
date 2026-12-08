"""DTO каталога (схемы Pydantic)."""
from pydantic import BaseModel, ConfigDict, Field


class BookIn(BaseModel):
    isbn: str = Field(pattern=r"^[0-9\-X]{10,17}$")
    title: str = Field(min_length=1, max_length=300)
    authors: list[str] = Field(min_length=1)
    year: int = Field(ge=1450, le=2100)
    publisher: str = Field(max_length=150)
    genre: str = Field(max_length=60)
    description: str = ""


class CopyIn(BaseModel):
    inventory_number: str = Field(min_length=1, max_length=30)
    location: str = ""


class CopyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    book_id: int
    inventory_number: str
    location: str
    status: str


class BookOut(BaseModel):
    id: int
    isbn: str
    title: str
    authors: list[str]
    year: int
    publisher: str
    genre: str
    description: str
    total: int
    available: int


class BookPage(BaseModel):
    items: list[BookOut]
    total: int
    page: int
    size: int


def book_out(book) -> BookOut:
    """Преобразует модель Book в DTO с подсчётом свободных экземпляров."""
    free = [c for c in book.copies if c.status == "available"]
    return BookOut(
        id=book.id, isbn=book.isbn, title=book.title,
        authors=[a.full_name for a in book.authors], year=book.year,
        publisher=book.publisher, genre=book.genre,
        description=book.description,
        total=len([c for c in book.copies if c.status != "written_off"]),
        available=len(free),
    )
