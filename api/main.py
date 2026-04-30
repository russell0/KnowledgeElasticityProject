"""FastAPI application factory."""
from __future__ import annotations

import logging
import time
import uuid
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from . import __version__
from .config import Settings
from .deps.db import close_duckdb, get_duckdb
from .routes import capability, domains, effort, estimates, reproduce, system

settings = Settings()


def configure_logging() -> None:
    logging.basicConfig(
        level=settings.log_level,
        format='{"level":"%(levelname)s","logger":"%(name)s","message":"%(message)s"}',
    )


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    configure_logging()
    # Pre-warm the DuckDB connection.
    get_duckdb(settings)
    yield
    close_duckdb()


def create_app() -> FastAPI:
    app = FastAPI(
        title="Knowledge Elasticity Observatory API",
        version=__version__,
        description=(
            "Read-only public API for the Knowledge Elasticity Observatory. "
            "Surfaces per-domain effort elasticity estimates, effort and "
            "capability time series, and reproduction metadata. "
            "All numbers carry a `data_provenance` flag — `synthetic` in "
            "this preview build."
        ),
        lifespan=lifespan,
        contact={
            "name": "KEO project",
            "email": "hello@knowledge-elasticity.org",
        },
        license_info={"name": "MIT", "url": "https://opensource.org/licenses/MIT"},
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET", "OPTIONS"],
        allow_headers=["*"],
        allow_credentials=False,
    )

    @app.middleware("http")
    async def request_id_middleware(request: Request, call_next):  # type: ignore[no-untyped-def]
        request_id = request.headers.get("x-request-id") or uuid.uuid4().hex
        start = time.perf_counter()
        response = await call_next(request)
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        response.headers["x-request-id"] = request_id
        response.headers["x-response-time-ms"] = f"{elapsed_ms:.2f}"
        logging.getLogger("api.access").info(
            "%s %s %d %.1fms request_id=%s",
            request.method,
            request.url.path,
            response.status_code,
            elapsed_ms,
            request_id,
        )
        return response

    @app.exception_handler(404)
    async def not_found_handler(request: Request, exc):  # type: ignore[no-untyped-def]
        return JSONResponse(
            status_code=404,
            content={
                "error": "not_found",
                "message": f"Resource not found: {request.url.path}",
                "request_id": request.headers.get("x-request-id"),
            },
        )

    app.include_router(system.router, prefix="", tags=["system"])
    app.include_router(domains.router, prefix="/api/v1", tags=["domains"])
    app.include_router(effort.router, prefix="/api/v1", tags=["effort"])
    app.include_router(capability.router, prefix="/api/v1", tags=["capability"])
    app.include_router(estimates.router, prefix="/api/v1", tags=["estimates"])
    app.include_router(reproduce.router, prefix="/api/v1", tags=["reproduce"])

    return app


app = create_app()
