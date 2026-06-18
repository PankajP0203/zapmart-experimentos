"""Shared helpers for Band message parsing and dispatch."""
from __future__ import annotations

import json
import logging
from typing import Any, Awaitable, Callable

logger = logging.getLogger(__name__)


async def dispatch_message(
    raw_content: str,
    subscribed_types: list[str],
    handler: Callable[[dict[str, Any]], Awaitable[None]] | None,
    agent_name: str,
) -> str:
    """Parse raw Band room text and call the registered Python handler."""
    start = raw_content.find("{")
    if start == -1:
        return "skip:no-json"
    try:
        data = json.loads(raw_content[start:])
    except json.JSONDecodeError:
        return "skip:invalid-json"
    mtype = data.get("message_type", "")
    if subscribed_types and mtype not in subscribed_types:
        return f"skip:{mtype}"
    if handler:
        await handler(data)
    logger.info("[%s] dispatched %s", agent_name, mtype)
    return f"ok:{mtype}"
