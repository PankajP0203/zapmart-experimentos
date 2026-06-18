"""
Day 2 integration test — runs all 3 scenarios end-to-end.

Usage (from backend/):
    env $(grep -v '^#' ../.env.example | xargs) python test_day2.py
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
from utils.message_bus import message_bus
from pipeline.schemas import HYPOTHESIS_BRIEF

TIMEOUT_S = 120  # max wait per scenario


async def run_scenario(
    signal_agent: SignalAgent, scenario_id: int, expected_exp_id: str
) -> dict | None:
    """Trigger a scenario and wait for its hypothesis_brief on the bus.

    Filters by experiment_id so stale Band messages from earlier runs
    don't satisfy the check prematurely.
    """
    q = message_bus.subscribe()
    print(f"\n{'='*60}")
    print(f"SCENARIO {scenario_id} (exp={expected_exp_id}) — triggering signal...")
    await signal_agent.trigger_scenario(scenario_id)
    print(f"Signal published. Waiting up to {TIMEOUT_S}s for hypothesis_brief...")

    deadline = asyncio.get_event_loop().time() + TIMEOUT_S
    try:
        while True:
            remaining = deadline - asyncio.get_event_loop().time()
            if remaining <= 0:
                print(f"[TIMEOUT] No hypothesis_brief for scenario {scenario_id}")
                return None
            try:
                msg = await asyncio.wait_for(q.get(), timeout=min(remaining, 5.0))
            except asyncio.TimeoutError:
                continue  # loop back and check remaining time
            if (msg.get("message_type") == HYPOTHESIS_BRIEF
                    and msg.get("experiment_id") == expected_exp_id):
                return msg
            # else: different message type or stale experiment — keep waiting
    finally:
        message_bus.unsubscribe(q)


async def main() -> None:
    print("\n=== ZapMart ExperimentOS — Day 2 Integration Test ===\n")

    signal_agent = SignalAgent()
    hypothesis_agent = HypothesisAgent()

    await signal_agent.start()
    await hypothesis_agent.start()
    await asyncio.sleep(3)  # allow Band WebSocket connections to stabilize

    results: dict[int, dict | None] = {}
    for scenario_id in [1, 2, 3]:
        exp_id = EXPERIMENT_IDS[scenario_id]
        result = await run_scenario(signal_agent, scenario_id, exp_id)
        results[scenario_id] = result
        if result:
            payload = result.get("payload", {})
            print(f"\n✓ Scenario {scenario_id} — hypothesis_brief received")
            print(f"  Exp ID       : {result.get('experiment_id')}")
            print(f"  Intervention : {payload.get('intervention')}")
            print(f"  Priority     : {payload.get('priority_score')}")
            print(f"  Autonomy     : {result.get('autonomy_level')}")
            print(f"  Hypothesis   :\n    {payload.get('hypothesis', '')[:400]}")
        await asyncio.sleep(2)

    await signal_agent.stop()
    await hypothesis_agent.stop()

    passed = sum(1 for r in results.values() if r is not None)
    print(f"\n{'='*60}")
    print(f"Results: {passed}/3 scenarios produced hypothesis_brief")
    print("=" * 60)
    if passed < 3:
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
