"""In-process async message bus — feeds SSE stream and test subscribers."""
from __future__ import annotations

import asyncio
from typing import Any


class MessageBus:
    def __init__(self) -> None:
        self._queues: list[asyncio.Queue] = []

    def subscribe(self) -> asyncio.Queue:
        q: asyncio.Queue = asyncio.Queue()
        self._queues.append(q)
        return q

    def unsubscribe(self, q: asyncio.Queue) -> None:
        try:
            self._queues.remove(q)
        except ValueError:
            pass

    async def publish(self, message: dict[str, Any]) -> None:
        for q in self._queues:
            await q.put(message)


# Module-level singleton — import this everywhere
message_bus = MessageBus()
