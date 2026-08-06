"""FastAPI application entry point for ManuscriptTrust AI.

Wires together configuration, logging, middleware, database, storage,
and the v1 API routers. Provides lifespan management for startup/shutdown
hooks including Redis client setup and storage bucket initialization.
"""

from __future__ import annotations

import os
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import settings
from app.middleware.error_handler import register_exception_handlers
from app.middleware.logging import RequestLoggingMiddleware
from app.middleware.rate_limit import RateLimitMiddleware
from app.utils.logging import get_logger, setup_logging

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Application lifespan: configure services on startup and cleanup on shutdown.

    Args:
        app: The FastAPI application.

    Yields:
        None once startup is complete.
    """
    setup_logging()
    logger.info("Starting {} (env={})", settings.PROJECT_NAME, settings.ENVIRONMENT)

    # Configure Redis client for token blacklisting & rate limiting.
    _setup_redis()

    # Ensure the storage bucket exists (best-effort, non-fatal).
    _setup_storage()

    logger.info("Startup complete")
    yield
    logger.info("Shutting down {} ...", settings.PROJECT_NAME)


def _setup_redis() -> None:
    """Configure the shared Redis client for token blacklisting and rate limiting."""
    try:
        import redis

        from app.core.security import set_redis_client

        client = redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
            socket_connect_timeout=2,
            socket_timeout=2,
        )
        client.ping()
        set_redis_client(client)
        logger.info("Redis connected at {}", settings.REDIS_HOST)
    except Exception as exc:  # noqa: BLE001
        logger.warning("Redis unavailable, continuing without it: {}", exc)


def _setup_storage() -> None:
    """Initialize the MinIO/S3 storage bucket on startup (best-effort)."""
    try:
        from app.storage.s3 import storage_service

        storage_service.ensure_bucket()
        logger.info("Storage bucket ready: {}", storage_service.bucket)
    except Exception as exc:  # noqa: BLE001
        logger.warning("Storage initialization deferred: {}", exc)


def create_app() -> FastAPI:
    """Create and configure the FastAPI application.

    Returns:
        The configured FastAPI application.
    """
    app = FastAPI(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        debug=settings.DEBUG,
        openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # CORS
    cors_origins = [str(o) for o in settings.BACKEND_CORS_ORIGINS]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins or ["*"],
        allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
        allow_methods=settings.CORS_ALLOW_METHODS,
        allow_headers=settings.CORS_ALLOW_HEADERS,
    )

    # Custom middleware
    app.add_middleware(RequestLoggingMiddleware)
    app.add_middleware(RateLimitMiddleware)

    # Exception handlers
    register_exception_handlers(app)

    # Routers
    app.include_router(api_router, prefix=settings.API_V1_PREFIX)

    # Root health endpoint
    @app.get("/health", tags=["health"])
    async def health() -> dict:
        """Basic health check."""
        return {
            "status": "ok",
            "version": settings.VERSION,
            "environment": settings.ENVIRONMENT,
        }

    @app.get("/", tags=["root"])
    async def root() -> dict:
        """Root endpoint."""
        return {
            "app": settings.PROJECT_NAME,
            "version": settings.VERSION,
            "docs": "/docs",
            "health": "/health",
        }

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        workers=settings.WORKERS,
        reload=settings.DEBUG,
    )
