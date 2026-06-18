"""Results Agent — receives integrity_status (final), publishes results_readout."""
from __future__ import annotations

import json
import logging
import sqlite3

from pipeline.client import BandAgent
from pipeline.schemas import BandMessage, RESULTS_READOUT, INTEGRITY_STATUS
from utils.gemini_client import call_gemini_safe
from utils.message_bus import message_bus

logger = logging.getLogger(__name__)


class ResultsAgent:
    def __init__(self, db_path: str = "zapmart.db") -> None:
        self._band = BandAgent("zapmart-results")
        self._db_path = db_path
        self._band.register_handler(self._handle)

    def _db(self) -> sqlite3.Connection:
        return sqlite3.connect(self._db_path)

    async def start(self) -> None:
        await self._band.start()
        logger.info("ResultsAgent started")

    async def stop(self) -> None:
        await self._band.stop()

    def _exp_data(self, exp_id: str) -> dict:
        conn = self._db()
        row = conn.execute(
            "SELECT data FROM experiments WHERE experiment_id=?", (exp_id,)
        ).fetchone()
        conn.close()
        return json.loads(row[0]) if row else {}

    async def _handle(self, data: dict) -> None:
        if data.get("message_type") != INTEGRITY_STATUS:
            return

        exp_id = data.get("experiment_id", "")
        exp_data = self._exp_data(exp_id)

        # SRM experiments: pivot to post-fix sibling for results
        srm_note = None
        if exp_data.get("srm_detected"):
            clean_id = exp_id.replace("-SRM", "")
            clean_data = self._exp_data(clean_id)
            if clean_data:
                srm_note = (
                    f"Original run {exp_id} invalidated by SRM; "
                    f"results sourced from {clean_id} after bucketing fix."
                )
                exp_data = clean_data

        result = exp_data.get("result", "INCONCLUSIVE")
        payload = {
            "result": result,
            "lift_pct": exp_data.get("lift_pct"),
            "absolute_lift": exp_data.get("absolute_lift"),
            "p_value": exp_data.get("p_value"),
            "ci_95": exp_data.get("ci_95"),
            "power": exp_data.get("power"),
            "cohens_d": exp_data.get("cohens_d"),
            "guardrails": exp_data.get("guardrails", {}),
            "sample_size_per_arm": exp_data.get("sample_size_per_arm"),
            "runtime_days": exp_data.get("runtime_days"),
            "arms": exp_data.get("arms", []),
            "intervention": exp_data.get("intervention"),
            "srm_note": srm_note,
        }

        reasoning = await call_gemini_safe(
            f"One sentence: summarize results for experiment {exp_id} — "
            f"result={result}, lift={exp_data.get('lift_pct')}%, "
            f"p={exp_data.get('p_value')}, guardrails={exp_data.get('guardrails')}.",
            fallback=(
                "Agent zapmart-results processed integrity_status and published "
                "results_readout based on pipeline rules."
            ),
        )

        msg = BandMessage.create(
            agent="zapmart-results",
            message_type=RESULTS_READOUT,
            experiment_id=exp_id,
            confidence=float(exp_data.get("power", 0.80)),
            reasoning_trace=reasoning,
            payload=payload,
        )
        self._save(exp_id, result, payload)
        await self._band.publish(msg)
        await message_bus.publish(msg.model_dump())
        logger.info("[results] %s | exp=%s lift=%s%%", result, exp_id, exp_data.get("lift_pct"))

    def _save(self, exp_id: str, result: str, payload: dict) -> None:
        conn = self._db()
        conn.execute(
            "INSERT OR REPLACE INTO experiment_results (experiment_id, result, payload, created_at) "
            "VALUES (?, ?, ?, CURRENT_TIMESTAMP)",
            (exp_id, result, json.dumps(payload)),
        )
        conn.execute(
            "UPDATE experiment_state SET status=?, current_stage='results', updated_at=CURRENT_TIMESTAMP "
            "WHERE experiment_id=?",
            (f"RESULTS_{result}", exp_id),
        )
        conn.commit()
        conn.close()
