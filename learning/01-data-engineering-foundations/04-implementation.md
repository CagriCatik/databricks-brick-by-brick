# 04 — Implementation Patterns

This document bridges conceptual foundations to executable engineering patterns. All local patterns below correspond directly to runnable scripts in [examples/README.md](examples/README.md) (`LOCAL_PYTHON`, Python 3.12 standard library). Workspace SQL and PySpark inspection templates are explicitly marked as `DATABRICKS_WORKSPACE` and require an authorised Azure Databricks environment.

## 1. Implementing ETL versus ELT with Replayability (`LOCAL_PYTHON`)

The decisive engineering advantage of **ELT** over destructive **ETL** emerges when a business rule changes retroactively.

Consider a Formula 1 lap-time analytics pipeline where raw timing events include `pit_out_lap` records and provisional penalty flags:

- **ETL approach:** Filters out `pit_out_lap == True` and discards raw `sector_ms` details in flight before writing aggregated driver averages to the target table. If Race Control later updates the rule to include out-laps or requires per-sector pace analysis, historical data is permanently lost unless re-extracted from the source.
- **ELT (Medallion) approach:** Persists every raw record unchanged in **Bronze** with deterministic provenance (`ingestion_batch_id`, `source_file`, `ingested_at_utc`), derives conformed **Silver** records using explicit rules, and materialises **Gold** driver pace tables. When the business rule changes, Silver and Gold are replayed deterministically from Bronze with zero upstream re-extraction.

### Pattern Skeleton

```python
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class BronzeLapRecord:
    batch_id: str
    source_file: str
    race_id: int
    driver_code: str
    lap_number: int
    lap_ms: int
    is_pit_out_lap: bool
    track_limits_deleted: bool


def transform_silver(
    bronze_rows: Iterable[BronzeLapRecord],
    *,
    include_pit_out_laps: bool,
) -> list[dict[str, object]]:
    """Deterministic Bronze -> Silver transformation supporting clean replay."""
    silver: list[dict[str, object]] = []
    for row in bronze_rows:
        if row.track_limits_deleted or row.lap_ms <= 0:
            continue
        if not include_pit_out_laps and row.is_pit_out_lap:
            continue
        silver.append(
            {
                "race_id": row.race_id,
                "driver_code": row.driver_code.upper(),
                "lap_number": row.lap_number,
                "lap_seconds": round(row.lap_ms / 1000.0, 3),
                "source_batch_id": row.batch_id,
            }
        )
    return silver
```

See the complete runnable comparison in [examples/01-etl-vs-elt-pipeline.py](examples/01-etl-vs-elt-pipeline.py).

## 2. Machine-Readable Data Contracts and Fail-Closed Publication Gates (`LOCAL_PYTHON`)

Rather than scattering implicit `if` statements across notebooks, define each dataset's **Data Contract** declaratively and enforce it through a reusable validator that splits records into **Silver (accepted)** and **Quarantine (rejected)**, followed by an independent **reconciliation gate** before Gold publication.

### Declarative Contract Definition (JSON / YAML Structure)

```json
{
  "contract_id": "automotive_battery_telemetry",
  "version": "1.1.0",
  "owner_group": "powertrain-data-engineering",
  "grain": ["vehicle_id", "recorded_at_utc"],
  "max_quarantine_ratio": 0.15,
  "columns": {
    "vehicle_id": {"type": "str", "nullable": false, "prefix": "VEH-"},
    "recorded_at_utc": {"type": "iso_utc", "nullable": false},
    "pack_temp_c": {"type": "float", "nullable": false, "min": -40.0, "max": 120.0},
    "state_of_charge_pct": {"type": "float", "nullable": false, "min": 0.0, "max": 100.0},
    "status_code": {"type": "str", "nullable": false, "allowed": ["OK", "WARN", "FAULT"]}
  }
}
```

### Fail-Closed Gate Semantics

A **fail-closed publication gate** guarantees that downstream Gold serving tables are **not** overwritten or promoted if any control fails:

1. **Row-level contract check:** Every record failing type, nullability, range, enum, or primary-key uniqueness checks is routed to `quarantine` with an explicit list of `violation_codes`.
1. **Conservation invariant:** `len(accepted) + len(quarantined) == len(raw)` — zero silent row drops.
1. **Quality threshold check:** If `len(quarantined) / len(raw) > max_quarantine_ratio`, the gate blocks Gold publication and emits a structured failure alert instead of silently publishing degraded KPIs.

See the complete executable implementation in [examples/02-data-contract-validator.py](examples/02-data-contract-validator.py).

## 3. Table- and Column-Level Data Lineage Graph (`LOCAL_PYTHON`)

Even before deploying to Unity Catalog, data engineers should model lineage as a **Directed Acyclic Graph (DAG)** of dataset nodes and column-level transformation edges. This enables two critical automated queries:

- **Upstream root-cause tracing (`trace_upstream`):** Given a broken Gold metric column (for example, `gold.fleet_trip_kpis.avg_energy_kwh_per_100km`), recursively traverse all upstream Silver and Bronze columns and transformations that contributed to it.
- **Downstream impact analysis (`trace_downstream`):** Given a proposed breaking change on a source column (for example, renaming `bronze.can_frames.pack_voltage_mv`), return every impacted downstream Silver table, Gold KPI table, dashboard, and ML feature view before merging the PR.

```python
from collections import defaultdict, deque


def traverse_graph(
    adjacency: dict[str, set[str]],
    start_node: str,
) -> list[str]:
    visited: set[str] = set()
    order: list[str] = []
    queue: deque[str] = deque([start_node])
    while queue:
        current = queue.popleft()
        for neighbour in sorted(adjacency.get(current, ())):
            if neighbour not in visited:
                visited.add(neighbour)
                order.append(neighbour)
                queue.append(neighbour)
    return order
```

See the full table- and column-level lineage engine in [examples/03-lineage-tracker.py](examples/03-lineage-tracker.py).

## 4. Batch versus Event-Time Micro-Batch Streaming Simulation (`LOCAL_PYTHON`)

To build intuition for batch versus streaming trade-offs without provisioning a Kafka cluster, simulate an IoT manufacturing sensor stream containing both on-time and late-arriving events (for example, a factory PLC buffering readings during a 90-second Wi-Fi drop):

- **Batch mode (hourly cutoff):** Processes all records arriving before the hourly cut-off together; delivers high completeness (captures all late records within the hour) but incurs high visibility latency (up to 60 minutes).
- **Micro-batch streaming with watermark:** Processes events every 10 seconds with a 30-second event-time watermark (`watermark = max_event_time_seen - 30s`). On-time readings surface within seconds, whilst readings arriving 90 seconds late fall behind the watermark and are either dropped (incomplete window) or routed to a late-event correction side-output.

See [examples/04-batch-vs-streaming-simulator.py](examples/04-batch-vs-streaming-simulator.py) to execute and quantify this exact trade-off.

## 5. Read-Only Databricks Workspace Inspection Templates (`DATABRICKS_WORKSPACE`)

When onboarding onto an existing Azure Databricks workspace — or returning to one after months away — run **read-only** inspection commands first to verify runtime versions, SQL strictness, active identity, Unity Catalog namespaces, and Delta table history before modifying any code or data.

### PySpark Runtime and Configuration Inspection

```python
# Run inside an authorised Databricks notebook or Databricks Connect session
print(f"Apache Spark version: {spark.version}")

diagnostic_keys = [
    "spark.sql.ansi.enabled",
    "spark.sql.session.timeZone",
    "spark.sql.adaptive.enabled",
    "spark.sql.shuffle.partitions",
    "spark.databricks.clusterUsageTags.sparkVersion",
]

for key in diagnostic_keys:
    value = spark.conf.get(key, "<not set>")
    print(f"{key} = {value}")
```

Why these five settings matter immediately:

- `spark.sql.ansi.enabled`: Determines whether invalid casts and arithmetic overflows throw errors (ANSI standard, default in Spark 4.0 / DBR 17.3 LTS) or silently return `NULL` (legacy Spark 3.x behaviour).
- `spark.sql.session.timeZone`: Controls timestamp parsing and display; production pipelines should standardise on `UTC`.
- `spark.sql.adaptive.enabled`: Confirms Adaptive Query Execution (AQE) is active for dynamic partition coalescing and skew handling.
- `spark.sql.shuffle.partitions`: Reveals whether shuffle parallelism is auto-tuned or pinned to an inappropriate static value (such as the legacy default `200`).
- `sparkVersion`: Identifies the exact Databricks Runtime LTS version (for example, `15.4 LTS`, `16.4 LTS`, or `17.3 LTS`).

### Unity Catalog and Delta Lake Read-Only SQL Inspection

```sql
-- Verify current governance context and authenticated principal
SELECT current_catalog(), current_schema(), current_user();

-- Enumerate accessible catalogues and schemas (replace with authorised sandbox names)
SHOW CATALOGS;
SHOW SCHEMAS IN f1_dev;

-- Inspect physical table metadata, format, clustering, and storage location
DESCRIBE DETAIL f1_dev.silver.lap_times;

-- Review the last 5 ACID commits, operations, and user/job provenance
DESCRIBE HISTORY f1_dev.silver.lap_times LIMIT 5;
```

### Programmatic Lineage Inspection via Unity Catalog System Tables

When authorised by an account administrator to query the `system` catalog, teams audit cross-workspace lineage programmatically rather than clicking manually through UI screens:

```sql
-- Downstream consumers of a Silver table over the last 30 days
SELECT
    source_table_full_name,
    target_table_full_name,
    entity_type,
    COUNT(DISTINCT event_id) AS lineage_events,
    MAX(event_time) AS last_observed_utc
FROM system.access.table_lineage
WHERE source_table_full_name = 'f1_prod.silver.lap_times'
  AND event_date >= current_date() - INTERVAL 30 DAYS
GROUP BY source_table_full_name, target_table_full_name, entity_type
ORDER BY last_observed_utc DESC;
```

## 6. Bridging Local Prototypes to Azure Databricks Production

Do not rewrite business logic from scratch when moving from a local prototype (`LOCAL_PYTHON` / `LOCAL_SQL`) to Azure Databricks (`DATABRICKS_WORKSPACE`):

1. **Keep pure domain rules decoupled from I/O:** Validation schemas, contract definitions, unit conversions, and reconciliation thresholds should live in importable Python modules or YAML specifications testable offline with `pytest`.
1. **Swap only the execution and storage adapters:** Replace local JSONL/SQLite readers and writers with Delta Lake / PySpark `DataFrameReader`/`DataFrameWriter` or **Lakeflow Declarative Pipelines** (`from pyspark import pipelines as dp`).
1. **Preserve identical invariants:** Run the same reconciliation checks (row conservation, key uniqueness, signed totals, quarantine ratio gate) in both local CI tests and cloud Lakeflow Jobs, whilst documenting clearly whether evidence is `locally validated` or `cloud validated`.

In [05-advanced-topics.md](05-advanced-topics.md), we examine the internal mechanics and subtle edge cases that separate textbook diagrams from resilient production platforms.
