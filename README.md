# ⚡ ZapMart ExperimentOS

> Autonomous multi-agent A/B experimentation and promotional intelligence pipeline for q-commerce. Built for the **Band of Agents Hackathon 2026**.

**🔴 [Live Demo](https://zapmart-experimentos-production.up.railway.app/)** &nbsp;|&nbsp; **Track 1: Internal Enterprise Workflows**

---

## The Problem

Q-commerce platforms like Blinkit and Zepto run A/B experiments with 7 manual steps between signal and content:

- A conversion drop fires at 9 AM. The PM sees it Thursday. 2 days of revenue lost.
- A winning variant sits in a dashboard for 5–10 business days waiting for a PM brief, a designer, and a campaign manager.
- Swiggy XP automates metric computation — but hypothesis generation, go/no-go decisions, and content briefing are still done by humans.

**ExperimentOS automates all of it.**

---

## The Solution

7 specialized Band agents coordinate through a shared context layer — from real-time signal detection to deployed promotional content, with zero manual handoffs.

```
Signal → Hypothesis → Design → Integrity → Results → Decision → Content
```

Every stage is an agent. Every handoff goes through Band. Every decision is explained in the trace panel.

---

## Agent Architecture

| # | Agent | Role |
|---|---|---|
| 1 | **Signal Agent** | Monitors q-commerce metrics. Fires structured anomaly signals when deviation exceeds confidence threshold. |
| 2 | **Hypothesis Agent** | Reads signal, selects intervention via historical win rates, generates experiment hypothesis via Gemini AI. |
| 3 | **Design Agent** | Produces CUPED-adjusted sample size, variant designs, traffic allocation, and early stopping rules. |
| 4 | **Integrity Agent** | Monitors for SRM via chi-square detection. Enforces novelty window. Auto-pauses invalid experiments. |
| 5 | **Results Agent** | Computes statistical significance, effect sizes, guardrail assessments, and plain-language readouts. |
| 6 | **Decision Agent** | Makes go/no-go recommendations with graduated rollout plans. Publishes learning signals. |
| 7 | **Content Agent** | Generates push copy, homepage banners, and cart banners from winning results. No human brief needed. |

**Band is not a wrapper here — it is the nervous system.** All 7 agents publish structured context to Band and subscribe to what they need. The Integrity Agent can pause an experiment mid-flight and every downstream agent responds immediately.

---

## Three Demo Scenarios

### 🟢 Scenario 1 — Tuesday Dairy Drop
**Signal:** Dairy conversion -14.2% · Koramangala dark store · Confidence 0.81

Full pipeline runs autonomously → Free delivery threshold reduction wins at **+19.3% lift** (p=0.032) → Push notification + homepage banner generated automatically.

### 🟠 Scenario 2 — Cart Abandonment Mystery
**Signal:** Cart abandonment +22% · High-value baskets (>₹500) · Confidence 0.76

Integrity Agent detects **SRM at p=0.0003** → Experiment AUTO-PAUSED → Bucketing error diagnosed → Human resume → Speed messaging wins at **+12.1% lift**.

### 🔵 Scenario 3 — Reorder Gap
**Signal:** Weekly reorder rate -8% · Loyal dairy cohort · Confidence 0.73

Two-arm experiment → Day 5 push notification **wins at +11.4%** · Day 7 is not significant (p=0.41) → Correct outcomes, learning signals published for both arms.

---

## Intelligence Design

### Algorithms
- **Temporal Pattern Mining** — Consumption velocity → reorder prediction per SKU
- **Basket Affinity (Lift Score)** — Co-purchase pairs, lift > 1.5 threshold
- **CUPED Variance Reduction** — ρ=0.62, 30–50% smaller sample size required
- **SRM Detection (χ²)** — Auto-pause at p < 0.001
- **Sequential Testing (mSPRT)** — Always-valid p-values under continuous monitoring
- **Propensity Scoring** — Per-persona: discount / free delivery / social proof

### Guardrails
- **G1** Experiment Pollution — No user in 2 experiments on same metric simultaneously
- **G2** Margin Protection — Guardrail degradation > 5% triggers automatic no-go
- **G3** Novelty Window — No stopping decisions permitted in Days 1–3
- **G4** Discount Last Resort — Free delivery → social proof → discount, in that order
- **G5** Content Alignment — Copy targeting must match experiment segment exactly
- **G6** Human Escalation — HIGH severity always notifies human regardless of autonomy level

---

## Tech Stack

| Layer | Technology |
|---|---|
| Agent coordination | Band SDK (Remote Agents via WebSocket) |
| LLM | Gemini 2.5 Flash Lite |
| Backend | Python 3.11 + FastAPI |
| Frontend | React + Tailwind CSS (CDN, no build step) |
| Database | SQLite (simulated data) |
| Statistics | scipy (chi-square, t-test) |
| Deployment | Railway (single service, backend + frontend) |

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                  BAND SHARED CONTEXT                    │
│                                                         │
│  Signal Agent publishes anomaly_signal                  │
│       ↓                                                 │
│  Hypothesis Agent → publishes hypothesis_brief          │
│       ↓                                                 │
│  Design Agent → publishes experiment_spec               │
│       ↓                                                 │
│  Integrity Agent → monitors → publishes integrity_status│
│       ↓                                                 │
│  Results Agent → publishes results_readout              │
│       ↓                                                 │
│  Decision Agent → publishes go_decision                 │
│       ↓                                                 │
│  Content Agent → publishes content_package              │
│       ↓                                                 │
│  Learning signal → closes the feedback loop             │
└─────────────────────────────────────────────────────────┘
```

**Key architectural decision:** AgentRuntime with direct Python handlers — not AnthropicAdapter. Band's SDK defaulted to LLM-based message routing. We bypassed it with deterministic Python dispatch, making routing instantaneous and free.

---

## Running Locally

### Prerequisites
- Python 3.11+
- Node.js (for frontend serving via FastAPI StaticFiles)
- Band account with 7 Remote Agents registered
- Gemini API key

### Setup

```bash
git clone https://github.com/PankajP0203/zapmart-experimentos
cd zapmart-experimentos

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Fill in all Band agent credentials + Gemini API key

# Seed database
cd backend
python data/seed.py

# Start server
uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

Open `http://localhost:8001`

### Running the Demo
1. Click **Reset** for a clean state
2. Click **Scenario 1: Dairy Drop** — watch all 7 kanban columns fill in sequence
3. Click **Reset** → **Scenario 2: Cart Abandonment** — watch SRM auto-pause, click Resume
4. Click **Reset** → **Scenario 3: Reorder Gap** — watch two-arm outcomes differ

**Note:** First scenario trigger connects all 7 Band agents (~12 seconds). Subsequent triggers are instant.

### Environment Variables

```env
GEMINI_API_KEY=your_gemini_api_key_here
BAND_ROOM_ID=your_band_room_id_here
BAND_WS_URL=your_band_ws_url_here
BAND_REST_URL=your_band_rest_url_here

BAND_SIGNAL_AGENT_ID=your_agent_id_here
BAND_SIGNAL_API_KEY=your_api_key_here

BAND_HYPOTHESIS_AGENT_ID=your_agent_id_here
BAND_HYPOTHESIS_API_KEY=your_api_key_here

BAND_DESIGN_AGENT_ID=your_agent_id_here
BAND_DESIGN_API_KEY=your_api_key_here

BAND_INTEGRITY_AGENT_ID=your_agent_id_here
BAND_INTEGRITY_API_KEY=your_api_key_here

BAND_RESULTS_AGENT_ID=your_agent_id_here
BAND_RESULTS_API_KEY=your_api_key_here

BAND_DECISION_AGENT_ID=your_agent_id_here
BAND_DECISION_API_KEY=your_api_key_here

BAND_CONTENT_AGENT_ID=your_agent_id_here
BAND_CONTENT_API_KEY=your_api_key_here
```

---

## vs. The Industry

| Capability | Swiggy XP | Blinkit / Zepto | ExperimentOS |
|---|---|---|---|
| Traffic splitting | ✓ Manual setup | Unknown | ✓ Automated |
| Sample size calculation | ✓ Automated | Manual | ✓ CUPED-adjusted |
| SRM detection | Unknown | Unknown | ✓ Chi-square, auto-pause |
| Hypothesis from signals | ✗ Manual | ✗ Manual | ✓ Agent-triggered |
| Promotional content auto | ✗ Manual | ✗ Manual | ✓ Agent-generated |
| Multi-agent coordination | ✗ Monolithic | ✗ Monolithic | ✓ Band-native |
| Explainability / trace | ✗ Black box | ✗ Black box | ✓ Full reasoning trace |
| Full signal→content loop | ✗ Open | ✗ Open | ✓ First to close it |

---

## Business Impact (If Production)

| Metric | Before | After |
|---|---|---|
| Experiment throughput | 40/month (PM ceiling) | Unlimited |
| Signal → live experiment | 48–72 hours | < 2 hours |
| Result → live content | 5–10 business days | < 30 minutes |
| SRM detection coverage | Inconsistent | 100% automated |

---

## Origin Story

> I ran 40 experiments/month manually at Snapdeal — reducing reporting latency 25% and decision turnaround 40% through operational discipline. ExperimentOS automates everything I did manually.

Built solo in 7 days for the Band of Agents Hackathon 2026.

---

## Built By

**Pankaj Panwar** — Senior Product Manager

---

*Band of Agents Hackathon 2026 · Track 1: Internal Enterprise Workflows*
