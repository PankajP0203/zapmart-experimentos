# CLAUDE.md — ZapMart ExperimentOS

Hackathon: Band of Agents | Deadline: 2026-06-19 | Solo build

---

## What this project is

An autonomous multi-agent pipeline for q-commerce A/B experimentation. 7 agents coordinate through Band's shared room to run the full lifecycle from anomaly detection to promotional content generation. All inter-agent communication goes through Band only — agents never import each other.

---

## Running

```bash
# First-time setup
cd ~/zapmart-experimentos/backend
cp ../.env.example ../.env      # then fill in all keys
pip install -r requirements.txt
python -m data.seed              # creates zapmart.db and seeds data

# Start API
env $(grep -v '^#' ../.env.example | xargs) uvicorn main:app --reload --port 8001

# Run Day 2 integration test (all 3 scenarios)
env $(grep -v '^#' ../.env.example | xargs) python test_day2.py
```

---

## Architecture

### Tech stack
- **Band SDK** (`band-sdk[anthropic]`) — WebSocket pub/sub, agent identity
- **Gemini 2.5 Flash Lite** — hypothesis generation, reasoning traces, content copy
- **FastAPI** — REST API + SSE stream for frontend
- **SQLite** (`zapmart.db`) — personas, baselines, experiments, band_messages, hypotheses
- **Python 3.12**

### Agent pipeline (all in `backend/agents/`)

```
SignalAgent → HypothesisAgent → DesignAgent → IntegrityAgent
    → ResultsAgent → DecisionAgent → ContentAgent
```

Each agent is an independent class. Each holds its own `BandAgent` (from `pipeline/client.py`). No agent imports another agent.

### Key architectural decision: `AgentRuntime` not `AnthropicAdapter`

We use `AgentRuntime` with a direct `on_execute` Python handler — NOT `AnthropicAdapter`. This means:
- No `ANTHROPIC_API_KEY` needed for message routing
- Band messages are dispatched directly to Python handler, zero LLM latency in the routing path
- Gemini is only called for content generation (hypothesis, reasoning trace, copy)

### Message flow

1. `BandAgent.publish()` → HTTP POST to `POST /api/v1/agent/chats/{room_id}/messages` with `X-API-Key` header
2. Band delivers to the mentioned agent via WebSocket
3. `AgentRuntime._on_execute()` fires, extracts `event.payload.content`
4. `dispatch_message()` in `utils/band_utils.py` finds the first `{` in content, parses JSON
5. Registered Python handler is called with the parsed envelope dict

---

## File map

```
backend/
├── main.py                  # FastAPI app, lifespan instantiates agents (no Band connect on startup)
├── config.py                # All constants + get_agent_credentials()
├── agents/
│   ├── signal_agent.py      # Publishes anomaly_signal per scenario (Day 2 ✓)
│   ├── hypothesis_agent.py  # Receives anomaly_signal, publishes hypothesis_brief (Day 2 ✓)
│   ├── design_agent.py      # Day 3
│   ├── integrity_agent.py   # Day 3
│   ├── results_agent.py     # Day 4
│   ├── decision_agent.py    # Day 4
│   └── content_agent.py     # Day 4
├── pipeline/
│   ├── client.py            # BandAgent — lazy connect, idempotent start(), 4s sleep before every publish (stage visibility)
│   └── schemas.py           # BandMessage envelope, enums, HANDLER_AGENT routing map
├── data/
│   ├── seed.py              # Creates tables, seeds personas/baselines/experiments
│   ├── personas.json        # 3 personas: priya, rahul, new_user
│   ├── baselines.json       # Platform metrics + intervention win rates
│   └── experiments.json     # Pre-computed results for EXP-001, 002-SRM, 002, 003-D5, 003-D7
├── stats/
│   └── engine.py            # Day 4: t-test, CUPED, SRM detection (scipy)
└── utils/
    ├── band_utils.py        # dispatch_message() — parses JSON from raw Band content
    ├── gemini_client.py     # call_gemini(prompt, system_instruction, json_mode)
    └── message_bus.py      # Async SSE bus — message_bus singleton
```

---

## Band integration details

### Credentials (all in `.env`)
```
BAND_WS_URL=wss://app.band.ai/api/v1/socket/websocket
BAND_REST_URL=https://app.band.ai
BAND_ROOM_ID=8a97785d-cec8-4ca0-ae5c-21a1656cc610

ZAPMART_SIGNAL_AGENT_ID=...       ZAPMART_SIGNAL_API_KEY=...
ZAPMART_HYPOTHESIS_AGENT_ID=...   ZAPMART_HYPOTHESIS_API_KEY=...
ZAPMART_DESIGN_AGENT_ID=...       ZAPMART_DESIGN_API_KEY=...
ZAPMART_INTEGRITY_AGENT_ID=...    ZAPMART_INTEGRITY_API_KEY=...
ZAPMART_RESULTS_AGENT_ID=...      ZAPMART_RESULTS_API_KEY=...
ZAPMART_DECISION_AGENT_ID=...     ZAPMART_DECISION_API_KEY=...
ZAPMART_CONTENT_AGENT_ID=...      ZAPMART_CONTENT_API_KEY=...
```

### REST publish endpoint
```
POST /api/v1/agent/chats/{chat_id}/messages
Header: X-API-Key: {agent_api_key}
Body: {"message": {"content": "@next-agent {...json...}", "mentions": [{"id": "uuid", "handle": "name"}]}}
```

### HANDLER_AGENT routing (in `pipeline/schemas.py`)
```python
anomaly_signal    → zapmart-hypothesis
hypothesis_brief  → zapmart-design
experiment_spec   → zapmart-integrity
integrity_status  → zapmart-results
results_readout   → zapmart-decision
go_decision       → zapmart-content
```

`learning_signal` and `content_package` are terminal — no next agent.

---

## SQLite schema

```sql
personas (id, name, data JSON)
baselines (metric, value)           -- includes intervention_win_rates.{name} keys
experiments (experiment_id, scenario, name, data JSON)
experiment_state (experiment_id, scenario_id, status, current_stage, state_data JSON)
band_messages (id, experiment_id, message_type, agent, payload JSON, created_at)
hypotheses (hypothesis_id, signal_type, intervention, priority_score, statement, status, created_at)
```

---

## 3 Demo scenarios

| # | Name | Signal | Key moment |
|---|---|---|---|
| 1 | Tuesday Dairy Drop | `conversion_drop` dairy -14.2% | Full auto pipeline, WIN +19.3%, delivery cost WARNING |
| 2 | Cart Abandonment Mystery | `cart_abandonment_spike` +22% | SRM auto-pause → human resume → WIN +12.1% |
| 3 | Reorder Gap | `reorder_gap` -8% loyal cohort | 2-arm: Day5 WIN, Day7 NO-WIN, learning signal |

Experiment results are **pre-computed** in `data/experiments.json`. Agents load from SQLite — no live stat computation during demo.

---

## Constraints (enforce across all agent files)

- Each agent file ≤ 200 lines (hard limit from build brief)
- Ask before writing > 150 lines in any single file
- No direct imports between agent files — Band only
- LLM calls (Gemini) only for: hypothesis statement, results readout, content copy, reasoning_trace
- All experiment results loaded from `experiments.json`, not computed live
- Scenario state must reset cleanly between demo runs

---

## Band connection lifecycle

Agents are **not** connected to Band on server startup. Connection is lazy:

1. First `POST /api/scenario/{id}/trigger` call connects all 7 agents with **2-second stagger** (downstream listeners first: hypothesis → design → integrity → results → decision → content → signal) to avoid rate-limit burst.
2. `BandAgent.start()` is idempotent — subsequent trigger calls skip reconnection instantly.
3. `BandAgent.connected` property reflects live state; `GET /api/band/status` exposes it.
4. `GET /health` always responds immediately regardless of Band state.

---

## API routes

```
GET  /health
POST /api/scenario/{scenario_id}/trigger    # 1, 2, or 3 — lazy-connects agents, pre-stamps stage='signal'
POST /api/reset                             # clears all transient tables; returns {"status":"reset"}
GET  /api/band/status                       # per-agent connected: true/false
GET  /api/band/messages                     # SSE stream → frontend trace panel
GET  /api/signals                           # signals fired this session
GET  /api/experiments                       # Day 3+
GET  /api/experiments/{id}
POST /api/experiments/{id}/human-action     # approve / override / pause / stop
GET  /api/content/{experiment_id}           # Day 4+
GET  /api/learning-feed                     # Day 4+
```

---

## Frontend (Day 5)

Single-file React app at `frontend/index.html`. No build step — compiled once with Node Babel, served by FastAPI `StaticFiles`.

```
frontend/
├── index.html               # Shell: loads local React + compiled app.js + Tailwind CDN
└── static/
    ├── react.min.js         # React 18 UMD (local, ~11KB)
    ├── react-dom.min.js     # ReactDOM 18 UMD (local, ~132KB)
    ├── app.jsx              # JSX source — EDIT THIS, then recompile
    └── app.js               # Compiled output — DO NOT edit directly
```

**To edit the frontend:** edit `static/app.jsx`, then recompile:
```bash
cd ~/zapmart-experimentos/frontend
./node_modules/.bin/babel static/app.jsx --presets @babel/preset-react,@babel/preset-env -o static/app.js
```

**Key frontend decisions:**
- Babel standalone removed (was silently failing in browser) — JSX pre-compiled instead
- React/ReactDOM served locally, not from CDN — guaranteed to load
- Tailwind CDN kept (CSS-only, not affected by Babel issue)
- Pipeline-status polled every **2s** (tighter than agent 4s stage window)
- `↺ Reset` button in header: POST /api/reset → window.location.reload()

**Kanban layout:** 7 equal-width columns (`flex-1 min-w-0`), no horizontal scroll, cards `w-full p-2`.

---

## Stage visibility (pipeline timing)

`BandAgent.publish()` sleeps **4 seconds** before sending each Band message. This ensures every pipeline stage is visible in SQLite long enough for the 2s frontend poll to catch it.

`POST /api/scenario/{id}/trigger` pre-writes `current_stage='signal'` to `experiment_state` before the signal fires — card appears in SIGNAL column immediately on click.

Total pipeline duration per scenario: ~28s (7 stages × 4s each).

**Tables cleared by `/api/reset`:** `experiment_state`, `band_messages`, `integrity_checks`, `human_actions`, `hypotheses`, `experiment_results`, `decisions`, `content_packages`, `learning_signals`. Static tables (`personas`, `baselines`, `experiments`) are preserved.

---

## Day completion status

- [x] Day 1 — Band pub/sub, seed data, pipeline scaffold
- [x] Day 2 — SignalAgent, HypothesisAgent, SSE bus, 3 scenarios verified
- [x] Day 3 — DesignAgent + IntegrityAgent; all 3 scenarios 3/3; Gemini fallback stubs added
- [x] Day 4 — ResultsAgent, DecisionAgent, ContentAgent; 3/3 full pipeline; /api/content + /api/learning-feed routes live
- [x] Day 5 — React frontend: 3-panel dashboard, kanban, SSE trace, human actions, reset button
- [ ] Day 6 — Deploy Railway (backend) + Vercel (frontend)
- [ ] Day 7 — Polish, demo video, submission
