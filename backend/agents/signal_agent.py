"""Signal Agent — publishes pre-defined anomaly_signal per scenario."""
from __future__ import annotations

import logging
import sqlite3

from pipeline.client import BandAgent
from pipeline.schemas import BandMessage, AutonomyLevel, ANOMALY_SIGNAL
from utils.gemini_client import call_gemini_safe
from utils.message_bus import message_bus

logger = logging.getLogger(__name__)

EXPERIMENT_IDS: dict[int, str] = {1: "EXP-001", 2: "EXP-002-SRM", 3: "EXP-003-D5"}

SCENARIO_SIGNALS: dict[int, dict] = {
    1: {
        "signal_type": "conversion_drop",
        "category": "dairy",
        "dark_store": "koramangala_01",
        "deviation_pct": -14.2,
        "duration_hours": 3.5,
        "severity": "MEDIUM",
        "confidence": 0.81,
        "revenue_impact_estimate_inr": 28400,
    },
    2: {
        "signal_type": "cart_abandonment_spike",
        "category": "high_value_baskets",
        "dark_store": "all",
        "deviation_pct": 22.0,
        "duration_hours": 2.1,
        "severity": "MEDIUM",
        "confidence": 0.76,
        "revenue_impact_estimate_inr": 41200,
    },
    3: {
        "signal_type": "reorder_gap",
        "category": "dairy_staples_cohort",
        "dark_store": "all",
        "deviation_pct": -8.0,
        "duration_hours": 4.2,
        "severity": "LOW",
        "confidence": 0.73,
        "revenue_impact_estimate_inr": 18600,
    },
}


class SignalAgent:
    def __init__(self, db_path: str = "zapmart.db") -> None:
        self._band = BandAgent("zapmart-signal")
        self._db_path = db_path
        self._baselines: dict = {}

    async def start(self) -> None:
        self._load_baselines()
        await self._band.start()
        logger.info("SignalAgent started — %d baselines loaded", len(self._baselines))

    async def stop(self) -> None:
        await self._band.stop()

    def _load_baselines(self) -> None:
        conn = sqlite3.connect(self._db_path)
        self._baselines = {
            row[0]: row[1]
            for row in conn.execute("SELECT metric, value FROM baselines").fetchall()
        }
        conn.close()

    async def trigger_scenario(self, scenario_id: int) -> dict:
        """Publish anomaly_signal for the given scenario to Band."""
        signal = SCENARIO_SIGNALS.get(scenario_id)
        if not signal:
            raise ValueError(f"Unknown scenario_id: {scenario_id}")

        confidence = signal["confidence"]
        if confidence < 0.70:
            logger.info("Signal below confidence threshold (%.2f), skipping", confidence)
            return {"skipped": True, "reason": "confidence_below_threshold"}

        reasoning = await call_gemini_safe(
            f"In one sentence, explain why a {signal['signal_type']} signal "
            f"in {signal['category']} with {confidence:.0%} confidence and "
            f"{signal['deviation_pct']}% deviation from baseline was flagged for review.",
            fallback="Agent zapmart-signal processed anomaly_signal and published anomaly_signal based on pipeline rules.",
        )

        autonomy = (
            AutonomyLevel.HUMAN_APPROVAL_REQUIRED
            if signal["severity"] == "HIGH"
            else AutonomyLevel.AUTONOMOUS
        )

        experiment_id = EXPERIMENT_IDS[scenario_id]
        msg = BandMessage.create(
            agent="zapmart-signal",
            message_type=ANOMALY_SIGNAL,
            experiment_id=experiment_id,
            confidence=confidence,
            autonomy_level=autonomy,
            reasoning_trace=reasoning,
            payload=signal,
        )

        await self._band.publish(msg)
        await message_bus.publish(msg.model_dump())
        self._save_signal(experiment_id, msg)
        logger.info("anomaly_signal published | scenario=%d exp=%s", scenario_id, experiment_id)
        return msg.model_dump()

    def _save_signal(self, experiment_id: str, msg: BandMessage) -> None:
        import json
        conn = sqlite3.connect(self._db_path)
        conn.execute(
            "INSERT INTO band_messages (experiment_id, message_type, agent, payload) VALUES (?,?,?,?)",
            (experiment_id, ANOMALY_SIGNAL, "zapmart-signal", json.dumps(msg.payload)),
        )
        conn.commit()
        conn.close()
