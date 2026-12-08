"""Catalog Service: каталог книг и учёт экземпляров фонда."""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from . import config
from .db import Base, engine
from .routers import internal, librarian, public
from .seed import seed_demo


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(engine)
    if config.SEED_DEMO:
        seed_demo()
    yield


app = FastAPI(title="Catalog Service", version="1.0.0",
              lifespan=lifespan)
app.include_router(public)
app.include_router(librarian)
app.include_router(internal)


@app.get("/health")
def health():
    return {"status": "ok"}
