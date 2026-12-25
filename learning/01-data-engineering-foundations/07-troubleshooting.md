# 07 — Troubleshooting: Foundational Failure Modes and Diagnostics

Most chronic data platform incidents trace back to foundational design errors rather than obscure Spark bugs. This troubleshooting guide maps recurring production symptoms to root causes, diagnostic evidence, and structural resolutions.

## 1. Failure Mode Quick-Reference Matrix

| Symptom                                                                                  | Most Likely Root Cause                                                                                | First Diagnostic Check                                                                                           | Structural Fix                                                                                                                         |
| ---------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| Downstream BI dashboards silently show 0 or `NULL` KPIs whilst jobs report `SUCCEEDED`.  | Silent semantic drift (unit/enum change) or missing fail-closed reconciliation gate.                  | Compare Bronze raw counts/sums against Silver accepted and Gold totals; inspect `quarantine` ratio.              | Add value-range/enum rules to Data Contract and enforce fail-closed publication gate.                                                  |
| Upstream service refactor breaks 14 downstream jobs overnight.                           | Direct coupling to operational tables without a Data Contract or lineage impact check.                | Query downstream lineage (`system.access.table_lineage` / lineage graph) from broken source table.               | Establish formal Data Contract with SemVer expand-and-contract versioning and CI schema checks.                                        |
| Finance or engineering audit cannot explain where a reported KPI number came from.       | Lineage gap caused by unmanaged path hops, manual exports, or overwritten Bronze tables.              | Inspect `DESCRIBE HISTORY` and `system.access.table_lineage` for disconnected edges; check Bronze retention.     | Route all reads/writes through Unity Catalog tables, persist `_source_file`/`_batch_id` metadata, keep Bronze immutable.               |
| Streaming KPIs under-report totals compared to daily batch reconciliation.               | Event-time watermark too tight for delayed devices/networks; late events silently dropped.            | Compare event-time vs ingest-time lag distribution (`p95`/`p99`) against configured watermark duration.          | Widen watermark based on observed lag percentiles, capture late side-outputs, or run an incremental Delta `MERGE` reconciliation pass. |
| Production OLTP application slows down or hits lock timeouts every morning at 02:00 UTC. | Analytical extraction running full-table unindexed scans directly against the primary OLTP database.  | Check OLTP active queries, lock waits, and extraction job start timestamps.                                      | Switch to log-based CDC (or read-replica incremental watermark extracts) feeding Bronze via ELT.                                       |
| Access error (`PERMISSION_DENIED` or storage timeout) on a Databricks table read.        | Misdiagnosed boundary: confusing workspace login, Unity Catalog grant, Azure RBAC, or VNet firewall.  | Inspect exact error class (UC privilege error vs ADLS `403 AuthorizationPermissionMismatch` vs TCP timeout).     | Isolate and fix the exact failed layer without loosening unrelated permissions or toggling public storage access.                      |
| Pipeline passed local CI tests but fails immediately on Azure Databricks deployment.     | Evidence overclaim: treating `locally validated` Python/SQLite checks as `cloud validated` readiness. | Compare local vs target DBR runtime versions, ANSI SQL mode, Unity Catalog naming, and service-principal grants. | Maintain explicit evidence tiers; add a staging workspace integration run before production promotion.                                 |

## 2. Diagnostic Workflows

### Scenario A: Upstream Schema Contract Break and Silent Degradation

**Symptom:** An automotive battery telemetry pipeline ingests daily JSON drops. After a vehicle firmware release, `pack_temp_c` changes from float Celsius (`34.2`) to string with units (`"34.2 C"`), and a new field `cell_imbalance_mv` appears. If an ingestion job has permissive casting (legacy non-ANSI mode) and blind `mergeSchema=true`, Spark silently casts `"34.2 C"` to `NULL`, and the Gold fleet dashboard reports artificially low average battery temperatures whilst every Lakeflow Job stays green.

**Diagnostic steps:**

1. Inspect `spark.sql.ansi.enabled` on the job compute — if `false`, invalid casts silently produced `NULL`.
1. Inspect `DESCRIBE HISTORY silver.battery_telemetry` to see if `mergeSchema` altered the table schema unexpectedly.
1. Measure null-rate jump on `pack_temp_c` across recent `ingestion_batch_id` partitions.

**Resolution:**

- Enable ANSI SQL mode (`spark.sql.ansi.enabled = true`) or enforce explicit contract validation before writing to Silver.
- Capture malformed payloads in Bronze (`_rescued_data` with Auto Loader or raw payload column), route failing records to `quarantine.battery_telemetry` with reason code `INVALID_TYPE_PACK_TEMP_C`, and trigger a **fail-closed publication gate** when the quarantine ratio breaches the contract threshold (for example, `> 5%`).

### Scenario B: Diagnosing a Broken Lineage Chain

**Symptom:** A Formula 1 executive dashboard (`Constructor Dominance`) displays outdated numbers for the latest race weekend, yet the Gold dashboard refresh job reported success.

**Diagnostic steps:**

1. Traverse upstream lineage from the dashboard's backing Gold view to identify all upstream Gold, Silver, and Bronze tables.
1. Check `DESCRIBE HISTORY` on each upstream table to locate the exact hop where the latest `race_id` stopped advancing.
1. Look for **lineage gaps**:
   - Did an analyst point the dashboard at a cloned legacy table or personal scratch schema?
   - Did an intermediate notebook write to a raw `abfss://` path instead of a registered Unity Catalog table?
   - Was a Gold table refreshed on a fixed cron schedule *before* the upstream Silver job finished (missing task dependency in Lakeflow Jobs)?

**Resolution:**

- Replace cron-guessed timing with explicit DAG task dependencies or table-update triggers in **Lakeflow Jobs** (or declarative dependencies in **Lakeflow Declarative Pipelines**).
- Repoint dashboards exclusively to governed Gold Data Products owned by a domain group in Unity Catalog.

### Scenario C: Separating Cloud Network, Azure RBAC, and Unity Catalog Access Failures

A common troubleshooting mistake on Azure Databricks is reacting to any access error by granting broad admin roles or opening storage firewalls to public networks. Always classify the error across four isolated layers:

```mermaid
flowchart TD
    ERR["Access or Read Failure on Table"] --> L1{"Can user log into Workspace?"}
    L1 -- "No" --> FIX1["Entra ID / Workspace Entitlement Issue"]
    L1 -- "Yes" --> L2{"Error mentions UC privilege (USE CATALOG / USE SCHEMA / SELECT)?"}
    L2 -- "Yes" --> FIX2["Unity Catalog Grant Issue (Check Catalog, Schema, and Table Grants)"]
    L2 -- "No" --> L3{"Error mentions ADLS 403 / AuthorizationPermissionMismatch?"}
    L3 -- "Yes" --> FIX3["Azure RBAC / Access Connector Managed Identity Issue"]
    L3 -- "No" --> L4{"TCP Timeout / DNS / Firewall 403 Network Rule?"}
    L4 -- "Yes" --> FIX4["Azure VNet / Private Endpoint / Storage Firewall Issue"]
    L4 -- "No" --> FIX5["Inspect Compute Access Mode (Standard vs Dedicated) and Runtime Logs"]
```

### Scenario D: Batch versus Streaming Reconciliation Mismatch

**Symptom:** A factory IoT monitoring dashboard powered by a micro-batch stream reports `1,142` machine fault alerts for a shift, whereas the overnight batch reconciliation table reports `1,205` alerts for the same shift.

**Diagnostic steps:**

1. Extract the 63 missing `event_id` records by anti-joining the streaming Gold table against the batch reconciliation table.
1. Compute `lag_seconds = ingested_at_utc - event_time_utc` for those 63 records.
1. Compare observed lag against the stream's watermark setting (for example, `30 seconds`). If a shop-floor PLC buffered events during a 2-minute network drop, those events arrived past the watermark and were discarded by stateful streaming aggregation.

**Resolution:**

- Either tune the streaming watermark to cover the observed `p99.9` network buffering delay (accepting slightly higher state memory and window closure latency), **or** combine a low-latency streaming operational view with an authoritative idempotent Delta `MERGE` batch/micro-batch reconciliation layer — and explicitly document the SLA semantics ("provisional real-time" vs "reconciled shift total") in the Data Product contract.

### Scenario E: Reconciling Local Evidence versus Cloud Behaviour

**Symptom:** A team's local Python + SQLite pipeline runs cleanly in 2 seconds with 100% passing unit tests, so they declare the Databricks migration complete. On first Azure Databricks deployment, the job fails with `AnalysisException` on timestamp casts, runs 15x slower than expected due to tiny JSON files, and triggers a permission denial on external storage.

**Root cause:** Conflating **Tier 2 (`locally validated`)** evidence with **Tier 3 (`cloud validated`)** readiness. Local SQLite/Python validates domain logic, contract rules, and deterministic grains, but cannot exercise distributed file I/O, Spark ANSI casting, Unity Catalog storage credentials, or Azure VNet routing.

**Resolution:**

- Keep fast local tests as the mandatory Tier 2 CI gate for business logic.
- Require an explicit Tier 3 staging workspace validation run (checking Spark query profiles, Unity Catalog grants, and Lakeflow Job execution logs) before signing off production readiness.

In [08-production-scenarios.md](08-production-scenarios.md), we examine five realistic multi-domain production architectures showing how all of these foundational principles work together end to end.
