#!/usr/bin/env python3
"""Example 04: Batch vs Event-Time Micro-Batch Streaming Simulator.

Environment Tag: LOCAL_PYTHON (Python 3.12 stdlib only, deterministic synthetic data).

Simulates a manufacturing PLC sensor stream with network-buffered late events to
quantify the trade-off between:
  1. Hourly Batch processing (high completeness, high visibility latency).
  2. Micro-batch Streaming with a tight 30-second watermark (low latency, late drops).
  3. Micro-batch Streaming with a calibrated 120-second watermark (balanced).
"""

from __future__ import annotations

from dataclasses import dataclass
from statistics import mean


@dataclass(frozen=True)
class SensorEvent:
    event_id: str
    machine_id: str
    event_time_s: int    # Seconds since shift start (0..3599)
    ingest_time_s: int   # When event actually reached cloud Event Hubs
    fault_flag: int      # 1 = machine fault alert, 0 = normal heartbeat


def generate_iot_shift_events() -> list[SensorEvent]:
    """Generate deterministic 1-hour shift events including a 90s PLC Wi-Fi outage."""
    return [
        # Normal low-latency events (2-5s transport lag)
        SensorEvent("EVT-01", "CNC-01", event_time_s=60, ingest_time_s=62, fault_flag=1),
        SensorEvent("EVT-02", "CNC-02", event_time_s=120, ingest_time_s=124, fault_flag=0),
        SensorEvent("EVT-03", "CNC-01", event_time_s=180, ingest_time_s=183, fault_flag=1),
        SensorEvent("EVT-04", "CNC-03", event_time_s=240, ingest_time_s=245, fault_flag=1),
        # CNC-02 loses shop-floor Wi-Fi at t=260s and flushes buffered events at t=360s (90-100s lag!)
        SensorEvent("EVT-05", "CNC-02", event_time_s=260, ingest_time_s=360, fault_flag=1),
        SensorEvent("EVT-06", "CNC-02", event_time_s=270, ingest_time_s=361, fault_flag=1),
        # Meanwhile CNC-01 advances the stream's event-time watermark in the t=345s micro-batch
        SensorEvent("EVT-07", "CNC-01", event_time_s=340, ingest_time_s=342, fault_flag=0),
        SensorEvent("EVT-08", "CNC-03", event_time_s=420, ingest_time_s=423, fault_flag=1),
        # Severe 230s delayed event (arrives behind even a 120s watermark at t=510s)
        SensorEvent("EVT-09", "CNC-04", event_time_s=280, ingest_time_s=510, fault_flag=1),
        SensorEvent("EVT-10", "CNC-01", event_time_s=600, ingest_time_s=604, fault_flag=1),
    ]


def simulate_hourly_batch(events: list[SensorEvent], batch_run_s: int = 3600) -> dict[str, float | int]:
    """Hourly batch processes every event ingested before the hourly cut-off."""
    captured = [e for e in events if e.ingest_time_s <= batch_run_s]
    faults = sum(e.fault_flag for e in captured)
    latencies = [batch_run_s - e.event_time_s for e in captured]
    return {
        "events_captured": len(captured),
        "events_dropped_late": len(events) - len(captured),
        "fault_alerts": faults,
        "avg_visibility_latency_s": round(mean(latencies), 1),
    }


def simulate_micro_batch_streaming(
    events: list[SensorEvent],
    *,
    trigger_interval_s: int,
    watermark_delay_s: int,
) -> dict[str, float | int | list[str]]:
    """Simulate Spark Structured Streaming micro-batches with an event-time watermark."""
    max_ingest = max(e.ingest_time_s for e in events)
    max_event_time_seen = 0
    captured: list[SensorEvent] = []
    dropped_late: list[SensorEvent] = []
    latencies: list[int] = []

    processed_ids: set[str] = set()
    tick = trigger_interval_s
    while tick <= max_ingest + trigger_interval_s:
        micro_batch = [
            e for e in events
            if e.event_id not in processed_ids and e.ingest_time_s <= tick
        ]
        # Watermark from prior completed micro-batches
        watermark = max(0, max_event_time_seen - watermark_delay_s)

        for e in micro_batch:
            processed_ids.add(e.event_id)
            if e.event_time_s < watermark:
                dropped_late.append(e)
            else:
                captured.append(e)
                latencies.append(tick - e.event_time_s)
            if e.event_time_s > max_event_time_seen:
                max_event_time_seen = e.event_time_s

        tick += trigger_interval_s

    return {
        "events_captured": len(captured),
        "events_dropped_late": len(dropped_late),
        "dropped_ids": [e.event_id for e in dropped_late],
        "fault_alerts": sum(e.fault_flag for e in captured),
        "avg_visibility_latency_s": round(mean(latencies), 1) if latencies else 0.0,
    }


def main() -> None:
    print("=== Chapter 01 Example 04: Batch vs Micro-Batch Streaming Simulator ===")
    events = generate_iot_shift_events()
    true_faults = sum(e.fault_flag for e in events)
    print(f"Total synthetic shift events: {len(events)} (Ground-truth fault alerts: {true_faults})")

    batch_res = simulate_hourly_batch(events, batch_run_s=3600)
    stream_tight = simulate_micro_batch_streaming(events, trigger_interval_s=15, watermark_delay_s=30)
    stream_cal = simulate_micro_batch_streaming(events, trigger_interval_s=15, watermark_delay_s=120)

    assert batch_res["fault_alerts"] == true_faults
    assert stream_tight["events_dropped_late"] == 3
    assert stream_cal["events_dropped_late"] == 1

    print("\n1. Hourly Batch (cut-off at t=3600s):")
    print(
        f"   Captured={batch_res['events_captured']}/{len(events)} | "
        f"Faults={batch_res['fault_alerts']}/{true_faults} | "
        f"Dropped Late={batch_res['events_dropped_late']} | "
        f"Avg Visibility Latency={batch_res['avg_visibility_latency_s']}s"
    )

    print("\n2. Micro-Batch Streaming (trigger=15s, tight watermark=30s):")
    print(
        f"   Captured={stream_tight['events_captured']}/{len(events)} | "
        f"Faults={stream_tight['fault_alerts']}/{true_faults} | "
        f"Dropped Late={stream_tight['events_dropped_late']} {stream_tight['dropped_ids']} | "
        f"Avg Visibility Latency={stream_tight['avg_visibility_latency_s']}s"
    )

    print("\n3. Micro-Batch Streaming (trigger=15s, calibrated watermark=120s):")
    print(
        f"   Captured={stream_cal['events_captured']}/{len(events)} | "
        f"Faults={stream_cal['fault_alerts']}/{true_faults} | "
        f"Dropped Late={stream_cal['events_dropped_late']} {stream_cal['dropped_ids']} | "
        f"Avg Visibility Latency={stream_cal['avg_visibility_latency_s']}s"
    )

    print("\nArchitectural Takeaway:")
    print(
        "  Streaming cuts visibility latency from ~3300s to <35s, but tight watermarks drop "
        "buffered IoT faults. Production systems combine calibrated streaming for provisional "
        "alerts with idempotent batch/Delta MERGE reconciliation for authoritative shift totals."
    )


if __name__ == "__main__":
    main()
