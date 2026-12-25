#!/usr/bin/env python3
"""Example 01: ETL vs ELT Pipeline and Deterministic Replayability.

Environment Tag: LOCAL_PYTHON (Python 3.12 stdlib only, deterministic synthetic data).

Demonstrates why ELT with an immutable Bronze layer outperforms destructive ETL
when business rules change retroactively, using synthetic Formula 1 lap-time telemetry.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from statistics import mean


@dataclass(frozen=True)
class RawLapEvent:
    """Source timing event emitted by trackside timing loops."""

    race_id: int
    driver_code: str
    lap_number: int
    lap_ms: int
    is_pit_out_lap: bool
    track_limits_deleted: bool


@dataclass(frozen=True)
class BronzeLapRecord:
    """Immutable Bronze record preserving raw fields plus ingestion provenance."""

    ingestion_batch_id: str
    source_file: str
    ingested_at_utc: str
    race_id: int
    driver_code: str
    lap_number: int
    lap_ms: int
    is_pit_out_lap: bool
    track_limits_deleted: bool


def generate_synthetic_f1_laps() -> list[RawLapEvent]:
    """Return a deterministic synthetic Formula 1 lap dataset."""
    return [
        RawLapEvent(202601, "VER", 1, 94500, is_pit_out_lap=True, track_limits_deleted=False),
        RawLapEvent(202601, "VER", 2, 81420, is_pit_out_lap=False, track_limits_deleted=False),
        RawLapEvent(202601, "VER", 3, 81180, is_pit_out_lap=False, track_limits_deleted=False),
        RawLapEvent(202601, "VER", 4, 80900, is_pit_out_lap=False, track_limits_deleted=True),
        RawLapEvent(202601, "VER", 18, 96200, is_pit_out_lap=True, track_limits_deleted=False),
        RawLapEvent(202601, "NOR", 1, 95100, is_pit_out_lap=True, track_limits_deleted=False),
        RawLapEvent(202601, "NOR", 2, 81600, is_pit_out_lap=False, track_limits_deleted=False),
        RawLapEvent(202601, "NOR", 3, 81310, is_pit_out_lap=False, track_limits_deleted=False),
        RawLapEvent(202601, "NOR", 19, 95800, is_pit_out_lap=True, track_limits_deleted=False),
        RawLapEvent(202601, "LEC", 1, 95300, is_pit_out_lap=True, track_limits_deleted=False),
        RawLapEvent(202601, "LEC", 2, 81750, is_pit_out_lap=False, track_limits_deleted=False),
        RawLapEvent(202601, "LEC", 3, -100, is_pit_out_lap=False, track_limits_deleted=False),
    ]


def run_destructive_etl(raw_events: list[RawLapEvent]) -> dict[str, dict[str, float | int]]:
    """ETL pattern: filter and aggregate in flight; raw non-matching rows are discarded."""
    grouped: dict[str, list[int]] = defaultdict(list)
    for event in raw_events:
        # Initial rule v1: exclude pit-out laps, deleted laps, and invalid durations
        if event.is_pit_out_lap or event.track_limits_deleted or event.lap_ms <= 0:
            continue
        grouped[event.driver_code].append(event.lap_ms)

    return {
        driver: {
            "laps_counted": len(times),
            "avg_lap_sec": round(mean(times) / 1000.0, 3),
        }
        for driver, times in sorted(grouped.items())
    }


def ingest_elt_bronze(
    raw_events: list[RawLapEvent],
    *,
    batch_id: str,
    source_file: str,
    ingested_at_utc: str,
) -> list[BronzeLapRecord]:
    """ELT Step 1: persist every raw record untouched with ingestion metadata."""
    return [
        BronzeLapRecord(
            ingestion_batch_id=batch_id,
            source_file=source_file,
            ingested_at_utc=ingested_at_utc,
            race_id=e.race_id,
            driver_code=e.driver_code,
            lap_number=e.lap_number,
            lap_ms=e.lap_ms,
            is_pit_out_lap=e.is_pit_out_lap,
            track_limits_deleted=e.track_limits_deleted,
        )
        for e in raw_events
    ]


def build_elt_silver_and_gold(
    bronze_table: list[BronzeLapRecord],
    *,
    include_pit_out_laps: bool,
) -> tuple[list[dict[str, object]], list[dict[str, object]], dict[str, dict[str, float | int]]]:
    """ELT Step 2: derive Silver, Quarantine, and Gold deterministically from Bronze."""
    silver: list[dict[str, object]] = []
    quarantine: list[dict[str, object]] = []

    for row in bronze_table:
        if row.lap_ms <= 0:
            quarantine.append(
                {
                    "driver_code": row.driver_code,
                    "lap_number": row.lap_number,
                    "lap_ms": row.lap_ms,
                    "reason": "NON_POSITIVE_LAP_MS",
                    "batch_id": row.ingestion_batch_id,
                }
            )
            continue

        if row.track_limits_deleted:
            continue

        if not include_pit_out_laps and row.is_pit_out_lap:
            continue

        silver.append(
            {
                "race_id": row.race_id,
                "driver_code": row.driver_code,
                "lap_number": row.lap_number,
                "lap_ms": row.lap_ms,
                "is_pit_out_lap": row.is_pit_out_lap,
                "source_batch_id": row.ingestion_batch_id,
            }
        )

    grouped: dict[str, list[int]] = defaultdict(list)
    for row in silver:
        grouped[str(row["driver_code"])].append(int(row["lap_ms"]))

    gold = {
        driver: {
            "laps_counted": len(times),
            "avg_lap_sec": round(mean(times) / 1000.0, 3),
        }
        for driver, times in sorted(grouped.items())
    }
    return silver, quarantine, gold


def main() -> None:
    raw_events = generate_synthetic_f1_laps()
    print("=== Chapter 01 Example 01: ETL vs ELT & Replayability ===")
    print(f"Source events emitted: {len(raw_events)}")

    # 1. Destructive ETL (Rule v1: exclude pit-out laps)
    etl_target_v1 = run_destructive_etl(raw_events)
    print("\n[ETL v1 — Exclude Pit-Out Laps] Loaded Target Table:")
    for driver, stats in etl_target_v1.items():
        print(f"  {driver}: laps={stats['laps_counted']}, avg_lap_sec={stats['avg_lap_sec']:.3f}")

    # 2. ELT (Persist raw Bronze first, then build Silver/Gold under Rule v1)
    bronze = ingest_elt_bronze(
        raw_events,
        batch_id="batch_2026_r01_001",
        source_file="abfss://landing/f1/2026/r01_lap_times.jsonl",
        ingested_at_utc="2026-03-08T16:05:00Z",
    )
    silver_v1, quarantine_v1, elt_gold_v1 = build_elt_silver_and_gold(
        bronze, include_pit_out_laps=False
    )

    assert etl_target_v1 == elt_gold_v1, "Rule v1 Gold metrics must match between ETL and ELT"
    print(
        f"\n[ELT v1 — Exclude Pit-Out Laps] Bronze={len(bronze)}, "
        f"Silver={len(silver_v1)}, Quarantine={len(quarantine_v1)}"
    )
    print(f"  Quarantined defects: {quarantine_v1}")

    # 3. Retroactive Rule Change v2: Race Strategy now needs pit-out laps included
    print("\n[Rule Change v2 — Include Pit-Out Laps for Tyre Warm-Up Analysis]")
    print("  ETL result: CANNOT REPLAY — raw pit-out laps were discarded prior to load.")

    silver_v2, quarantine_v2, elt_gold_v2 = build_elt_silver_and_gold(
        bronze, include_pit_out_laps=True
    )
    assert len(bronze) == len(raw_events)
    assert len(silver_v2) > len(silver_v1)
    assert len(quarantine_v2) == 1
    print(
        f"  ELT replay succeeded from immutable Bronze ({len(bronze)} rows) -> "
        f"Silver={len(silver_v2)}, Quarantine={len(quarantine_v2)}:"
    )
    for driver, stats in elt_gold_v2.items():
        print(f"    {driver}: laps={stats['laps_counted']}, avg_lap_sec={stats['avg_lap_sec']:.3f}")


if __name__ == "__main__":
    main()
