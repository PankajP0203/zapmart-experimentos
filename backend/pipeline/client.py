"""Band SDK wrapper — one BandAgent per pipeline stage.

Uses AgentRuntime (not AnthropicAdapter) so no ANTHROPIC_API_KEY is needed
for message routing. Incoming messages are dispatched directly to Python handlers.
"""
from __future__ import annotations

import asyncio
import logging
from typing import Any, Awaitable, Callable

import httpx
from band import AgentRuntime, BandLink
from band.platform import PlatformEvent
from band.runtime.execution import ExecutionContext

from .schemas import BandMessage, HANDLER_AGENT
from config import get_agent_credentials, BAND_WS_URL, BAND_REST_URL, BAND_ROOM_ID
from utils.band_utils import dispatch_message

logger = logging.getLogger(__name__)


class BandAgent:
    """Wraps one Band remote agent for the ZapMart pipeline.

    publish()  → HTTP POST to Band REST API  (sending)
    start()    → AgentRuntime WebSocket      (receiving, no Claude in routing path)
    """

    def __init__(
        self,
        agent_name: str,
        *,
        ws_url: str = BAND_WS_URL,
        rest_url: str = BAND_REST_URL,
        room_id: str = BAND_ROOM_ID,
    ) -> None:
        self.agent_name = agent_name
        self.ws_url = ws_url
        self.rest_url = rest_url.rstrip("/")
        self.room_id = room_id
        self._api_key: str = ""
        self._runtime: AgentRuntime | None = None
        self._connected: bool = False
        self._handler: Callable[[dict[str, Any]], Awaitable[None]] | None = None
        self._subscribed_types: list[str] = [
            mt for mt, target in HANDLER_AGENT.items() if target == agent_name
        ]

    def register_handler(self, handler: Callable[[dict[str, Any]], Awaitable[None]]) -> None:
        """Async callback invoked when a subscribed message type arrives."""
        self._handler = handler

    @property
    def connected(self) -> bool:
        return self._connected

    async def start(self) -> None:
        if self._connected:
            return
        agent_id, api_key = get_agent_credentials(self.agent_name)
        self._api_key = api_key
        _self = self

        async def _on_execute(ctx: ExecutionContext, event: PlatformEvent) -> None:
            if event.type != "message_created" or not event.payload:
                return
            await _self._dispatch(event.payload.content)

        link = BandLink(
            agent_id=agent_id,
            api_key=api_key,
            ws_url=self.ws_url,
            rest_url=f"{self.rest_url}/",
        )
        self._runtime = AgentRuntime(link, agent_id=agent_id, on_execute=_on_execute)
        await self._runtime.start()
        self._connected = True
        logger.info(
            "[%s] connected | room=%s | subscribed=%s",
            self.agent_name, self.room_id, self._subscribed_types,
        )

    async def stop(self) -> None:
        if self._runtime:
            await self._runtime.stop()
            self._connected = False
            logger.info("[%s] disconnected", self.agent_name)

    async def publish(self, message: BandMessage, *, mention: str | None | bool = True) -> None:
        """Post a structured message to the Band room.

        mention=True (default): auto-route via HANDLER_AGENT.
        mention=None:           post with no @mention (intermediate checks, paused state).
        mention="agent-name":   override the default next agent.
        """
        next_agent = HANDLER_AGENT.get(message.message_type) if mention is True else mention
        content = (f"@{next_agent} " if next_agent else "") + message.model_dump_json()

        mentions: list[dict] = []
        if next_agent:
            next_id, _ = get_agent_credentials(next_agent)
            mentions = [{"id": next_id, "handle": next_agent}]

        body: dict = {"content": content}
        if mentions:
            body["mentions"] = mentions
        await asyncio.sleep(4)  # hold stage visible for frontend polling before next agent receives
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.post(
                f"{self.rest_url}/api/v1/agent/chats/{self.room_id}/messages",
                headers={"X-API-Key": self._api_key, "Content-Type": "application/json"},
                json={"message": body},
            )
            resp.raise_for_status()

        logger.info("[%s] published %s → %s", self.agent_name, message.message_type, next_agent or "none")

    async def _dispatch(self, raw_content: str) -> str:
        return await dispatch_message(
            raw_content, self._subscribed_types, self._handler, self.agent_name
        )
