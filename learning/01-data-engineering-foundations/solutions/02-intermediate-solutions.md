# Intermediate Solutions — Chapter 01: Data Engineering Foundations

______________________________________________________________________

## Solution 2.1: Schema and Silent Semantic Contract Break

### Complete Working Python Implementation (`LOCAL_PYTHON`)

```python
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass(frozen=True)
class GateEvaluation:
    raw_count: int
    accepted: list[dict[str, Any]]
    quarantined: list[dict[str, Any]]
    critical_alerts: list[str]
    publication_gate_passed: bool
    gate_reason: str


def is_valid_iso_utc(value: Any) -> bool:
    if not isinstance(value, str) or not value.endswith("Z"):
        return False
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def validate_hostile_telemetry(
    records: list[dict[str, Any]],
    *,
    max_quarantine_ratio: float = 0.25,
    critical_unknown_statuses: set[str] | None = None,
) -> GateEvaluation:
    allowed_statuses = {"OK", "WARN", "FAULT"}
    critical_triggers = critical_unknown_statuses or {"THERMAL_RUNAWAY"}

    accepted: list[dict[str, Any]] = []
    quarantined: list[dict[str, Any]] = []
    critical_alerts: list[str] = []
    seen_keys: set[tuple[Any, Any]] = set()

    for row in records:
        violations: list[str] = []

        if not is_valid_iso_utc(row.get("recorded_at_utc")):
            violations.append("INVALID_ISO_UTC:recorded_at_utc")

        temp = row.get("pack_temp_c")
        if not isinstance(temp, (int, float)) or isinstance(temp, bool):
            violations.append("INVALID_TYPE:pack_temp_c")
        elif temp < -40.0 or temp > 85.0:
            violations.append(f"SEMANTIC_BOUNDS_BREACH:pack_temp_c={temp}")

        status = row.get("status_code")
        if status not in allowed_statuses:
            violations.append(f"INVALID_ENUM:status_code={status}")
            if status in critical_triggers:
                critical_alerts.append(
                    f"CRITICAL_UNREGISTERED_STATUS:{status}:vehicle={row.get('vehicle_id')}"
                )

        pk = (row.get("vehicle_id"), row.get("recorded_at_utc"))
        if pk in seen_keys:
            violations.append(f"DUPLICATE_PRIMARY_KEY:{pk}")
        else:
            seen_keys.add(pk)

        if violations:
            quarantined.append({"record": row, "violations": violations})
        else:
            accepted.append(row)

    # Zero-silent-drop conservation invariant
    assert len(accepted) + len(quarantined) == len(records)

    ratio = len(quarantined) / len(records) if records else 1.0
    if critical_alerts:
        gate_passed = False
        reason = f"BLOCKED_CRITICAL_SAFETY_ANOMALY ({len(critical_alerts)} alert(s))"
    elif ratio > max_quarantine_ratio:
        gate_passed = False
        reason = f"BLOCKED_QUARANTINE_RATIO ({ratio:.1%} > {max_quarantine_ratio:.1%})"
    else:
        gate_passed = True
        reason = f"OPEN ({ratio:.1%} <= {max_quarantine_ratio:.1%})"

    return GateEvaluation(
        raw_count=len(records),
        accepted=accepted,
        quarantined=quarantined,
        critical_alerts=critical_alerts,
        publication_gate_passed=gate_passed,
        gate_reason=reason,
    )


if __name__ == "__main__":
    hostile_batch = [
        {"vehicle_id": f"VEH-10{i}", "recorded_at_utc": "2026-06-17T10:00:00Z", "pack_temp_c": 30.0 + i, "status_code": "OK"}
        for i in range(1, 8)
    ] + [
        {"vehicle_id": "VEH-108", "recorded_at_utc": "2026-06-17T12:00:00", "pack_temp_c": 33.0, "status_code": "OK"},
        {"vehicle_id": "VEH-109", "recorded_at_utc": "2026-06-17T10:00:00Z", "pack_temp_c": 195.0, "status_code": "WARN"},
        {"vehicle_id": "VEH-110", "recorded_at_utc": "2026-06-17T10:00:00Z", "pack_temp_c": 78.0, "status_code": "THERMAL_RUNAWAY"},
    ]

    result = validate_hostile_telemetry(hostile_batch, max_quarantine_ratio=0.50)
    assert result.raw_count == 10
    assert len(result.accepted) == 7
    assert len(result.quarantined) == 3
    assert result.publication_gate_passed is False
    print(f"Raw={result.raw_count}, Accepted={len(result.accepted)}, Quarantined={len(result.quarantined)}")
    print(f"Gate Passed={result.publication_gate_passed} | Reason={result.gate_reason}")
    for q in result.quarantined:
        print(f"  {q['record']['vehicle_id']}: {q['violations']}")
```

### Extension: SemVer Migration Plan for `"THERMAL_RUNAWAY"`

- Because downstream BI dashboards and alerting rules currently expect only `{"OK", "WARN", "FAULT"}`, adding a safety-critical status that alters consumer branching semantics requires a coordinated **`MINOR`** (if consumers explicitly handle unknown values gracefully) or **`MAJOR` (`2.0.0`)** contract release (if strict enum switches exist).
- Execute expand-and-contract: publish contract `v2.0.0`, update downstream consumers (dashboards, alerting, ML encoders) identified via Unity Catalog lineage, verify in staging, and then allow the producer firmware rollout.

______________________________________________________________________

## Solution 2.2: ETL versus ELT Rule-Change Replayability Audit

### Why Destructive ETL Fails

In destructive ETL, records matching `lap_number == 1` or `is_pit_out_lap == True` were filtered out in memory *before* writing to the analytical storage layer. Six months later, neither standing-start Lap 1 timings nor pit-out laps exist in the analytical database. Answering the Race Strategy request requires re-extracting historical raw timing files from upstream FIA/trackside systems (which may be archived, rotated, or costly to re-ingest).

### ELT Replay Implementation from Immutable Bronze (`LOCAL_PYTHON`)

```python
from collections import defaultdict
from statistics import mean
from typing import Iterable


def build_pit_out_gold(bronze_table: Iterable[object]) -> dict[str, dict[str, float | int]]:
    """Replay pit-out lap pace directly from immutable Bronze without upstream re-extraction."""
    grouped: dict[str, list[int]] = defaultdict(list)
    for row in bronze_table:
        if row.lap_ms <= 0 or row.track_limits_deleted:
            continue
        if row.is_pit_out_lap:
            grouped[row.driver_code].append(row.lap_ms)

    return {
        driver: {
            "pit_out_laps": len(times),
            "avg_pit_out_sec": round(mean(times) / 1000.0, 3),
        }
        for driver, times in sorted(grouped.items())
    }
```

Running `build_pit_out_gold(bronze)` over the 12 synthetic records from Example 01 yields:

- `LEC`: `pit_out_laps=1`, `avg_pit_out_sec=95.300` (Lap 1: `95300` ms)
- `NOR`: `pit_out_laps=2`, `avg_pit_out_sec=95.450` (Lap 1: `95100` ms, Lap 19: `95800` ms)
- `VER`: `pit_out_laps=2`, `avg_pit_out_sec=95.350` (Lap 1: `94500` ms, Lap 18: `96200` ms)

Bronze remains completely unmodified (`12` rows).

### When Pre-Load Transformation (ETL / EtLT) Remains Mandatory

1. **Regulatory PII / PCI-DSS exclusion:** When legal policy forbids landing raw unmasked credit card numbers, national IDs, or authentication tokens inside the analytical ADLS Gen2 storage account — tokenisation or redaction must occur in flight before Bronze persistence.
1. **Bandwidth-constrained edge/telemetry ingestion:** When vehicle fleets or remote oil/manufacturing sites emit gigabytes per minute of high-frequency noise over costly cellular links, lightweight edge downsampling/compression before cloud upload is economically mandatory.

### Extension: Deterministic Cross-Batch Deduplication

```python
def deduplicate_silver_latest(bronze_rows: list[object]) -> list[object]:
    latest_by_key: dict[tuple[int, str, int], object] = {}
    for row in sorted(bronze_rows, key=lambda r: (r.ingested_at_utc, r.ingestion_batch_id)):
        key = (row.race_id, row.driver_code, row.lap_number)
        latest_by_key[key] = row  # Deterministic tie-breaker: latest ingest timestamp + batch_id
    return list(latest_by_key.values())
```

______________________________________________________________________

## Solution 2.3: Lineage Gap Detection and Breaking-Change Impact Analysis

### 1. Downstream Impact Analysis Results

Running `impact_analysis_column()` and `downstream_tables()` from `examples/03-lineage-tracker.py`:

- **Renaming `f1_prod.bronze.results.points`** impacts **5 downstream assets**:
  1. `f1_prod.silver.race_results` (`points_awarded`)
  1. `f1_prod.gold.constructor_standings` (`total_points`)
  1. `f1_prod.gold.driver_dominance` (`normalised_era_points`)
  1. `f1_prod.serving.dashboard_championship` (`kpi_team_points`)
  1. `f1_prod.serving.genie_f1_analytics` (`era_dominance_score`)
- **Dropping `f1_prod.bronze.lap_times.milliseconds`** impacts **3 downstream assets**:
  1. `f1_prod.silver.lap_times` (`lap_duration_ms`)
  1. `f1_prod.gold.driver_pace_kpis` (`avg_lap_sec`)
  1. `f1_prod.ml.race_strategy_features` (`driver_rolling_pace_sec`)

### 2. Auditing Lineage Gaps in Python

```python
def audit_lineage_gaps(
    registered_consumers: set[str],
    lineage_upstream_map: dict[str, set[str]],
) -> list[str]:
    """Identify declared serving/consumer assets lacking registered upstream UC lineage."""
    gaps: list[str] = []
    for asset in sorted(registered_consumers):
        if not lineage_upstream_map.get(asset):
            gaps.append(asset)
    return gaps
```

Passing `registered_consumers = {"f1_prod.serving.dashboard_championship", "ext.excel.driver_scorecard"}` flags `ext.excel.driver_scorecard` immediately because its unmanaged CSV export hop broke the lineage graph.

### 3. Five Structural Lineage Blind Spots and Remediation

1. **Manual local exports (pandas -> CSV -> Excel):** Breaks lineage outside Unity Catalog. *Fix:* Replace the CSV export with a governed Gold view queried live via Databricks SQL / Power BI / Excel ODBC connector, or shared via **Delta Sharing**.
1. **Legacy `/mnt/` DBFS mounts or raw `abfss://` path reads:** Bypasses table-level lineage tracking. *Fix:* Reference exclusively registered three-level Unity Catalog tables and Volumes.
1. **Opaque Python UDFs unpacking JSON blobs dynamically:** Preserves table edges but hides column-level derivations. *Fix:* Use native Spark SQL / PySpark expressions (`from_json`, `get_json_object`, Variant) so Catalyst exposes column lineage.
1. **Unmanaged temporary staging folders between jobs:** Severs Bronze-to-Gold continuity. *Fix:* Use managed Unity Catalog tables or Lakeflow Declarative Pipelines temporary views.
1. **Downstream BI local imports:** Lineage stops at the Databricks SQL query boundary unless federated into an enterprise catalogue (for example, Microsoft Purview).

### Extension: Unity Catalog System-Table Impact Query (`DATABRICKS_WORKSPACE`)

```sql
SELECT
    source_table_full_name,
    source_column_name,
    target_table_full_name,
    target_column_name,
    entity_type,
    MAX(event_time) AS last_seen_utc
FROM system.access.column_lineage
WHERE (source_table_full_name = 'f1_prod.bronze.results' AND source_column_name = 'points')
   OR (source_table_full_name = 'f1_prod.bronze.lap_times' AND source_column_name = 'milliseconds')
  AND event_date >= current_date() - INTERVAL 30 DAYS
GROUP BY ALL
ORDER BY source_table_full_name, target_table_full_name;
```
