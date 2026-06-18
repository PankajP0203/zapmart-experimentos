"""Decision Agent — receives results_readout, publishes go_decision."""
from __future__ import annotations

import json
import logging
import sqlite3

from pipeline.client import BandAgent
from pipeline.schemas import (
    BandMessage, GO_DECISION, RESULTS_READOUT, DecisionOutcome,
)
from utils.gemini_client import call_gemini_safe
from utils.message_bus import message_bus

logger = logging.getLogger(__name__)


class DecisionAgent:
    def __init__(self, db_path: str = "zapmart.db") -> None:
        self._band = BandAgent("zapmart-decision")
        self._db_path = db_path
        self._band.register_handler(self._handle)

    def _db(self) -> sqlite3.Connection:
        return sqlite3.connect(self._db_path)

    async def start(self) -> None:
        await self._band.start()
        logger.info("DecisionAgent started")

    async def stop(self) -> None:
        await self._band.stop()

    def _exp_data(self, exp_id: str) -> dict:
        conn = self._db()
        row = conn.execute(
            "SELECT data FROM experiments WHERE experiment_id=?", (exp_id,)
        ).fetchone()
        conn.close()
        return json.loads(row[0]) if row else {}

    def _determine_outcome(self, result: str, guardrails: dict) -> str:
        if result == "INVALID":
            return DecisionOutcome.ARCHIVE
        if result in ("NO_WIN", "INCONCLUSIVE"):
            return DecisionOutcome.NO_GO
        # WIN — check guardrails for warnings
        warnings = [
            v.get("status") == "WARNING"
            for v in guardrails.values()
            if isinstance(v, dict)
        ]
        return DecisionOutcome.HUMAN_REVIEW if any(warnings) else DecisionOutcome.GO

    async def _handle(self, data: dict) -> None:
        if data.get("message_type") != RESULTS_READOUT:
            return

        exp_id = data.get("experiment_id", "")
        payload = data.get("payload", {})
        result = payload.get("result", "INCONCLUSIVE")
        guardrails = payload.get("guardrails", {})

        exp_data = self._exp_data(exp_id)
        if exp_data.get("srm_detected"):
            clean = self._exp_data(exp_id.replace("-SRM", ""))
            if clean:
                exp_data = clean

        outcome = self._determine_outcome(result, guardrails)
        is_go = outcome in (DecisionOutcome.GO, DecisionOutcome.HUMAN_REVIEW)
        rollout_plan = exp_data.get("rollout_plan", []) if is_go else []
        channels = exp_data.get("content_channels", []) if is_go else []

        reasoning = await call_gemini_safe(
            f"One sentence: justify the {outcome} decision for {exp_id} — "
            f"result={result}, guardrails={guardrails}.",
            fallback=(
                "Agent zapmart-decision processed results_readout and published "
                "go_decision based on pipeline rules."
            ),
        )

        out_payload = {
            "decision": outcome,
            "result": result,
            "human_review_required": outcome == DecisionOutcome.HUMAN_REVIEW,
            "rollout_plan": rollout_plan,
            "content_channels": channels,
            "persona": exp_data.get("persona"),
            "lift_pct": payload.get("lift_pct"),
            "guardrails": guardrails,
        }

        msg = BandMessage.create(
            agent="zapmart-decision",
            message_type=GO_DECISION,
            experiment_id=exp_id,
            confidence=0.90 if outcome == DecisionOutcome.GO else 0.60,
            reasoning_trace=reasoning,
            payload=out_payload,
        )
        await self._band.publish(msg)
        await message_bus.publish(msg.model_dump())
        self._save(exp_id, outcome, out_payload)
        logger.info("[decision] %s | exp=%s result=%s", outcome, exp_id, result)

    def _save(self, exp_id: str, outcome: str, payload: dict) -> None:
        conn = self._db()
        conn.execute(
            "INSERT OR REPLACE INTO decisions (experiment_id, outcome, payload, created_at) "
            "VALUES (?, ?, ?, CURRENT_TIMESTAMP)",
            (exp_id, outcome, json.dumps(payload)),
        )
        conn.execute(
            "UPDATE experiment_state SET status=?, current_stage='decision', "
            "updated_at=CURRENT_TIMESTAMP WHERE experiment_id=?",
            (f"DECISION_{outcome}", exp_id),
        )
        conn.commit()
        conn.close()
