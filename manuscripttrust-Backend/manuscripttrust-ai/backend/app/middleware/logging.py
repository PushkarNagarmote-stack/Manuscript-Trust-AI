"""Request logging middleware.

Logs incoming requests and their outcomes with structured context,
including method, path, status, duration, IP, and user agent.
"""

from __future__ import annotations

import time
import uuid
from typing import Callable

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.utils.logging import get_logger

logger = get_logger(__name__)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware that logs each request with timing and metadata."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Log the request and response.

        Args:
            request: The incoming request.
            call_next: The next middleware/route handler.

        Returns:
            The response.
        """
        request_id = uuid.uuid4().hex[:12]
        start = time.perf_counter()
        client_ip = request.client.host if request.client else "unknown"
        user_agent = request.headers.get("user-agent", "")

        response = await call_next(request)

        elapsed_ms = (time.perf_counter() - start) * 1000
        logger.bind(
            request_id=request_id,
            method=request.method,
            path=request.url.path,
            status=response.status_code,
            elapsed_ms=round(elapsed_ms, 2),
            ip=client_ip,
            user_agent=user_agent,
        ).info(
            f"{request.method} {request.url.path} -> {response.status_code} "
            f"({elapsed_ms:.1f}ms)"
        )
        response.headers["X-Request-ID"] = request_id
        return response
