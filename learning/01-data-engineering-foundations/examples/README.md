# Practical Examples — Chapter 01: Data Engineering Foundations

All practical examples in this directory are deterministic, self-contained scripts classified using the curriculum environment taxonomy. They execute completely offline using Python 3 standard library modules only — no Azure subscription, Databricks workspace, or external packages are required.

## Examples Summary

| Script                                                                   | Environment Tag | Core Concept Demonstrated                                                                                 | Validation Status                                 |
| ------------------------------------------------------------------------ | --------------- | --------------------------------------------------------------------------------------------------------- | ------------------------------------------------- |
| [01-etl-vs-elt-pipeline.py](01-etl-vs-elt-pipeline.py)                   | `LOCAL_PYTHON`  | Destructive ETL vs immutable-Bronze ELT replayability on Formula 1 lap times                              | `locally validated` (Python 3.12.10, exit code 0) |
| [02-data-contract-validator.py](02-data-contract-validator.py)           | `LOCAL_PYTHON`  | Declarative Data Contract validation, Quarantine routing, and fail-closed Gold publication gate           | `locally validated` (Python 3.12.10, exit code 0) |
| [03-lineage-tracker.py](03-lineage-tracker.py)                           | `LOCAL_PYTHON`  | Table- and column-level lineage DAG supporting downstream impact analysis and upstream root-cause tracing | `locally validated` (Python 3.12.10, exit code 0) |
| [04-batch-vs-streaming-simulator.py](04-batch-vs-streaming-simulator.py) | `LOCAL_PYTHON`  | Hourly batch vs event-time micro-batch streaming with tight vs calibrated watermarks on IoT shift events  | `locally validated` (Python 3.12.10, exit code 0) |

______________________________________________________________________

## Example 01 — ETL versus ELT Pipeline and Replayability

- **File:** [01-etl-vs-elt-pipeline.py](01-etl-vs-elt-pipeline.py)

- **Environment Tag:** `LOCAL_PYTHON`

- **Required Software:** Python 3

- **Dependencies:** Python standard library only (`collections`, `dataclasses`, `statistics`)

- **Supported Versions:** Python 3.10+ (validated on Python 3.12.10)

- **Installation Commands:** None required (`python --version` to verify interpreter).

- **Execution Command:**

  ```text
  python learning/01-data-engineering-foundations/examples/01-etl-vs-elt-pipeline.py
  ```

- **Input Data:** Deterministic in-memory synthetic dataset of 12 Formula 1 lap timing events across three drivers (`VER`, `NOR`, `LEC`), including normal flying laps, pit-out laps, a track-limits deleted lap, and one corrupt negative duration (`-100` ms).

- **Expected Output:**

  - Under Rule v1 (exclude pit-out laps), both ETL and ELT produce identical Gold metrics (`LEC: 1 lap / 81.750s`, `NOR: 2 laps / 81.455s`, `VER: 2 laps / 81.300s`), whilst ELT preserves all 12 raw rows in Bronze and isolates 1 corrupt row (`NON_POSITIVE_LAP_MS`) in Quarantine.
  - Under Rule v2 (include pit-out laps), ETL cannot replay because raw pit-out records were discarded before loading, whereas ELT replays cleanly from immutable Bronze to produce updated Gold averages (`Silver=10`, `Quarantine=1`: `LEC: 2 laps / 88.525s`, `NOR: 4 laps / 88.453s`, `VER: 4 laps / 88.325s`).

- **Required Permissions:** Standard local user execution only.

- **Expected Side Effects:** None (purely in-memory execution; prints structured output to `stdout`).

- **Cleanup Instructions:** No files or state created; no cleanup needed.

______________________________________________________________________

## Example 02 — Data Contract Validator and Fail-Closed Publication Gate

- **File:** [02-data-contract-validator.py](02-data-contract-validator.py)

- **Environment Tag:** `LOCAL_PYTHON`

- **Required Software:** Python 3

- **Dependencies:** Python standard library only (`collections`, `dataclasses`, `datetime`, `typing`)

- **Supported Versions:** Python 3.10+ (validated on Python 3.12.10)

- **Installation Commands:** None required.

- **Execution Command:**

  ```text
  python learning/01-data-engineering-foundations/examples/02-data-contract-validator.py
  ```

- **Input Data:** Three deterministic in-memory synthetic batches:

  - *Batch A (Automotive Battery Telemetry):* 5 readings including 1 unknown enum status (`UNKNOWN_FW`).
  - *Batch B (Automotive Firmware Regression):* 4 readings including millivolt silent semantic unit drift (`402100.0` V), string-typed temperature (`"35.1 C"`), and a duplicate primary key.
  - *Batch C (Financial Payment Settlement):* 5 integer minor-unit transactions across `EUR`, `USD`, `CHF`, and invalid currency `XXX`.

- **Expected Output:**

  - Batch A: `Raw=5 | Accepted=4 | Quarantined=1`, Gold Publication Gate `OPEN — PASS (20.0% <= 25.0%)`.
  - Batch B: `Raw=4 | Accepted=1 | Quarantined=3`, Gold Publication Gate `BLOCKED — QUARANTINE_RATIO_EXCEEDED (75.0% > 25.0%)`, listing `ABOVE_MAX`, `INVALID_TYPE`, and `DUPLICATE_PRIMARY_KEY` violations.
  - Batch C: `Raw=5 | Accepted=4 | Quarantined=1`, Gold Publication Gate `OPEN`, with exact signed-cent totals per `(month, currency)` (`CHF=4500`, `EUR=10000`, `USD=8000`).

- **Required Permissions:** Standard local user execution only.

- **Expected Side Effects:** None (in-memory only).

- **Cleanup Instructions:** None needed.

______________________________________________________________________

## Example 03 — Table- and Column-Level Data Lineage Tracker

- **File:** [03-lineage-tracker.py](03-lineage-tracker.py)

- **Environment Tag:** `LOCAL_PYTHON`

- **Required Software:** Python 3

- **Dependencies:** Python standard library only (`collections`, `dataclasses`)

- **Supported Versions:** Python 3.10+ (validated on Python 3.12.10)

- **Installation Commands:** None required.

- **Execution Command:**

  ```text
  python learning/01-data-engineering-foundations/examples/03-lineage-tracker.py
  ```

- **Input Data:** Deterministic in-memory Formula 1 Medallion lineage graph spanning 12 directed column-level transformation edges across Bronze, Silver, Gold, AI/BI Dashboard, Genie semantic views, and ML feature tables.

- **Expected Output:**

  - Impact analysis on `f1_prod.bronze.results.points` identifies 5 downstream assets (`silver.race_results`, `gold.constructor_standings`, `gold.driver_dominance`, `serving.dashboard_championship`, `serving.genie_f1_analytics`) and all 5 dependent column expressions.
  - Upstream root-cause trace from `f1_prod.serving.dashboard_championship.kpi_team_points` resolves the exact 3-hop chain back to `f1_prod.bronze.results.points`.

- **Required Permissions:** Standard local user execution only.

- **Expected Side Effects:** None (in-memory only).

- **Cleanup Instructions:** None needed.

______________________________________________________________________

## Example 04 — Batch versus Event-Time Micro-Batch Streaming Simulator

- **File:** [04-batch-vs-streaming-simulator.py](04-batch-vs-streaming-simulator.py)

- **Environment Tag:** `LOCAL_PYTHON`

- **Required Software:** Python 3

- **Dependencies:** Python standard library only (`dataclasses`, `statistics`)

- **Supported Versions:** Python 3.10+ (validated on Python 3.12.10)

- **Installation Commands:** None required.

- **Execution Command:**

  ```text
  python learning/01-data-engineering-foundations/examples/04-batch-vs-streaming-simulator.py
  ```

- **Input Data:** Deterministic 1-hour manufacturing PLC event sequence (10 events, 8 ground-truth fault alerts) including a 90–100s shop-floor Wi-Fi buffer delay (`EVT-05`, `EVT-06`) and a severe 230s outage event (`EVT-09`).

- **Expected Output:**

  - Hourly Batch (`t=3600s`): `Captured=10/10 | Faults=8/8 | Dropped Late=0 | Avg Visibility Latency=3323s`.
  - Micro-Batch Streaming (`trigger=15s`, tight `watermark=30s`): `Captured=7/10 | Faults=5/8 | Dropped Late=3 ['EVT-05', 'EVT-06', 'EVT-09'] | Avg Visibility Latency=13.6s`.
  - Micro-Batch Streaming (`trigger=15s`, calibrated `watermark=120s`): `Captured=9/10 | Faults=7/8 | Dropped Late=1 ['EVT-09'] | Avg Visibility Latency=33.3s`.

- **Required Permissions:** Standard local user execution only.

- **Expected Side Effects:** None (in-memory only).

- **Cleanup Instructions:** None needed.
