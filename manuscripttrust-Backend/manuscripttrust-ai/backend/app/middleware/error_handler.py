"""Global exception handling middleware.

Converts application exceptions and unhandled errors into consistent JSON
error responses while logging details appropriately.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.exceptions import BaseAppError
from app.utils.logging import get_logger

logger = get_logger(__name__)


def register_exception_handlers(app: FastAPI) -> None:
    """Register all exception handlers on the FastAPI application.

    Args:
        app: The FastAPI application instance.
    """

    @app.exception_handler(BaseAppError)
    async def app_error_handler(request: Request, exc: BaseAppError) -> JSONResponse:
        """Handle custom application errors."""
        logger.error(
            "App error: code={} status={} path={} detail={}",
            exc.error_code,
            exc.status_code,
            request.url.path,
            exc.message,
        )
        body: Dict[str, Any] = {
            "error_code": exc.error_code,
            "message": exc.message,
            "status_code": exc.status_code,
            "details": exc.details,
        }
        return JSONResponse(
            status_code=exc.status_code,
            content=body,
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        """Handle Pydantic request validation errors."""
        errors = exc.errors()
        logger.warning(
            "Validation error: path={} errors={}", request.url.path, errors
        )
        body: Dict[str, Any] = {
            "error_code": "VALIDATION_ERROR",
            "message": "Request validation failed",
            "status_code": status.HTTP_422_UNPROCESSABLE_ENTITY,
            "details": {"errors": errors},
        }
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=body,
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_error_handler(
        request: Request, exc: StarletteHTTPException
    ) -> JSONResponse:
        """Handle generic HTTP exceptions."""
        logger.warning(
            "HTTP error: status={} path={} detail={}",
            exc.status_code,
            request.url.path,
            exc.detail,
        )
        body: Dict[str, Any] = {
            "error_code": "HTTP_ERROR",
            "message": str(exc.detail),
            "status_code": exc.status_code,
            "details": None,
        }
        return JSONResponse(status_code=exc.status_code, content=body)

    @app.exception_handler(Exception)
    async def unhandled_error_handler(request: Request, exc: Exception) -> JSONResponse:
        """Handle any unhandled exception."""
        logger.exception("Unhandled error: path={}", request.url.path)
        body: Dict[str, Any] = {
            "error_code": "INTERNAL_SERVER_ERROR",
            "message": "An unexpected error occurred",
            "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
            "details": None,
        }
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=body,
        )
