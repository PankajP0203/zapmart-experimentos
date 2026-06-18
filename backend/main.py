"""ZapMart ExperimentOS — FastAPI entry point."""
from __future__ import annotations

import asyncio
import json
import sqlite3
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from data.seed import seed_all
from agents.signal_agent import SignalAgent
from agents.hypothesis_agent import HypothesisAgent
from agents.design_agent import DesignAgent
from agents.integrity_agent import IntegrityAgent
from agents.results_agent import ResultsAgent
from agents.decision_agent import DecisionAgent
from agents.content_agent import ContentAgent
from utils.message_bus import message_bus
from config import FRONTEND_URL

_signal_agent: SignalAgent | None = None
_hypothesis_agent: HypothesisAgent | None = None
_design_agent: DesignAgent | None = None
_integrity_agent: IntegrityAgent | None = None
_results_agent: ResultsAgent | None = None
_decision_agent: DecisionAgent | None = None
_content_agent: ContentAgent | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    seed_all()
    global _signal_agent, _hypothesis_agent, _design_agent, _integrity_agent
    global _results_agent, _decision_agent, _content_agent
    _signal_agent = SignalAgent()
    _hypothesis_agent = HypothesisAgent()
    _design_agent = DesignAgent()
    _integrity_agent = IntegrityAgent()
    _results_agent = ResultsAgent()
    _decision_agent = DecisionAgent()
    _content_agent = ContentAgent()
    yield
    for agent in [
        _signal_agent, _hypothesis_agent, _design_agent, _integrity_agent,
        _results_agent, _decision_agent, _content_agent,
    ]:
        if agent:
            await agent.stop()


app = FastAPI(title="ZapMart ExperimentOS", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "zapmart-experimentos"}


async def _connect_agents_if_needed() -> None:
    """Connect all agents on first trigger, staggered 2s apart to avoid rate-limit burst.

    Downstream listeners connect first so they are ready when SignalAgent publishes.
    Subsequent calls are instant because BandAgent.start() is idempotent.
    """
    downstream_first = [
        _hypothesis_agent, _design_agent, _integrity_agent,
        _results_agent, _decision_agent, _content_agent, _signal_agent,
    ]
    for agent in downstream_first:
        if agent and not agent._band.connected:
            await agent.start()
            await asyncio.sleep(2)


_SCENARIO_EXPERIMENT: dict[int, str] = {1: "EXP-001", 2: "EXP-002-SRM", 3: "EXP-003-D5"}


@app.post("/api/scenario/{scenario_id}/trigger")
async def trigger_scenario(scenario_id: int):
    if _signal_agent is None:
        raise HTTPException(status_code=503, detail="Agents not initialized")
    await _connect_agents_if_needed()
    # Pre-stamp stage so the card appears in SIGNAL column before Band async kicks in
    exp_id = _SCENARIO_EXPERIMENT.get(scenario_id)
    if exp_id:
        conn = sqlite3.connect("zapmart.db")
        conn.execute(
            "INSERT INTO experiment_state (experiment_id, status, current_stage) VALUES (?,?,?) "
            "ON CONFLICT(experiment_id) DO UPDATE SET "
            "status='RUNNING', current_stage='signal', updated_at=CURRENT_TIMESTAMP",
            (exp_id, "RUNNING", "signal"),
        )
        conn.commit()
        conn.close()
    result = await _signal_agent.trigger_scenario(scenario_id)
    return {"status": "triggered", "scenario_id": scenario_id, "signal": result}


@app.get("/api/band/status")
async def band_status():
    agents = {
        "signal": _signal_agent,
        "hypothesis": _hypothesis_agent,
        "design": _design_agent,
        "integrity": _integrity_agent,
        "results": _results_agent,
        "decision": _decision_agent,
        "content": _content_agent,
    }
    return {
        name: {"connected": bool(agent and agent._band.connected)}
        for name, agent in agents.items()
    }


@app.get("/api/band/messages")
async def band_messages(request: Request):
    async def stream():
        q = message_bus.subscribe()
        try:
            while True:
                if await request.is_disconnected():
                    break
                try:
                    msg = await asyncio.wait_for(q.get(), timeout=1.0)
                    yield f"data: {json.dumps(msg, default=str)}\n\n"
                except asyncio.TimeoutError:
                    yield ": heartbeat\n\n"
        finally:
            message_bus.unsubscribe(q)
    return StreamingResponse(stream(), media_type="text/event-stream")


@app.get("/api/signals")
async def get_signals():
    conn = sqlite3.connect("zapmart.db")
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT * FROM band_messages WHERE message_type='anomaly_signal' ORDER BY created_at DESC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.get("/api/experiments")
async def list_experiments():
    conn = sqlite3.connect("zapmart.db")
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT e.experiment_id, e.name, e.scenario, s.status, s.current_stage "
        "FROM experiments e LEFT JOIN experiment_state s USING (experiment_id) "
        "ORDER BY e.rowid"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.get("/api/experiments/{experiment_id}")
async def get_experiment(experiment_id: str):
    conn = sqlite3.connect("zapmart.db")
    conn.row_factory = sqlite3.Row
    exp = conn.execute("SELECT * FROM experiments WHERE experiment_id=?", (experiment_id,)).fetchone()
    state = conn.execute("SELECT * FROM experiment_state WHERE experiment_id=?", (experiment_id,)).fetchone()
    checks = conn.execute(
        "SELECT * FROM integrity_checks WHERE experiment_id=? ORDER BY interval_num", (experiment_id,)
    ).fetchall()
    conn.close()
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")
    return {
        "experiment": dict(exp),
        "state": dict(state) if state else None,
        "integrity_checks": [dict(r) for r in checks],
    }


class HumanActionBody(BaseModel):
    action: str  # "resume" | "stop" | "approve" | "override"


@app.get("/api/pipeline-status")
async def pipeline_status():
    conn = sqlite3.connect("zapmart.db")
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT e.experiment_id, e.name, e.scenario, "
        "s.status, s.current_stage, s.updated_at "
        "FROM experiments e LEFT JOIN experiment_state s USING (experiment_id) "
        "ORDER BY e.rowid"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.post("/api/experiments/{experiment_id}/human-action")
async def human_action(experiment_id: str, body: HumanActionBody):
    conn = sqlite3.connect("zapmart.db")
    if body.action == "resume":
        if _integrity_agent:
            _integrity_agent.resume(experiment_id)
        conn.execute(
            "UPDATE experiment_state SET status='INTEGRITY', current_stage='integrity', "
            "updated_at=CURRENT_TIMESTAMP WHERE experiment_id=?", (experiment_id,)
        )
        conn.execute(
            "INSERT INTO human_actions (experiment_id, action_required, action_taken, resolved_at) "
            "VALUES (?,?,?,CURRENT_TIMESTAMP)", (experiment_id, "resume", "resume")
        )
        conn.commit(); conn.close()
        return {"status": "resumed", "experiment_id": experiment_id}
    if body.action in ("stop", "approve", "override"):
        new_status = {"stop": "STOPPED", "approve": "APPROVED", "override": "OVERRIDDEN"}[body.action]
        conn.execute(
            "UPDATE experiment_state SET status=?, updated_at=CURRENT_TIMESTAMP "
            "WHERE experiment_id=?", (new_status, experiment_id)
        )
        conn.execute(
            "INSERT INTO human_actions (experiment_id, action_required, action_taken, resolved_at) "
            "VALUES (?,?,?,CURRENT_TIMESTAMP)", (experiment_id, body.action, body.action)
        )
        conn.commit(); conn.close()
        return {"status": new_status.lower(), "experiment_id": experiment_id}
    conn.close()
    return {"status": "unknown_action", "action": body.action}


@app.get("/api/content/{experiment_id}")
async def get_content(experiment_id: str):
    conn = sqlite3.connect("zapmart.db")
    conn.row_factory = sqlite3.Row
    row = conn.execute(
        "SELECT * FROM content_packages WHERE experiment_id=?", (experiment_id,)
    ).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Content not found")
    r = dict(row)
    r["payload"] = json.loads(r["payload"])
    return r


@app.post("/api/reset")
async def reset_demo():
    conn = sqlite3.connect("zapmart.db")
    conn.executescript("""
        DELETE FROM experiment_state;
        DELETE FROM band_messages;
        DELETE FROM integrity_checks;
        DELETE FROM human_actions;
        DELETE FROM hypotheses;
        DELETE FROM experiment_results;
        DELETE FROM decisions;
        DELETE FROM content_packages;
        DELETE FROM learning_signals;
    """)
    conn.commit()
    conn.close()
    return {"status": "reset", "message": "Ready for demo"}


@app.get("/api/learning-feed")
async def learning_feed():
    conn = sqlite3.connect("zapmart.db")
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT payload FROM learning_signals ORDER BY created_at DESC"
    ).fetchall()
    conn.close()
    return [json.loads(r["payload"]) for r in rows]


# Must be last — catches all unmatched paths for SPA routing
import os as _os
_frontend_dir = _os.path.join(_os.path.dirname(__file__), "..", "frontend")
if _os.path.isdir(_frontend_dir):
    app.mount("/", StaticFiles(directory=_frontend_dir, html=True), name="frontend")
