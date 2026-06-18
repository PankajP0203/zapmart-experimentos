"""Hypothesis Agent — receives anomaly_signal, publishes hypothesis_brief."""
from __future__ import annotations

import json
import logging
import sqlite3
import uuid
from datetime import datetime, timezone

from pipeline.client import BandAgent
from pipeline.schemas import BandMessage, AutonomyLevel, HYPOTHESIS_BRIEF
from utils.gemini_client import call_gemini_safe
from utils.message_bus import message_bus

logger = logging.getLogger(__name__)

# Deterministic intervention selection rules
_INTERVENTION: dict[str, dict[str, str]] = {
    "conversion_drop": {
        "dairy": "free_delivery_threshold_reduction",
        "grocery": "free_delivery_threshold_reduction",
    },
    "cart_abandonment_spike": {
        "high_value_baskets": "speed_messaging",
    },
}
_DEFAULT_INTERVENTION: dict[str, str] = {
    "conversion_drop": "free_delivery_threshold_reduction",
    "cart_abandonment_spike": "social_proof",
    "reorder_gap": "timed_push_notification",
    "category_demand_spike": "featured_placement",
}


class HypothesisAgent:
    def __init__(self, db_path: str = "zapmart.db") -> None:
        self._band = BandAgent("zapmart-hypothesis")
        self._db_path = db_path
        self._band.register_handler(self._handle)

    def _db(self) -> sqlite3.Connection:
        return sqlite3.connect(self._db_path)

    async def start(self) -> None:
        await self._band.start()
        logger.info("HypothesisAgent started")

    async def stop(self) -> None:
        await self._band.stop()

    def _pick_intervention(self, signal_type: str, category: str) -> str:
        return (
            _INTERVENTION.get(signal_type, {}).get(category)
            or _DEFAULT_INTERVENTION.get(signal_type, "featured_placement")
        )

    def _win_rate(self, intervention: str) -> float:
        conn = self._db()
        row = conn.execute(
            "SELECT value FROM baselines WHERE metric=?",
            (f"intervention_win_rates.{intervention}",),
        ).fetchone()
        conn.close()
        return float(row[0]) if row else 0.50

    def _has_conflict(self, segment: str) -> bool:
        conn = self._db()
        row = conn.execute(
            "SELECT 1 FROM experiment_state WHERE status='running' AND state_data LIKE ? LIMIT 1",
            (f"%{segment}%",),
        ).fetchone()
        conn.close()
        return row is not None

    async def _handle(self, data: dict) -> None:
        if data.get("message_type") != "anomaly_signal":
            return

        sig = data.get("payload", {})
        exp_id = data.get("experiment_id", "")
        signal_type = sig.get("signal_type", "")
        category = sig.get("category", "")
        confidence = float(sig.get("confidence", 0.5))

        intervention = self._pick_intervention(signal_type, category)
        win_rate = self._win_rate(intervention)
        priority = (float(sig.get("revenue_impact_estimate_inr", 0)) / 50000) * confidence * win_rate

        if self._has_conflict(category):
            logger.warning("[hypothesis] conflict detected for segment %s", category)
            return

        hypothesis = await call_gemini_safe(
            "You are an experimentation PM at a q-commerce platform.\n"
            f"Signal: {signal_type} in {category}, deviation {sig.get('deviation_pct')}%, "
            f"confidence {confidence}.\nIntervention: {intervention}, "
            f"historical win rate {win_rate:.0%}.\n"
            "Write ONE experiment hypothesis paragraph using this exact template: "
            "'We believe that [INTERVENTION] for [SEGMENT] during [CONTEXT] will [OUTCOME] "
            "because [RATIONALE]. We will know this is true if [METRIC] improves by [MDE]% "
            "within [RUNTIME] days.' Return only the paragraph, no preamble.",
            fallback=(
                f"We believe that {intervention} for {category} during elevated {signal_type} "
                f"will improve conversion because historical win rate is {win_rate:.0%}. "
                f"We will know this is true if conversion_rate improves by 10% within 7 days."
            ),
        )

        reasoning = await call_gemini_safe(
            f"In one sentence, explain why {intervention} was selected for a "
            f"{signal_type} signal in {category} with {confidence:.0%} confidence.",
            fallback=(
                f"Agent zapmart-hypothesis processed anomaly_signal and published "
                f"hypothesis_brief based on pipeline rules."
            ),
        )

        autonomy = (
            AutonomyLevel.HUMAN_APPROVAL_REQUIRED if priority > 0.90
            else AutonomyLevel.AUTONOMOUS
        )
        hyp_id = str(uuid.uuid4())
        payload = {
            "hypothesis_id": hyp_id,
            "hypothesis": hypothesis,
            "intervention": intervention,
            "target_segment": category,
            "priority_score": round(priority, 3),
            "win_rate": win_rate,
            "conflict_check": False,
            "primary_metric": "conversion_rate",
        }

        msg = BandMessage.create(
            agent="zapmart-hypothesis",
            message_type=HYPOTHESIS_BRIEF,
            experiment_id=exp_id,
            confidence=round(priority, 3),
            autonomy_level=autonomy,
            reasoning_trace=reasoning,
            payload=payload,
        )
        await self._band.publish(msg)
        await message_bus.publish(msg.model_dump())

        conn = self._db()
        conn.execute(
            "INSERT OR REPLACE INTO hypotheses "
            "(hypothesis_id, signal_type, intervention, priority_score, statement, status, created_at) "
            "VALUES (?, ?, ?, ?, ?, 'pending', ?)",
            (hyp_id, signal_type, intervention, priority, hypothesis,
             datetime.now(timezone.utc).isoformat()),
        )
        conn.execute(
            "INSERT INTO experiment_state (experiment_id, status, current_stage) VALUES (?,?,?) "
            "ON CONFLICT(experiment_id) DO UPDATE SET "
            "status='HYPOTHESIS', current_stage='hypothesis', updated_at=CURRENT_TIMESTAMP",
            (exp_id, 'HYPOTHESIS', 'hypothesis'),
        )
        conn.commit()
        conn.close()
        logger.info("[hypothesis] hypothesis_brief published | exp=%s priority=%.3f", exp_id, priority)
