"""
Day 3 integration test — Signal → Hypothesis → Design → Integrity for all 3 scenarios.

Scenario 2 requires a human resume after SRM AUTO-PAUSE.

Usage (from backend/):
    env $(grep -v '^#' ../.env.example | xargs) python test_day3.py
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
from utils.message_bus import message_bus
from pipeline.schemas import INTEGRITY_STATUS

TIMEOUT_S = 180  # per scenario — integrity monitoring adds ~12s (6 intervals × 2s)


async def wait_for(
    exp_id: str,
    message_type: str,
    status_filter: str | None,
    timeout: float,
) -> dict | None:
    """Subscribe to message bus and return the first matching message."""
    q = message_bus.subscribe()
    deadline = asyncio.get_event_loop().time() + timeout
    try:
        while True:
            remaining = deadline - asyncio.get_event_loop().time()
            if remaining <= 0:
                return None
            try:
                msg = await asyncio.wait_for(q.get(), timeout=min(remaining, 5.0))
            except asyncio.TimeoutError:
                continue
            if msg.get("experiment_id") != exp_id or msg.get("message_type") != message_type:
                continue
            if status_filter and msg.get("payload", {}).get("status") != status_filter:
                continue
            return msg
    finally:
        message_bus.unsubscribe(q)


async def run_scenario_1(signal: SignalAgent, integrity: IntegrityAgent, exp_id: str) -> bool:
    print(f"\n{'='*60}\nSCENARIO 1 ({exp_id}) — full autonomous pipeline")
    await signal.trigger_scenario(1)
    result = await wait_for(exp_id, INTEGRITY_STATUS, "HEALTHY", TIMEOUT_S)
    if result:
        print(f"  ✓ Final HEALTHY at interval {result['payload']['interval']}")
        print(f"    Reasoning: {result['reasoning_trace']}")
        return True
    print("  ✗ TIMEOUT waiting for HEALTHY")
    return False


async def run_scenario_2(signal: SignalAgent, integrity: IntegrityAgent, exp_id: str) -> bool:
    print(f"\n{'='*60}\nSCENARIO 2 ({exp_id}) — SRM auto-pause + human resume")
    await signal.trigger_scenario(2)

    paused = await wait_for(exp_id, INTEGRITY_STATUS, "PAUSED", TIMEOUT_S)
    if not paused:
        print("  ✗ TIMEOUT waiting for PAUSED")
        return False
    srm = paused["payload"].get("srm_check", {})
    print(f"  ✓ PAUSED | SRM p={srm.get('p_value')} diagnosis={srm.get('diagnosis')}")

    await asyncio.sleep(2)
    print("  → Human action: resume")
    integrity.resume(exp_id)

    result = await wait_for(exp_id, INTEGRITY_STATUS, "HEALTHY", TIMEOUT_S)
    if result:
        print(f"  ✓ HEALTHY after resume at interval {result['payload']['interval']}")
        return True
    print("  ✗ TIMEOUT waiting for HEALTHY after resume")
    return False


async def run_scenario_3(signal: SignalAgent, integrity: IntegrityAgent, exp_id: str) -> bool:
    print(f"\n{'='*60}\nSCENARIO 3 ({exp_id}) — reorder gap, all checks pass")
    await signal.trigger_scenario(3)
    result = await wait_for(exp_id, INTEGRITY_STATUS, "HEALTHY", TIMEOUT_S)
    if result:
        print(f"  ✓ Final HEALTHY at interval {result['payload']['interval']}")
        return True
    print("  ✗ TIMEOUT waiting for HEALTHY")
    return False


async def main() -> None:
    print("\n=== ZapMart ExperimentOS — Day 3 Integration Test ===\n")

    signal = SignalAgent()
    hypothesis = HypothesisAgent()
    design = DesignAgent()
    integrity = IntegrityAgent()

    for agent in [signal, hypothesis, design, integrity]:
        await agent.start()
    await asyncio.sleep(3)

    results = [
        await run_scenario_1(signal, integrity, EXPERIMENT_IDS[1]),
        await asyncio.sleep(3) or await run_scenario_2(signal, integrity, EXPERIMENT_IDS[2]),
        await asyncio.sleep(3) or await run_scenario_3(signal, integrity, EXPERIMENT_IDS[3]),
    ]

    for agent in [signal, hypothesis, design, integrity]:
        await agent.stop()

    passed = sum(1 for r in results if r)
    print(f"\n{'='*60}\nResults: {passed}/3 scenarios reached HEALTHY\n{'='*60}")
    if passed < 3:
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
