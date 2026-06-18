"""
Band message envelope and shared enums.

Payload schemas (AnomalySignalPayload, HypothesisBriefPayload, etc.) are
defined alongside their producer agents in backend/agents/ and imported here
on Day 2.
"""
from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class AutonomyLevel(str, Enum):
    AUTONOMOUS = "AUTONOMOUS"
    HUMAN_REVIEW_REQUIRED = "HUMAN_REVIEW_REQUIRED"
    HUMAN_APPROVAL_REQUIRED = "HUMAN_APPROVAL_REQUIRED"


class Severity(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class ExperimentResult(str, Enum):
    WIN = "WIN"
    NO_WIN = "NO_WIN"
    INCONCLUSIVE = "INCONCLUSIVE"
    INVALID = "INVALID"


class DecisionOutcome(str, Enum):
    GO = "GO"
    NO_GO = "NO-GO"
    HUMAN_REVIEW = "HUMAN_REVIEW"
    ARCHIVE = "ARCHIVE"


class IntegrityStatus(str, Enum):
    HEALTHY = "HEALTHY"
    WARNING = "WARNING"
    PAUSED = "PAUSED"
    STOPPED = "STOPPED"


# ── Message types ──────────────────────────────────────────────────────────────

ANOMALY_SIGNAL = "anomaly_signal"
HYPOTHESIS_BRIEF = "hypothesis_brief"
EXPERIMENT_SPEC = "experiment_spec"
INTEGRITY_STATUS = "integrity_status"
RESULTS_READOUT = "results_readout"
GO_DECISION = "go_decision"
CONTENT_PACKAGE = "content_package"
LEARNING_SIGNAL = "learning_signal"

ALL_MESSAGE_TYPES = {
    ANOMALY_SIGNAL, HYPOTHESIS_BRIEF, EXPERIMENT_SPEC, INTEGRITY_STATUS,
    RESULTS_READOUT, GO_DECISION, CONTENT_PACKAGE, LEARNING_SIGNAL,
}

# message_type → agent that handles it (drives @mention routing)
HANDLER_AGENT: dict[str, str] = {
    ANOMALY_SIGNAL: "zapmart-hypothesis",
    HYPOTHESIS_BRIEF: "zapmart-design",
    EXPERIMENT_SPEC: "zapmart-integrity",
    INTEGRITY_STATUS: "zapmart-results",
    RESULTS_READOUT: "zapmart-decision",
    GO_DECISION: "zapmart-content",
}


# ── Envelope ───────────────────────────────────────────────────────────────────

class BandMessage(BaseModel):
    agent: str
    message_type: str
    experiment_id: str
    confidence: float = Field(ge=0.0, le=1.0)
    autonomy_level: AutonomyLevel = AutonomyLevel.AUTONOMOUS
    timestamp: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    ttl_seconds: int = 3600
    reasoning_trace: str
    payload: dict[str, Any] = Field(default_factory=dict)

    @classmethod
    def create(
        cls,
        *,
        agent: str,
        message_type: str,
        experiment_id: str,
        confidence: float,
        reasoning_trace: str,
        payload: dict[str, Any],
        autonomy_level: AutonomyLevel = AutonomyLevel.AUTONOMOUS,
        ttl_seconds: int = 3600,
    ) -> BandMessage:
        return cls(
            agent=agent,
            message_type=message_type,
            experiment_id=experiment_id,
            confidence=confidence,
            autonomy_level=autonomy_level,
            reasoning_trace=reasoning_trace,
            payload=payload,
            ttl_seconds=ttl_seconds,
        )
