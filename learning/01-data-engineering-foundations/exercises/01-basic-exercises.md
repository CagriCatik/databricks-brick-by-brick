# Basic Exercises — Chapter 01: Data Engineering Foundations

______________________________________________________________________

## Exercise 1.1: Medallion Flow, Layer Grains, and Publication Gate Design

### Problem Statement

You are designing an analytical pipeline for a **synthetic multi-currency payment reconciliation system** (and optionally mapping the same pattern to **Formula 1 lap telemetry**). Raw batches arrive as JSONL files containing `(batch_id, row_id, tx_id, event_date, currency, signed_cents, customer_id)`. Some batches contain duplicate `tx_id` values, null timestamps, and unsupported currency codes (`XXX`). Downstream finance analysts need a monthly currency settlement summary.

Draw the end-to-end Medallion flow (`Landing -> Bronze -> Silver accepted / Quarantine -> Gold -> Reconciliation`), specify the exact logical grain and business keys for Bronze, Silver, and Gold, and identify where a failed reconciliation control must stop publication.

### Learning Objective

Articulate unambiguous table grains, business keys, quarantine separation, and fail-closed publication boundaries before writing transformation code.

### Input Dataset / Starting Configuration

- Sample batch metadata: 2 batches, 20 customers, 100 base rows per batch plus 12 injected defect/duplicate rows (`212` raw rows total; `200` valid across `EUR`, `USD`, `CHF`; `12` invalid including currency `XXX`).
- Baseline behaviour: Gold monthly summary is currently written immediately after Silver, *before* the reconciliation script executes.

### Constraints

- Never sum amounts across different currencies in Gold.
- Monetary values must remain exact integer minor units (`signed_cents`), never floating-point `DOUBLE`.
- Zero silent drops: every raw row must be accounted for in either Silver accepted or Quarantine.

### Expected Result

1. An architecture flow diagram (ASCII or Mermaid) showing Landing, Bronze, Silver, Quarantine, staged Gold, Reconciliation, and published Gold.
1. Explicit grain declarations for Bronze, Silver, Quarantine, and Gold.
1. A written explanation of why writing Gold *before* reconciliation is a reliability defect and how to convert it into a fail-closed publication gate.

### Acceptance Criteria

- Bronze grain is `(batch_id, row_id)` with `tx_id` identified as the business key.
- Silver grain is unique `tx_id` (accepted valid rows only) and Quarantine holds all rejected rows with reason codes (`raw_count == accepted_count + quarantined_count`).
- Gold monthly grain is `(month, currency)` storing exact integer `signed_cents`.
- Publication gate clearly blocks promotion/visibility of Gold if any currency control, count conservation check, or business-key uniqueness check fails.

### Optional Extension Tasks

- Repeat the exact grain and quarantine specification for Formula 1 lap times (`bronze.lap_times`, `silver.lap_times`, `quarantine.lap_times`, `gold.driver_race_pace`).

______________________________________________________________________

## Exercise 1.2: OLTP versus OLAP and Storage Format Selection

### Problem Statement

An automotive engineering group is consolidating four workloads onto Azure:

1. A live fleet dispatch mobile backend processing 4,000 vehicle status updates per second with `< 15 ms` read/write SLA.
1. Daily archival drops of raw third-party weather API payloads (deeply nested JSON) arriving in cloud storage.
1. A curated multi-year vehicle battery telemetry dataset (8 TB) queried by 60 analysts via Power BI and Databricks SQL, plus periodic GDPR VIN erasure requests.
1. A high-throughput message bus streaming binary CAN-bus frames from 50,000 connected vehicles into Azure Event Hubs.

Select the appropriate processing paradigm (**OLTP** vs **OLAP**) and physical **file/table format** (`CSV`, `JSON`, `Avro`, `Parquet`, `Delta Lake`, `Iceberg`, or relational row-store) for each workload, justifying why alternatives fail.

### Learning Objective

Match workload access patterns, mutability, latency, and schema requirements to the correct storage paradigm and format.

### Input Dataset / Starting Configuration

The four workload descriptions above.

### Constraints

- Do not recommend Delta Lake for sub-20 ms single-row OLTP updates.
- Do not recommend CSV or standalone unversioned Parquet for GDPR-mutable curated analytical tables.

### Expected Result

A four-row architectural decision table specifying: Workload, Paradigm (OLTP/OLAP/Streaming), Recommended Storage/Format, Technical Justification, and Rejected Alternative (with reason).

### Acceptance Criteria

- Workload 1 maps to OLTP row-oriented database (for example, PostgreSQL / Azure SQL / Cosmos DB), rejecting Delta Lake due to small-file and OCC contention.
- Workload 2 maps to raw JSON in a Unity Catalog Landing Volume (ingested to Bronze Delta).
- Workload 3 maps to OLAP **Delta Lake** on ADLS Gen2 (columnar compression + ACID `DELETE` for GDPR + Databricks SQL/Photon serving).
- Workload 4 maps to **Avro** (compact binary schema-embedded record serialisation) on the streaming transport layer before landing in Delta Bronze.

### Optional Extension Tasks

- Explain what changes for Workload 3 if an external partner mandates reading the curated tables directly using an Apache Iceberg-only query engine.

______________________________________________________________________

## Exercise 1.3: Applying the Three-Tier Evidence Taxonomy

### Problem Statement

During a project readiness review, an engineer presents a repository containing:

- A local Python + SQLite pipeline that ran successfully on synthetic payment fixtures (`212 raw, 200 accepted, 12 quarantined`, all currency checks `PASS`).
- A PySpark/Delta backend module (`spark_backend.py`) that passes `python -m py_compile`.
- A `Lakeflow Jobs` YAML configuration (`jobs.yml`) defining a nightly schedule with a Unity Catalog target `finance_prod.gold.monthly_settlement`.
- Zero recorded runs inside an Azure Databricks workspace.

The stakeholder asks: *"Can we sign this off as a cloud-validated Azure Databricks production pipeline for Monday's go-live?"*

### Learning Objective

Classify engineering artefacts rigorously using the three-tier evidence taxonomy (`code present`, `locally validated`, `cloud validated`) and avoid factual overclaiming.

### Input Dataset / Starting Configuration

The four repository artefacts described above.

### Constraints

- Separate every claim strictly by what has been proven versus what remains unverified.
- Do not fabricate cloud test results or assume Azure networking/UC permissions work because local SQLite passed.

### Expected Result

1. A classification table assigning each artefact to `code present`, `locally validated`, or `cloud validated`.
1. A concise, honest executive response answering the stakeholder's go-live question.
1. A concrete checklist of at least five verification steps required to promote the pipeline to `cloud validated`.

### Acceptance Criteria

- Correctly classifies local Python/SQLite as `locally validated`, and `spark_backend.py` + `jobs.yml` as `code present` (zero items `cloud validated`).
- Explicitly identifies at least three risks that local SQLite cannot detect (for example, Unity Catalog grants, ADLS Gen2 private networking/managed identity, DBR/Spark ANSI casting differences, Delta OCC concurrency, cluster sizing/cost).

### Optional Extension Tasks

- Draft a 3-sentence verbal interview answer distinguishing `code present`, `locally validated`, and `cloud validated` in under 45 seconds.
