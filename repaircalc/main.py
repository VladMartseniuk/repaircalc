"""Точка входу: uvicorn repaircalc.main:app"""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .api.handlers import domain_handler, validation_handler
from .api.routes import router
from .core.errors import DomainError
from .db import database

STATIC = Path(__file__).with_name("static")


def create_app(db_path: str | None = None) -> FastAPI:
    path = db_path or database.default_db_path()

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        conn = database.connect(path)
        try:
            database.init_db(conn)
        finally:
            conn.close()
        yield

    app = FastAPI(title="RepairCalc", version="1.0", description="Розрахунок матеріалів для ремонту", lifespan=lifespan)
    app.state.db_path = path
    app.add_exception_handler(RequestValidationError, validation_handler)
    app.add_exception_handler(DomainError, domain_handler)
    app.include_router(router)
    app.mount("/static", StaticFiles(directory=STATIC), name="static")

    @app.get("/", include_in_schema=False)
    def index():
        return FileResponse(STATIC / "index.html")

    return app


app = create_app()
