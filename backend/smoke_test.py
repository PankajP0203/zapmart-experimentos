"""
Day 1 smoke test.

What it verifies:
  1. zapmart-signal can POST an anomaly_signal to the Band room (HTTP 2xx).
  2. zapmart-hypothesis connects to Band via WebSocket (SDK logs confirm receipt).

Run from backend/:
  python smoke_test.py

Check:
  - Terminal shows "[zapmart-signal] published anomaly_signal → zapmart-hypothesis"
  - Band room shows @zapmart-hypothesis message with JSON envelope
  - SDK debug log shows zapmart-hypothesis receiving the message
"""
import asyncio
import logging
import os
import sys

from dotenv import load_dotenv

load_dotenv()
sys.path.insert(0, os.path.dirname(__file__))

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
)

from pipeline.client import BandAgent
from pipeline.schemas import BandMessage, ANOMALY_SIGNAL, AutonomyLevel


async def smoke_test() -> None:
    print("\n=== ZapMart ExperimentOS — Day 1 Smoke Test ===\n")

    # ── Step 1: Start hypothesis agent (listening) ─────────────────────────────
    print("[1/3] Starting zapmart-hypothesis (WebSocket listener)...")
    hypo = BandAgent("zapmart-hypothesis")

    async def on_hypothesis_message(data: dict) -> None:
        import json
        print("\n[HYPOTHESIS] Received via _dispatch:")
        print(json.dumps(data, indent=2))

    hypo.register_handler(on_hypothesis_message)
    await hypo.start()

    await asyncio.sleep(3)  # allow WebSocket handshake to complete

    # ── Step 2: Start signal agent (publisher only) ────────────────────────────
    print("\n[2/3] Starting zapmart-signal...")
    signal = BandAgent("zapmart-signal")
    await signal.start()

    # ── Step 3: Publish test anomaly_signal ───────────────────────────────────
    print("\n[3/3] Publishing anomaly_signal...")
    message = BandMessage.create(
        agent="zapmart-signal",
        message_type=ANOMALY_SIGNAL,
        experiment_id="EXP-SMOKE-001",
        confidence=0.83,
        autonomy_level=AutonomyLevel.AUTONOMOUS,
        reasoning_trace=(
            "Dairy conversion rate dropped 14.2% below 7-day baseline "
            "for 2.5 hours in Koramangala_01. Confidence 0.83 > threshold 0.70."
        ),
        payload={
            "signal_type": "conversion_drop",
            "category": "dairy",
            "segment": "tuesday_morning_dairy_buyers",
            "deviation_pct": 14.2,
            "duration_hours": 2.5,
            "severity": "MEDIUM",
            "confidence": 0.83,
            "baseline_value": 0.312,
            "current_value": 0.268,
            "dark_store": "Koramangala_01",
        },
    )
    await signal.publish(message)

    print(
        "\nMessage posted. Check Band room for @zapmart-hypothesis message.\n"
        "SDK debug log above should show zapmart-hypothesis receiving it.\n"
        "Waiting 10 s for incoming WebSocket event...\n"
    )
    await asyncio.sleep(10)

    # ── Teardown ───────────────────────────────────────────────────────────────
    await signal.stop()
    await hypo.stop()
    print("\n=== Smoke test complete ===")


if __name__ == "__main__":
    asyncio.run(smoke_test())
