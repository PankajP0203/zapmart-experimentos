"""Content Agent — receives go_decision, publishes content_package + learning_signal."""
from __future__ import annotations

import json
import logging
import sqlite3
from datetime import datetime, timezone

from pipeline.client import BandAgent
from pipeline.schemas import BandMessage, CONTENT_PACKAGE, LEARNING_SIGNAL, GO_DECISION
from utils.gemini_client import call_gemini_safe
from utils.message_bus import message_bus

logger = logging.getLogger(__name__)

_COPY_FALLBACKS = {
    "push_notification": "Your exclusive ZapMart offer is ready — grab it now!",
    "homepage_banner": "Limited time: enjoy savings on your next order.",
    "cart_banner": "Complete your order and unlock this exclusive deal.",
}


class ContentAgent:
    def __init__(self, db_path: str = "zapmart.db") -> None:
        self._band = BandAgent("zapmart-content")
        self._db_path = db_path
        self._band.register_handler(self._handle)

    def _db(self) -> sqlite3.Connection:
        return sqlite3.connect(self._db_path)

    async def start(self) -> None:
        await self._band.start()
        logger.info("ContentAgent started")

    async def stop(self) -> None:
        await self._band.stop()

    def _get_persona(self, persona_id: str) -> dict:
        if not persona_id:
            return {}
        conn = self._db()
        row = conn.execute(
            "SELECT data FROM personas WHERE id=? OR name=?", (persona_id, persona_id)
        ).fetchone()
        conn.close()
        return json.loads(row[0]) if row else {}

    def _exp_data(self, exp_id: str) -> dict:
        conn = self._db()
        row = conn.execute(
            "SELECT data FROM experiments WHERE experiment_id=?", (exp_id,)
        ).fetchone()
        conn.close()
        return json.loads(row[0]) if row else {}

    async def _handle(self, data: dict) -> None:
        if data.get("message_type") != GO_DECISION:
            return

        exp_id = data.get("experiment_id", "")
        payload = data.get("payload", {})
        decision = payload.get("decision", "NO-GO")
        lift_pct = payload.get("lift_pct")
        channels = payload.get("content_channels", [])
        persona_id = payload.get("persona", "")
        rollout_plan = payload.get("rollout_plan", [])

        exp_data = self._exp_data(exp_id)
        if exp_data.get("srm_detected"):
            clean = self._exp_data(exp_id.replace("-SRM", ""))
            if clean:
                exp_data = clean

        intervention = exp_data.get("intervention", "")
        persona = self._get_persona(persona_id)
        persona_name = persona.get("name", persona_id) if persona else persona_id

        content: dict = {}
        if decision == "GO" and channels:
            raw = await call_gemini_safe(
                f"Generate short marketing copy for ZapMart targeting {persona_name}. "
                f"Intervention: {intervention}. Lift: +{lift_pct}%. "
                f"Return JSON with only these keys (whichever apply): "
                f"push_notification (max 80 chars), homepage_banner (max 120 chars), "
                f"cart_banner (max 120 chars). Only include keys for: {channels}.",
                fallback=json.dumps({ch: _COPY_FALLBACKS.get(ch, "Check out ZapMart!") for ch in channels}),
                json_mode=True,
            )
            content = raw if isinstance(raw, dict) else {ch: _COPY_FALLBACKS.get(ch, "") for ch in channels}

        learnings_raw = await call_gemini_safe(
            f"List 2-3 concise learnings from experiment {exp_id}: "
            f"intervention={intervention}, decision={decision}, lift={lift_pct}%. "
            f"Return a JSON array of short strings.",
            fallback=json.dumps([
                f"{intervention} in {exp_data.get('category', 'target segment')}: "
                f"decision={decision}, lift={lift_pct}%.",
                "Experiment pipeline completed end-to-end autonomously via Band.",
            ]),
            json_mode=True,
        )
        learnings = learnings_raw if isinstance(learnings_raw, list) else [str(learnings_raw)]

        cp_payload = {
            "decision": decision,
            "channels": channels,
            "content": content,
            "rollout_plan": rollout_plan,
            "generated_at": datetime.now(timezone.utc).isoformat(),
        }
        ls_payload = {
            "experiment_id": exp_id,
            "signal_type": exp_data.get("signal_type"),
            "intervention": intervention,
            "result": payload.get("result"),
            "lift_pct": lift_pct,
            "key_learnings": learnings,
            "persona": persona_id,
        }

        cp_msg = BandMessage.create(
            agent="zapmart-content",
            message_type=CONTENT_PACKAGE,
            experiment_id=exp_id,
            confidence=0.95 if decision == "GO" else 0.70,
            reasoning_trace=(
                f"Agent zapmart-content processed go_decision and published "
                f"content_package based on pipeline rules."
            ),
            payload=cp_payload,
        )
        ls_msg = BandMessage.create(
            agent="zapmart-content",
            message_type=LEARNING_SIGNAL,
            experiment_id=exp_id,
            confidence=0.90,
            reasoning_trace=(
                f"Agent zapmart-content processed go_decision and published "
                f"learning_signal based on pipeline rules."
            ),
            payload=ls_payload,
        )

        await message_bus.publish(cp_msg.model_dump())
        await message_bus.publish(ls_msg.model_dump())
        self._save(exp_id, decision, cp_payload, ls_payload)
        logger.info("[content] %s | exp=%s channels=%s", decision, exp_id, channels)

    def _save(self, exp_id: str, decision: str, cp: dict, ls: dict) -> None:
        conn = self._db()
        conn.execute(
            "INSERT OR REPLACE INTO content_packages (experiment_id, decision, payload, created_at) "
            "VALUES (?, ?, ?, CURRENT_TIMESTAMP)",
            (exp_id, decision, json.dumps(cp)),
        )
        conn.execute(
            "INSERT OR REPLACE INTO learning_signals (experiment_id, payload, created_at) "
            "VALUES (?, ?, CURRENT_TIMESTAMP)",
            (exp_id, json.dumps(ls)),
        )
        conn.execute(
            "UPDATE experiment_state SET status='COMPLETE', current_stage='content', "
            "updated_at=CURRENT_TIMESTAMP WHERE experiment_id=?",
            (exp_id,),
        )
        conn.commit()
        conn.close()
