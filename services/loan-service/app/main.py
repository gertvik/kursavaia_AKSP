"""Loan Service: бронирование, выдача, продление и возврат книг."""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from .catalog_client import CatalogError
from .db import Base, engine
from .domain import RuleViolation
from .routers import reader, staff


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="Loan Service", version="1.0.0",
              lifespan=lifespan)
app.include_router(reader)
app.include_router(staff)


@app.exception_handler(RuleViolation)
def rule_violation(_req: Request, exc: RuleViolation):
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(CatalogError)
def catalog_error(_req: Request, exc: CatalogError):
    return JSONResponse(status_code=exc.status,
                        content={"detail": exc.detail})


@app.get("/health")
def health():
    return {"status": "ok"}
