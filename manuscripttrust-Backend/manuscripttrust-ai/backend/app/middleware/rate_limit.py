"""Rate limiting middleware backed by Redis.

Implements a sliding-window counter per IP + route to protect the API from
abuse. Falls back to a per-process in-memory counter when Redis is
unavailable so requests are not blocked during Redis outages.
"""

from __future__ import annotations

import time
from collections import defaultdict
from typing import Callable, Deque, Dict, Tuple

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.core.config import settings
from app.core.exceptions import RateLimitExceededError
from app.utils.logging import get_logger

logger = get_logger(__name__)

# In-memory fallback: key -> deque of timestamps
_memory_counts: Dict[str, Deque[float]] = defaultdict(lambda: __import__("collections").deque())


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Middleware enforcing per-IP, per-path request rate limits."""

    def __init__(self, app, *, auth_paths: Tuple[str, ...] = ("/auth/",)) -> None:
        """Initialize the rate limiter.

        Args:
            app: The ASGI application.
            auth_paths: Path fragments treated as authentication routes.
        """
        super().__init__(app)
        self.auth_paths = auth_paths

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Enforce rate limits before forwarding the request.

        Args:
            request: The incoming request.
            call_next: The next middleware/route handler.

        Returns:
            The response, or a 429 response if rate-limited.
        """
        if not settings.RATE_LIMIT_ENABLED:
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"
        path = request.url.path
        is_auth = any(frag in path for frag in self.auth_paths)

        limit = (
            settings.RATE_LIMIT_AUTH_LIMIT
            if is_auth
            else settings.RATE_LIMIT_DEFAULT_LIMIT
        )
        window = (
            settings.RATE_LIMIT_AUTH_WINDOW
            if is_auth
            else settings.RATE_LIMIT_DEFAULT_WINDOW
        )

        key = f"{client_ip}:{path}"

        if self._check_redis(key, limit, window):
            try:
                return await call_next(request)
            finally:
                pass  # Redis-based counting already incremented
        else:
            # Fallback to in-memory limiter
            if self._check_memory(key, limit, window):
                return await call_next(request)

        logger.warning("Rate limit exceeded: ip={} path={}", client_ip, path)
        return JSONResponse(
            status_code=429,
            content={
                "error_code": "RATE_LIMIT_EXCEEDED",
                "message": "Too many requests. Please try again later.",
                "status_code": 429,
                "details": {"limit": limit, "window_seconds": window},
            },
        )

    def _check_redis(self, key: str, limit: int, window: int) -> bool:
        """Try to enforce the limit using Redis.

        Args:
            key: The rate-limit key.
            limit: The maximum number of requests.
            window: The window in seconds.

        Returns:
            True if Redis handled the check (and the request is allowed),
            False if Redis is unavailable so the caller should fall back.
        """
        try:
            import redis

            from app.core.security import get_redis_client

            client = get_redis_client()
            if client is None:
                return False
            cache_key = f"{settings.rate_limit_bucket_name}:{key}"
            import time as _time

            now = _time.time()
            pipe = client.pipeline()
            pipe.zremrangebyscore(cache_key, 0, now - window)
            pipe.zadd(cache_key, {str(now): now})
            pipe.expire(cache_key, window)
            pipe.zcard(cache_key)
            results = pipe.execute()
            count = results[-1]
            return int(count) <= limit
        except Exception:  # noqa: BLE001
            return False

    def _check_memory(self, key: str, limit: int, window: int) -> bool:
        """Enforce the limit using an in-memory sliding window.

        Args:
            key: The rate-limit key.
            limit: The maximum number of requests.
            window: The window in seconds.

        Returns:
            True if the request is allowed.
        """
        now = time.monotonic()
        dq: Deque[float] = _memory_counts[key]
        while dq and now - dq[0] > window:
            dq.popleft()
        if len(dq) >= limit:
            return False
        dq.append(now)
        return True
