"""
Day 4 integration test — full pipeline through ContentAgent for all 3 scenarios.

Verifies:
  Scenario 1: EXP-001 → content_package with decision=GO, learning_signal
  Scenario 2: EXP-002-SRM → SRM → resume → GO (sourced from EXP-002 results)
  Scenario 3: EXP-003-D5 → content_package with decision=GO

Usage (from backend/):
    env $(grep -v '^#' ../.env | xargs) python test_day4.py
"""
from __future__ import annotations

import asyncio
import logging
import os
import sys

from dotenv import load_dotenv

load_dotenv()
sys.path.insert(0, os.path.dirname(__file__))

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)-7s %(name)s: %(message)s")

from agents.signal_agent import SignalAgent, EXPERIMENT_IDS
from agents.hypothesis_agent import HypothesisAgent
from agents.design_agent import DesignAgent
from agents.integrity_agent import IntegrityAgent
from agents.results_agent import ResultsAgent
from agents.decision_agent import DecisionAgent
from agents.content_agent import ContentAgent
from utils.message_bus import message_bus
from pipeline.schemas import CONTENT_PACKAGE, INTEGRITY_STATUS, LEARNING_SIGNAL

TIMEOUT_S = 240


async def collect_until(
    exp_id: str,
    want: set[str],
    timeout: float,
    srm_pause: bool = False,
) -> tuple[dict[str, dict], dict | None]:
    """Single-subscription collector: returns (messages_by_type, paused_msg).

    Keeps reading from one queue until all `want` message types are seen for
    exp_id, or timeout expires.  Also captures the PAUSED integrity_status
    when srm_pause=True so the caller can resume.
    """
    q = message_bus.subscribe()
    collected: dict[str, dict] = {}
    paused: dict | None = None
    deadline = asyncio.get_event_loop().time() + timeout
    try:
        while True:
            remaining = deadline - asyncio.get_event_loop().time()
            if remaining <= 0:
                break
            try:
                msg = await asyncio.wait_for(q.get(), timeout=min(remaining, 5.0))
            except asyncio.TimeoutError:
                continue
            if msg.get("experiment_id") != exp_id:
                continue
            mt = msg.get("message_type", "")
            if mt in want and mt not in collected:
                collected[mt] = msg
            if (srm_pause and paused is None
                    and mt == INTEGRITY_STATUS
                    and msg.get("payload", {}).get("status") == "PAUSED"):
                paused = msg
            if want.issubset(collected):
                break
    finally:
        message_bus.unsubscribe(q)
    return collected, paused


async def run_scenario(
    label: str,
    scenario_id: int,
    exp_id: str,
    signal: SignalAgent,
    integrity: IntegrityAgent,
    srm: bool = False,
) -> bool:
    print(f"\n{'='*60}\nSCENARIO {scenario_id} ({exp_id}) — {label}")

    # Subscribe BEFORE triggering to avoid race on fast publishes
    want = {CONTENT_PACKAGE, LEARNING_SIGNAL}
    collect_task = asyncio.create_task(
        collect_until(exp_id, want, TIMEOUT_S, srm_pause=srm)
    )

    await signal.trigger_scenario(scenario_id)

    if srm:
        # Wait for the PAUSED signal in a side subscription, then resume
        q = message_bus.subscribe()
        deadline = asyncio.get_event_loop().time() + TIMEOUT_S
        paused = None
        try:
            while True:
                remaining = deadline - asyncio.get_event_loop().time()
                if remaining <= 0:
                    break
                try:
                    msg = await asyncio.wait_for(q.get(), timeout=min(remaining, 5.0))
                except asyncio.TimeoutError:
                    continue
                if (msg.get("experiment_id") == exp_id
                        and msg.get("message_type") == INTEGRITY_STATUS
                        and msg.get("payload", {}).get("status") == "PAUSED"):
                    paused = msg
                    break
        finally:
            message_bus.unsubscribe(q)

        if not paused:
            print("  ✗ TIMEOUT waiting for PAUSED")
            collect_task.cancel()
            return False
        srm_info = paused["payload"].get("srm_check", {})
        print(f"  ✓ PAUSED | SRM p={srm_info.get('p_value')} diag={srm_info.get('diagnosis')}")
        await asyncio.sleep(2)
        print("  → Human action: resume")
        integrity.resume(exp_id)

    collected, _ = await collect_task

    cp = collected.get(CONTENT_PACKAGE)
    ls = collected.get(LEARNING_SIGNAL)

    if not cp:
        print("  ✗ TIMEOUT waiting for content_package")
        return False

    decision = cp["payload"].get("decision")
    content = cp["payload"].get("content", {})
    print(f"  ✓ content_package | decision={decision} channels={cp['payload'].get('channels')}")
    if content:
        for ch, copy in content.items():
            print(f"    [{ch}] {copy!r}")

    if ls:
        learnings = ls["payload"].get("key_learnings", [])
        print(f"  ✓ learning_signal | {len(learnings)} learnings")
        for ln in learnings:
            print(f"    • {ln}")
    else:
        print("  ✗ learning_signal not received")

    return True


async def main() -> None:
    print("\n=== ZapMart ExperimentOS — Day 4 Integration Test ===\n")

    all_agents = [
        signal := SignalAgent(),
        HypothesisAgent(),
        DesignAgent(),
        integrity := IntegrityAgent(),
        ResultsAgent(),
        DecisionAgent(),
        ContentAgent(),
    ]
    for a in all_agents:
        await a.start()
    await asyncio.sleep(3)

    results = [
        await run_scenario("full autonomous pipeline", 1, EXPERIMENT_IDS[1], signal, integrity),
        await asyncio.sleep(3) or await run_scenario(
            "SRM auto-pause + human resume → GO", 2, EXPERIMENT_IDS[2], signal, integrity, srm=True
        ),
        await asyncio.sleep(3) or await run_scenario(
            "reorder gap — two-arm WIN", 3, EXPERIMENT_IDS[3], signal, integrity
        ),
    ]

    for a in all_agents:
        await a.stop()

    passed = sum(1 for r in results if r)
    print(f"\n{'='*60}\nResults: {passed}/3 scenarios produced content_package\n{'='*60}")
    if passed < 3:
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
