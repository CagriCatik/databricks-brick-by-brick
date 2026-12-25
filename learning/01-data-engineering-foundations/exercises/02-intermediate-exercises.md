# Intermediate Exercises — Chapter 01: Data Engineering Foundations

______________________________________________________________________

## Exercise 2.1 (Failure-Oriented): Schema and Silent Semantic Contract Break

### Problem Statement

An automotive battery telemetry pipeline uses the contract structure from [../examples/02-data-contract-validator.py](../examples/02-data-contract-validator.py). Overnight, an upstream vehicle logger firmware update introduces **three simultaneous regressions**:

1. A **silent semantic drift**: `pack_temp_c` switches from Celsius to Fahrenheit (`98.6`–`212.0` °F, breaching normal operating bounds or distorting fleet averages).
1. A **timezone drift**: `recorded_at_utc` drops the trailing `Z` offset and emits local European time (`"2026-06-17T12:00:00"`).
1. A **breaking enum addition**: `status_code` introduces `"THERMAL_RUNAWAY"` without prior consumer coordination.

Extend the Data Contract validator (locally in Python) so that:

- Non-UTC timestamps are rejected with `INVALID_ISO_UTC:recorded_at_utc`.
- Suspicious temperature readings (`> 85.0` °C for passenger EV packs) or unknown status codes are quarantined with explicit reason codes.
- Any single `"THERMAL_RUNAWAY"` or safety-critical status anomaly triggers a **zero-tolerance fail-closed gate** even if the overall quarantine ratio is below `25%`.

### Learning Objective

Engineer runtime Data Contract enforcement that catches silent semantic drift and enforces domain-aware fail-closed publication gates.

### Input Dataset / Starting Configuration

Start from [../examples/02-data-contract-validator.py](../examples/02-data-contract-validator.py) and construct a hostile test batch of 10 vehicle readings containing:

- 7 valid readings (`pack_temp_c` between `25.0` and `45.0`).
- 1 reading with local timestamp `"2026-06-17T12:00:00"` (no `Z`).
- 1 reading with `pack_temp_c = 195.0` (Fahrenheit unit drift).
- 1 reading with `status_code = "THERMAL_RUNAWAY"`.

### Constraints

- Use Python 3.12 standard library only (`LOCAL_PYTHON`).
- Maintain strict conservation: `len(accepted) + len(quarantined) == len(raw)`.
- Do not modify the original example script in place; write your modified test locally or compare against the solution.

### Expected Result

- `Raw = 10`, `Accepted = 7`, `Quarantined = 3`.
- Even though `3/10` vs a relaxed ratio or `1/10` critical defect might normally pass a naive percentage threshold, the gate returns `publication_gate_passed = False` with a clear critical-violation reason.

### Acceptance Criteria

- All three hostile defect classes produce distinct, deterministic violation codes.
- Conservation invariant passes via `assert`.
- Fail-closed gate blocks Gold publication on either ratio breach OR presence of a critical/unregistered safety enum.

### Optional Extension Tasks

- Propose the SemVer contract version bump (`MAJOR`, `MINOR`, or `PATCH`) and expand-and-contract migration plan needed to legitimately add `"THERMAL_RUNAWAY"` to the contract v2.

______________________________________________________________________

## Exercise 2.2: ETL versus ELT Rule-Change Replayability Audit

### Problem Statement

A Formula 1 analytics team initially built a destructive **ETL** script that filters out `lap_number == 1` (standing start lap) and `is_pit_out_lap == True` before storing driver race averages in a reporting table. Six months later, the Race Strategy team requests two retroactive analyses across the full season:

1. Average standing-start Lap 1 time per driver (`lap_number == 1`).
1. Average pit-out lap warm-up pace per driver (`is_pit_out_lap == True`).

Using [../examples/01-etl-vs-elt-pipeline.py](../examples/01-etl-vs-elt-pipeline.py) as your starting point, demonstrate why the ETL pipeline cannot answer either question without upstream re-extraction, and implement a second Gold serving table (`gold_pit_out_pace`) replayed solely from the immutable Bronze table.

### Learning Objective

Prove operationally how immutable Bronze persistence decouples raw ingestion from evolving downstream analytical requirements.

### Input Dataset / Starting Configuration

The 12 synthetic Formula 1 lap records in `generate_synthetic_f1_laps()` inside [../examples/01-etl-vs-elt-pipeline.py](../examples/01-etl-vs-elt-pipeline.py).

### Constraints

- Do not mutate Bronze records during Silver/Gold replay.
- Exclude corrupt negative lap durations (`lap_ms <= 0`) and track-limits deleted laps (`track_limits_deleted == True`).
- Preserve source provenance (`ingestion_batch_id`) in Silver records.

### Expected Result

A Python function `build_pit_out_gold(bronze_table)` producing deterministic pit-out lap averages per driver (`LEC: 1 lap / 95.300s`, `NOR: 2 laps / 95.450s`, `VER: 2 laps / 95.350s`) alongside an explanation of when lightweight pre-load **EtLT** masking is still justified.

### Acceptance Criteria

- Bronze row count remains `12` before and after replay.
- `gold_pit_out_pace` matches exact expected driver averages to 3 decimal places.
- Identifies at least two scenarios where pre-load transformation (ETL / EtLT) is mandatory despite ELT's replayability advantages.

### Optional Extension Tasks

- Add a deterministic deduplication step in Silver handling duplicate `(race_id, driver_code, lap_number)` rows ingested across two overlapping batches (`batch_001` and `batch_002`), keeping the latest `ingested_at_utc`.

______________________________________________________________________

## Exercise 2.3 (Failure-Oriented): Lineage Gap Detection and Breaking-Change Impact Analysis

### Problem Statement

An upstream Formula 1 results feed plans to rename `f1_prod.bronze.results.points` to `f1_prod.bronze.results.awarded_points` and drop `f1_prod.bronze.lap_times.milliseconds`. Meanwhile, an analyst complains that a newly created external spreadsheet dashboard (`ext.excel.driver_scorecard`) was missed during the previous schema migration and broke in production.

Using [../examples/03-lineage-tracker.py](../examples/03-lineage-tracker.py):

1. Register an additional broken/disconnected lineage scenario (an unmanaged CSV export hop between `f1_prod.silver.lap_times` and `ext.excel.driver_scorecard` that does not register a Unity Catalog table edge).
1. Add a method `detect_orphan_nodes()` or `audit_lineage_gaps()` that flags assets with zero registered upstream provenance or unmanaged external path hops.
1. Run a full downstream impact analysis for both proposed column removals and produce a consumer notification list.

### Learning Objective

Use programmatic table- and column-level lineage for safe change management and identify architectural blind spots where automated Unity Catalog lineage breaks.

### Input Dataset / Starting Configuration

The `LineageRegistry` graph from [../examples/03-lineage-tracker.py](../examples/03-lineage-tracker.py).

### Constraints

- Use Python 3.12 standard library (`LOCAL_PYTHON`).
- Identify both directly impacted Silver tables and transitively impacted Gold/Serving/ML assets.

### Expected Result

1. Complete list of all assets impacted by renaming `bronze.results.points` (5 assets) and dropping `bronze.lap_times.milliseconds` (3 assets: `silver.lap_times`, `gold.driver_pace_kpis`, `ml.race_strategy_features`).
1. Identification of the 5 structural lineage blind spots in Azure Databricks (unmanaged `abfss://` paths, manual pandas/CSV exports, opaque UDFs, temporary unmanaged files, external BI extracts) and how to remediate the Excel scorecard gap.

### Acceptance Criteria

- Programmatic BFS impact analysis returns exact transitive dependents for both source columns.
- Remediation plan replaces the unmanaged CSV export with a governed Unity Catalog Gold view or Databricks SQL / Delta Sharing consumer path.

### Optional Extension Tasks

- Write the Unity Catalog `system.access.table_lineage` SQL query that an engineer would execute in an Azure Databricks workspace to run this same impact check over the last 30 days.
