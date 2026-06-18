import os
from dotenv import load_dotenv

load_dotenv()

# ── Signal Agent ───────────────────────────────────────────────────────────────
SIGNAL_MIN_CONFIDENCE = 0.70
SIGNAL_ANOMALY_THRESHOLD_PCT = 0.10
SIGNAL_DURATION_MIN_HOURS = 2.0

# ── Hypothesis Agent ───────────────────────────────────────────────────────────
HYPOTHESIS_MIN_CONFIDENCE = 0.75
HYPOTHESIS_HUMAN_APPROVAL_THRESHOLD = 0.90

# ── Design Agent ───────────────────────────────────────────────────────────────
DESIGN_MIN_USERS_PER_ARM = 500
DESIGN_CUPED_RHO = 0.62
DESIGN_MIN_RUNTIME_DAYS = 3
DESIGN_MAX_RUNTIME_DAYS = 28
DESIGN_HOLDOUT_PCT = 0.10

# ── Integrity Agent ────────────────────────────────────────────────────────────
INTEGRITY_SRM_ALERT_P = 0.01
INTEGRITY_SRM_AUTOPAUSE_P = 0.001
INTEGRITY_NOVELTY_WINDOW_DAYS = 3
INTEGRITY_GUARDRAIL_WARNING_PCT = 0.03
INTEGRITY_GUARDRAIL_BLOCKER_PCT = 0.05

# ── Results Agent ──────────────────────────────────────────────────────────────
RESULTS_SIGNIFICANCE_ALPHA = 0.05
RESULTS_MIN_POWER = 0.80

# ── Decision Agent ─────────────────────────────────────────────────────────────
DECISION_AUTO_GO_CONFIDENCE = 0.90
DECISION_HUMAN_REVIEW_CONFIDENCE = 0.85

# ── Band Platform ──────────────────────────────────────────────────────────────
BAND_WS_URL = os.getenv("BAND_WS_URL", "wss://app.band.ai/api/v1/socket/websocket")
BAND_REST_URL = os.getenv("BAND_REST_URL", "https://app.band.ai").rstrip("/")
BAND_ROOM_ID = os.getenv("BAND_ROOM_ID", "")

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./zapmart.db")
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")


def get_agent_credentials(agent_name: str) -> tuple[str, str]:
    """Load (agent_id, api_key) for a named Band agent from env vars.

    Naming convention: zapmart-signal → ZAPMART_SIGNAL_AGENT_ID / ZAPMART_SIGNAL_API_KEY
    """
    key = agent_name.replace("-", "_").upper()
    agent_id = os.environ.get(f"{key}_AGENT_ID", "")
    api_key = os.environ.get(f"{key}_API_KEY", "")
    if not agent_id or not api_key:
        raise EnvironmentError(
            f"Missing credentials for {agent_name}: "
            f"set {key}_AGENT_ID and {key}_API_KEY in .env"
        )
    return agent_id, api_key
