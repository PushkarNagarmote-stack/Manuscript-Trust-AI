"""WebSocket connection manager for job progress (TICKET-022).

Manages open WebSocket connections per job and broadcasts status updates as the
pipeline progresses. Supports graceful reconnect: when a client reconnects, it
immediately receives the current persisted job state (not just future events).

This module is intentionally decoupled from FastAPI: it only depends on the
duck-typed WebSocket interface (``accept`` / ``send_text``), so it can be used
and tested independently of any web framework.
"""

from __future__ import annotations

import asyncio
import json
import logging
from typing import Dict, List, Protocol

logger = logging.getLogger(__name__)


class WebSocketLike(Protocol):
    """Minimal structural interface the connection manager relies on.

    Matches the subset of FastAPI's ``WebSocket`` used here, so any object
    providing ``accept`` and ``send_text`` can be managed without importing
    FastAPI.
    """

    async def accept(self) -> None:  # pragma: no cover - protocol stub
        ...

    async def send_text(self, data: str) -> None:  # pragma: no cover - stub
        ...


class JobProgressManager:
    """Tracks WebSocket connections and broadcasts job status updates."""

    def __init__(self) -> None:
        self._connections: Dict[str, List[WebSocketLike]] = {}
        self._loops: Dict[str, List[asyncio.AbstractEventLoop]] = {}
        # Keep strong references to in-flight broadcast tasks so that they are
        # not garbage-collected before they complete (see notify()).
        self._tasks: set = set()

    async def connect(self, job_id: str, websocket: WebSocketLike) -> None:
        await websocket.accept()
        self._connections.setdefault(job_id, []).append(websocket)
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:  # pragma: no cover - fallback
            loop = None
        self._loops.setdefault(job_id, []).append(loop)
        logger.info("WebSocket connected for job %s", job_id)

    def disconnect(self, job_id: str, websocket: WebSocketLike) -> None:
        conns = self._connections.get(job_id, [])
        if websocket in conns:
            idx = conns.index(websocket)
            conns.remove(websocket)
            loops = self._loops.get(job_id, [])
            if idx < len(loops):
                loops.pop(idx)
        if not conns:
            self._connections.pop(job_id, None)
            self._loops.pop(job_id, None)
        logger.info("WebSocket disconnected for job %s", job_id)

    async def broadcast(self, job_id: str, message: dict) -> None:
        """Send a status message to all connected clients for a job."""
        payload = json.dumps(message, default=str)
        for ws in list(self._connections.get(job_id, [])):
            try:
                await ws.send_text(payload)
            except Exception:  # noqa: BLE001
                self.disconnect(job_id, ws)

    def notify(self, job_id: int, message: dict) -> None:
        """Synchronously schedule a broadcast to a job's connections.

        Used by the in-process job runner / tests to push progress updates onto
        the event loop that owns the WebSocket connections. Safe to call from a
        background thread.
        """
        key = str(job_id)
        loops = self._loops.get(key, [])
        for loop in loops:
            if loop is not None and loop.is_running():
                loop.call_soon_threadsafe(self._schedule_broadcast, key, message)

    def _schedule_broadcast(self, job_id: str, message: dict) -> None:
        """Create and track a broadcast task so it is not garbage-collected."""
        task = asyncio.ensure_future(self.broadcast(job_id, message))
        self._tasks.add(task)
        # Drop the reference once the task completes.
        task.add_done_callback(self._tasks.discard)

    async def send_to_connection(self, websocket: WebSocketLike, message: dict) -> None:
        await websocket.send_text(json.dumps(message, default=str))


# Singleton instance used by the router and tests.
manager = JobProgressManager()


def build_status_message(job_id: int, status: str, stage: str, progress: int,
                         message: str = "", error: str = "") -> dict:
    """Build the standard progress payload shared by WS and polling endpoint."""
    return {
        "job_id": str(job_id),
        "status": status,
        "stage": stage,
        "progress": progress,
        "message": message,
        "error": error,
    }
