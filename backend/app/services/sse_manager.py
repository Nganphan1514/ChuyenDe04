"""In-process Server-Sent Events (SSE) broadcaster for Admin live dashboard."""
import asyncio
import json
from typing import Any, AsyncGenerator, Dict, Optional


class SSEManager:
    """Thread-safe / asyncio-safe pub-sub manager for SSE subscribers."""

    def __init__(self) -> None:
        self._subscribers: Dict[asyncio.Queue[str], Optional[asyncio.AbstractEventLoop]] = {}

    def subscribe(self) -> asyncio.Queue[str]:
        queue: asyncio.Queue[str] = asyncio.Queue(maxsize=100)
        try:
            loop: Optional[asyncio.AbstractEventLoop] = asyncio.get_running_loop()
        except RuntimeError:
            loop = None
        self._subscribers[queue] = loop
        return queue

    def unsubscribe(self, queue: asyncio.Queue[str]) -> None:
        self._subscribers.pop(queue, None)

    def _enqueue_nowait(self, queue: asyncio.Queue[str], payload: str) -> None:
        try:
            queue.put_nowait(payload)
        except asyncio.QueueFull:
            self._subscribers.pop(queue, None)

    def publish_sync(self, event_name: str, data: Dict[str, Any]) -> None:
        """Broadcast an event safely from sync worker threads or async handlers."""
        payload = f"event: {event_name}\ndata: {json.dumps(data, default=str)}\n\n"
        for queue, loop in list(self._subscribers.items()):
            if loop is not None and not loop.is_closed():
                try:
                    running_loop = asyncio.get_running_loop()
                except RuntimeError:
                    running_loop = None

                if running_loop is loop:
                    self._enqueue_nowait(queue, payload)
                else:
                    loop.call_soon_threadsafe(self._enqueue_nowait, queue, payload)
            elif loop is None:
                self._enqueue_nowait(queue, payload)
            else:
                self._subscribers.pop(queue, None)

    async def event_stream(self, queue: asyncio.Queue[str]) -> AsyncGenerator[str, None]:
        """Yield SSE frames and periodic keepalive comments."""
        try:
            yield "event: connected\ndata: {\"status\": \"connected\"}\n\n"
            while True:
                try:
                    message = await asyncio.wait_for(queue.get(), timeout=25.0)
                    yield message
                except asyncio.TimeoutError:
                    yield ": keepalive\n\n"
        finally:
            self.unsubscribe(queue)


sse_manager = SSEManager()
