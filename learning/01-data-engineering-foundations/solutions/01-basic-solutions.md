# Basic Solutions — Chapter 01: Data Engineering Foundations

______________________________________________________________________

## Solution 1.1: Medallion Flow, Layer Grains, and Publication Gate Design

### 1. End-to-End Medallion Flow with Fail-Closed Publication Gate

```mermaid
flowchart TD
    LND["Landing Volume (Raw Payment JSONL)"] --> BRZ["Bronze (Raw Immutable + batch_id, row_id)"]
    BRZ --> VAL["Silver Contract Validation & Dedup"]
    VAL -- "Valid (200 rows)" --> SLV["Silver Accepted (Unique tx_id, Integer Cents)"]
    VAL -- "Invalid / XXX / Dup (12 rows)" --> QRT["Quarantine (Defect Payload + Violation Codes)"]
    SLV --> STG["Staged Gold Candidate (month, currency)"]
    BRZ -. "Source Counts & Sums" .-> REC["Independent Reconciliation Gate"]
    SLV -. "Accepted Counts & Sums" .-> REC
    QRT -. "Quarantined Counts" .-> REC
    STG -. "Candidate Totals" .-> REC
    REC -- "ALL CONTROLS PASS" --> GLD["Published Gold (Monthly Settlement Totals)"]
    REC -- "ANY CONTROL FAILS" --> BLK["BLOCKED + Alert (Previous Gold Unchanged)"]
```

### 2. Explicit Layer Grains and Keys

| Layer                                              | Logical Grain (1 Row Represents)                             | Keys & Constraints                                                                                                                                                |
| -------------------------------------------------- | ------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Bronze (`bronze.payment_events`)**               | One raw input record: `(batch_id, row_id)`.                  | Technical key: `(batch_id, row_id)`; business key carried verbatim: `tx_id`. Immutable append-only with `_source_file` and `_ingested_at_utc`.                    |
| **Silver (`silver.payment_transactions`)**         | One validated, deduplicated business transaction: `(tx_id)`. | Primary key: unique `tx_id`; `currency IN ('EUR', 'USD', 'CHF')`; `signed_cents` stored as `BIGINT` (integer minor units); non-null valid ISO-8601 UTC timestamp. |
| **Quarantine (`quarantine.payment_transactions`)** | One rejected raw record: `(batch_id, row_id)`.               | Preserves full raw payload plus non-empty `violation_codes` array (`INVALID_CURRENCY`, `DUPLICATE_TX_ID`, `NULL_TIMESTAMP`).                                      |
| **Gold (`gold.monthly_currency_settlement`)**      | One monthly net total per currency: `(month, currency)`.     | Primary key: `(month, currency)`; columns: `net_signed_cents BIGINT`, `accepted_tx_count BIGINT`, `reconciled_batch_id STRING`. Never sums across currencies.     |

### 3. Why Writing Gold Before Reconciliation Is a Reliability Defect

In the baseline pattern where Gold is written before reconciliation runs, a failed control (for example, a silent duplication bug, dropped currency, or arithmetic mismatch) still leaves corrupted totals visible to BI dashboards and downstream finance consumers until a human intervenes.

A **fail-closed publication gate** fixes this by:

1. Computing Gold into a staging table or transactional batch candidate.
1. Executing independent reconciliation checks verifying:
   - Conservation: `bronze_count (212) == silver_accepted_count (200) + quarantine_count (12)`.
   - Uniqueness: `COUNT(*) == COUNT(DISTINCT tx_id)` in Silver.
   - Currency sum parity: per-currency `SUM(signed_cents)` in staged Gold equals `SUM(signed_cents)` in Silver accepted (and zero unsupported `XXX` rows leaked into Gold).
   - Quarantine ratio within contract threshold.
1. Promoting/publishing Gold **only** when every check returns `PASS`; otherwise aborting with a high-priority alert so consumers continue seeing the last known-good snapshot.

### Extension: Formula 1 Lap Times Grains

- `bronze.lap_times`: `(ingestion_batch_id, source_file, line_number)` — raw timing record.
- `silver.lap_times`: `(race_id, driver_id, lap_number)` — deduplicated, positive `lap_duration_ms INT`, valid foreign keys.
- `quarantine.lap_times`: `(ingestion_batch_id, source_file, line_number)` — negative/null `lap_ms`, unknown `driver_id`.
- `gold.driver_race_pace`: `(race_id, driver_id)` — clean flying-lap average, median pace, and fastest lap.

______________________________________________________________________

## Solution 1.2: OLTP versus OLAP and Storage Format Selection

| Workload                                                                     | Paradigm                  | Recommended Storage / Format                                                                                                                     | Technical Justification                                                                                                                                                                                               | Rejected Alternative & Why                                                                                                                                                                                           |
| ---------------------------------------------------------------------------- | ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **1. Fleet dispatch mobile backend (4,000 updates/s, \<15 ms SLA)**          | **OLTP**                  | Relational row-store (PostgreSQL / Azure SQL) or operational NoSQL (Cosmos DB).                                                                  | Row-oriented pages with B-tree/point indexes handle high-concurrency single-record reads/writes in single-digit milliseconds.                                                                                         | **Delta Lake:** Columnar files are immutable; 4,000 single-row writes/s causes extreme small-file explosion and optimistic concurrency conflicts.                                                                    |
| **2. Daily raw third-party weather API payloads (nested JSON)**              | **ELT Landing -> Bronze** | **JSON** in a **Unity Catalog Volume** (landing), ingested into **Delta Lake** Bronze (preserving nested structs/Variant or raw payload string). | JSON preserves arbitrary nested structures losslessly on arrival without premature schema mapping; Delta Bronze adds transactional ingestion history.                                                                 | **CSV:** Cannot natively represent deeply nested JSON arrays/structs without brittle flattening and escaping bugs.                                                                                                   |
| **3. Curated 8 TB vehicle telemetry (60 Power BI/SQL users + GDPR erasure)** | **OLAP**                  | **Delta Lake** on ADLS Gen2 (with Liquid Clustering on `vin`/`trip_date` and Deletion Vectors).                                                  | Columnar Parquet compression + min/max data skipping + Photon acceleration give fast BI scans across 8 TB, while ACID `DELETE` + Deletion Vectors satisfy GDPR VIN erasure cleanly without manual partition rewrites. | **Standalone Parquet:** Lacks ACID transactions, time travel, and safe concurrent `DELETE`/updates; GDPR deletion risks partial corrupt overwrites.                                                                  |
| **4. 50,000-vehicle streaming CAN-bus frames into Event Hubs**               | **Streaming Transport**   | **Avro** (with Schema Registry) in transit, written to **Delta Lake** Bronze via Structured Streaming.                                           | Row-oriented compact binary serialisation with embedded schema minimises network payload size and supports strict schema evolution on the wire.                                                                       | **JSON / CSV:** Verbose text encoding inflates cellular/Event Hubs bandwidth and lacks compact binary schema contracts. **Parquet:** Columnar buffering adds latency and is unsuitable for individual wire messages. |

### Extension: External Iceberg-Only Reader

For Workload 3, enable **Delta Lake Uniform (UniForm)** on the Unity Catalog Delta table (verifying runtime and Iceberg client version compatibility) so Delta automatically maintains synchronised Iceberg metadata alongside `_delta_log` without duplicating the 8 TB of Parquet data files — or store natively in **Apache Iceberg** if multi-engine write interoperability is mandatory.

______________________________________________________________________

## Solution 1.3: Applying the Three-Tier Evidence Taxonomy

### 1. Artefact Evidence Classification

| Repository Artefact                                                                             | Evidence Tier                   | Exact Justification                                                                                                                        |
| ----------------------------------------------------------------------------------------------- | ------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| Local Python + SQLite pipeline (`212 raw / 200 accepted / 12 quarantined`, all controls `PASS`) | **`locally validated`**         | Executed deterministically on synthetic fixtures; proves business logic, integer-cent totals, deduplication, and quarantine rules locally. |
| `spark_backend.py` (passing `py_compile`)                                                       | **`code present`**              | Syntactically valid Python exists in Git, but has never been executed on a Spark runtime or against Delta tables.                          |
| `jobs.yml` (`Lakeflow Jobs` definition targeting `finance_prod.gold.monthly_settlement`)        | **`code present`**              | Declarative orchestration config exists in version control, but has never been deployed or triggered in Azure Databricks.                  |
| Production Azure Databricks execution                                                           | **None (0% `cloud validated`)** | Zero cloud run logs, Unity Catalog grants, or system-table observations exist.                                                             |

### 2. Honest Executive Response

> "No — we cannot sign this off as cloud-validated for Monday's production go-live. The domain transformation and reconciliation logic is **locally validated** on synthetic SQLite fixtures (212 raw, 200 accepted, 12 quarantined, all currency checks passing), and the Spark/Lakeflow cloud path is **code present** in Git. However, we have zero **cloud validated** evidence on Azure Databricks. Before go-live, we must execute the Spark/Delta pipeline end-to-end in an authorised staging workspace under service-principal governance."

### 3. Five Verification Steps to Reach `cloud validated`

1. **Deploy via Declarative Automation Bundles** (`databricks bundle validate` and `deploy`) to an authorised staging workspace targeting a staging Unity Catalog namespace (`finance_stg`).
1. **Verify Identity and Network Boundaries:** Execute the Lakeflow Job under its non-human service principal (`run_as`) to verify Unity Catalog grants (`USE CATALOG`, `USE SCHEMA`, `SELECT`, `MODIFY`), ADLS Gen2 Access Connector managed identity RBAC, and private VNet/endpoint connectivity.
1. **Validate Runtime & ANSI Semantics:** Run against the pinned Databricks Runtime LTS (for example, 16.4 LTS or 17.3 LTS) with `spark.sql.ansi.enabled = true`, confirming zero casting or timestamp timezone regressions compared to local SQLite.
1. **Verify Delta ACID & Idempotency:** Re-run the exact same input batch twice and confirm idempotent counts, `DESCRIBE HISTORY` commits, and active fail-closed reconciliation gate behaviour when an intentional defect batch is injected.
1. **Audit Operational Evidence:** Capture Lakeflow Job run IDs, Spark Query Profiles, `system.access.table_lineage` edges, and `system.billing.usage` cost metrics as formal staging sign-off evidence.
