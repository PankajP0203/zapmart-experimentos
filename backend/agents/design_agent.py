"""Design Agent — receives hypothesis_brief, publishes experiment_spec."""
from __future__ import annotations

import json
import logging
import math
import sqlite3

from pipeline.client import BandAgent
from pipeline.schemas import BandMessage, EXPERIMENT_SPEC, HYPOTHESIS_BRIEF
from utils.gemini_client import call_gemini_safe
from utils.message_bus import message_bus

logger = logging.getLogger(__name__)

CUPED_RHO, BASE_SIGMA, MDE, MIN_N_PER_ARM = 0.62, 0.08, 0.10, 500

# Daily eligible users per segment (from build brief)
SEGMENT_TRAFFIC: dict[str, int] = {
    "dairy": 4200,
    "high_value_baskets": 2800,
    "dairy_staples_cohort": 5100,
}

VARIANT_DESIGNS: dict[str, dict] = {
    "free_delivery_threshold_reduction": {
        "arms": 2,
        "control": "standard ₹199 free delivery threshold",
        "treatment_a": "₹99 free delivery threshold on qualifying orders",
    },
    "speed_messaging": {
        "arms": 3,
        "control": "no message at checkout",
        "treatment_a": "social proof: X people ordered today",
        "treatment_b": "speed: your order arrives in 8 minutes",
    },
    "timed_push_notification": {
        "arms": 3,
        "control": "no push notification",
        "treatment_a": "push at day 5 post-purchase",
        "treatment_b": "push at day 7 post-purchase",
    },
}

TRAFFIC_ALLOCATION: dict[int, dict] = {
    2: {"control": 0.40, "treatment_a": 0.40, "holdout": 0.10, "ramp_reserve": 0.10},
    3: {"control": 0.35, "treatment_a": 0.27, "treatment_b": 0.28, "holdout": 0.10},
}


class DesignAgent:
    def __init__(self, db_path: str = "zapmart.db") -> None:
        self._band = BandAgent("zapmart-design")
        self._db_path = db_path
        self._band.register_handler(self._handle)

    def _db(self) -> sqlite3.Connection:
        return sqlite3.connect(self._db_path)

    async def start(self) -> None:
        await self._band.start()
        logger.info("DesignAgent started")

    async def stop(self) -> None:
        await self._band.stop()

    def _compute_sample_size(self) -> tuple[int, bool]:
        variance_reduction = 1 - (CUPED_RHO ** 2)
        n = 2 * ((1.96 + 0.842) ** 2) * (BASE_SIGMA ** 2) * variance_reduction / (MDE ** 2)
        n_per_arm = math.ceil(n)
        underpowered = n_per_arm < MIN_N_PER_ARM
        return max(n_per_arm, MIN_N_PER_ARM), underpowered

    def _design_variants(self, intervention: str) -> list[dict]:
        design = VARIANT_DESIGNS.get(intervention, VARIANT_DESIGNS["free_delivery_threshold_reduction"])
        variants = [
            {"name": "control", "role": "control", "description": design["control"]},
            {"name": "treatment_a", "role": "treatment", "description": design["treatment_a"]},
        ]
        if design["arms"] == 3:
            variants.append({"name": "treatment_b", "role": "treatment", "description": design.get("treatment_b", "")})
        variants.append({"name": "holdout", "role": "holdout", "description": "unexposed holdout"})
        return variants

    def _compute_runtime(self, n_per_arm: int, segment_size: int) -> int:
        daily_eligible = max(segment_size * 0.40, 1)
        return max(3, min(math.ceil(n_per_arm / daily_eligible), 28))

    def _save_experiment(self, exp_id: str, spec: dict) -> None:
        conn = self._db()
        conn.execute(
            "INSERT INTO experiment_state (experiment_id, status, current_stage, state_data) "
            "VALUES (?,?,?,?) ON CONFLICT(experiment_id) DO UPDATE SET "
            "status='DESIGNED', current_stage='design', state_data=?, updated_at=CURRENT_TIMESTAMP",
            (exp_id, "DESIGNED", "design", json.dumps(spec), json.dumps(spec)),
        )
        conn.commit(); conn.close()

    async def _handle(self, data: dict) -> None:
        if data.get("message_type") != HYPOTHESIS_BRIEF:
            return

        payload = data.get("payload", {})
        intervention = payload.get("intervention", "free_delivery_threshold_reduction")
        category = payload.get("target_segment", "dairy")
        hypothesis_id = payload.get("hypothesis_id", "")
        exp_id = data.get("experiment_id", "")

        n_per_arm, underpowered = self._compute_sample_size()
        variants = self._design_variants(intervention)
        n_arms = VARIANT_DESIGNS.get(intervention, {}).get("arms", 2)
        traffic = TRAFFIC_ALLOCATION[n_arms]
        segment_size = SEGMENT_TRAFFIC.get(category, 3000)
        runtime_days = self._compute_runtime(n_per_arm, segment_size)

        reasoning = await call_gemini_safe(
            f"One sentence: why was a CUPED-adjusted {n_per_arm}-user-per-arm design "
            f"chosen for {intervention} targeting the {category} segment?",
            fallback=(
                "Agent zapmart-design processed hypothesis_brief and published "
                "experiment_spec based on pipeline rules."
            ),
        )

        spec_payload = {
            "experiment_id": exp_id,
            "hypothesis_id": hypothesis_id,
            "variants": variants,
            "traffic_allocation": traffic,
            "n_per_arm": n_per_arm,
            "cuped_variance_reduction_pct": 38,
            "runtime_days": runtime_days,
            "segment_size": segment_size,
            "primary_metric": "conversion_rate",
            "guardrail_metrics": ["margin_pct", "delivery_cost"],
            "early_stopping_rules": {
                "harm": "guardrail metric degrades >5% at p<0.05 → auto-stop",
                "futility": "at 50% runtime, power <20% → recommend stop",
            },
            "underpowered_flag": underpowered,
        }

        msg = BandMessage.create(
            agent="zapmart-design",
            message_type=EXPERIMENT_SPEC,
            experiment_id=exp_id,
            confidence=0.90,
            reasoning_trace=reasoning,
            payload=spec_payload,
        )
        await self._band.publish(msg)
        await message_bus.publish(msg.model_dump())
        self._save_experiment(exp_id, spec_payload)
        logger.info("[design] spec | exp=%s n=%d days=%d", exp_id, n_per_arm, runtime_days)
