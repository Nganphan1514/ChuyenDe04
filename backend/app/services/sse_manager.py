"""In-process Server-Sent Events (SSE) broadcaster for Admin live dashboard."""
import asyncio
import json
from typing import Any, AsyncGenerator, Dict, Set


class SSEManager:
    """Thread-safe / asyncio-safe pub-sub manager for SSE subscribers."""

    def __init__(self) -> None:
        self._subscribers: Set[asyncio.Queue[str]] = set()

    def subscribe(self) -> asyncio.Queue[str]:
        queue: asyncio.Queue[str] = asyncio.Queue(maxsize=100)
        self._subscribers.add(queue)
        return queue

    def unsubscribe(self, queue: asyncio.Queue[str]) -> None:
        self._subscribers.discard(queue)

    def publish_sync(self, event_name: str, data: Dict[str, Any]) -> None:
        """Broadcast an event from sync or async context without blocking."""
        payload = f"event: {event_name}\ndata: {json.dumps(data, default=str)}\n\n"
        dead = []
        for queue in list(self._subscribers):
            try:
                queue.put_nowait(payload)
            except asyncio.QueueFull:
                dead.append(queue)
        for q in dead:
            self._subscribers.discard(q)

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
