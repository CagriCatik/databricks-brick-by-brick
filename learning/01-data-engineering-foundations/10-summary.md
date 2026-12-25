# 10 — Chapter Summary (Compact Revision Sheet)

## 1. Core Mental Models

- **Data Engineering Lifecycle:** Five stages (**Generation -> Storage -> Ingestion -> Transformation -> Serving**) supported by six cross-cutting undercurrents (**Security, Data Management, DataOps, Data Architecture, Orchestration, Software Engineering**).
- **OLTP vs OLAP:** Row-oriented, 3NF, millisecond point transactions (OLTP) versus columnar, compressed, dimensional/wide analytical scans (OLAP). Keep heavy analytical scans off primary OLTP databases; keep single-row user-facing transactions off Delta Lake.
- **ETL vs ELT:** Prefer **ELT** (immutable Bronze first, transform in Silver/Gold) for auditability and replayability when business rules change; use **EtLT** (lightweight pre-load redaction/tokenisation) when regulations forbid landing raw PII.
- **Batch vs Streaming:** Match execution latency to consumer decision latency and source cadence. Use Structured Streaming `trigger(availableNow=True)` to combine stateful incremental ingestion with ephemeral batch compute economics.

## 2. Lakehouse and Databricks Platform Essentials

- **Architectural Evolution:** Data Warehouse (ACID + BI, weak unstructured/ML, proprietary lock-in) -> Data Lake (cheap open storage + ML, no ACID, data swamp risk) -> **Data Lakehouse** (ADLS Gen2 object storage + **Delta Lake** ACID transactions + **Unity Catalog** governance unifying BI, SQL, streaming, and ML).
- **Storage vs Compute Separation:** Delta tables in ADLS Gen2 persist after cluster termination; `DataFrame` handles, temp views, `.cache()`, and executor disks vanish when sessions end. Multiple compute engines (Lakeflow Jobs, SQL Warehouses) read the same Delta table without copying data.
- **Boundary Discipline:**
  - **Account:** Enterprise billing, identity sync, metastores.
  - **Unity Catalog Metastore:** Regional governance boundary (`catalog.schema.object`).
  - **Workspace:** Collaboration/execution environment (`dev`/`test`/`prod`); workspace login != table access.
  - **Azure Subscription/RG:** Cloud infrastructure/billing boundary (not a UC namespace).
- **Format Heuristic:** CSV/JSON = raw landing only; Avro = schema-embedded streaming interchange; Parquet = columnar data-file layer; **Delta Lake** = default transactional table format across Bronze/Silver/Gold; Iceberg = open multi-engine alternative (verify interoperability features).

## 3. Contracts, Governance, and Medallion Rules

- **Medallion Is a Contract Pattern, Not a Rigid Template:**
  - **Bronze:** Raw evidence + ingestion provenance (`_metadata.file_path`, batch ID, ingest timestamp) -> replayability.
  - **Silver:** Conformed types, units, UTC timestamps, deduplicated canonical keys + **Quarantine** routing for defects.
  - **Gold:** Declared analytical grain for BI, **AI/BI Dashboards**, **Genie**, or ML features — protected by a **fail-closed publication gate**.
- **Data Mesh (4 Principles):** Domain ownership + Data as a Product + Self-serve data platform + Federated computational governance. Use Unity Catalog **catalogues** (not unnecessary workspace sprawl) for domain isolation; avoid premature Data Mesh without platform automation.
- **Data Contracts:** Machine-readable YAML/JSON covering schema, grain, keys, units, ranges, enums, freshness SLAs, ownership, and SemVer compatibility — enforced in CI, at Silver/Quarantine ingestion, and at fail-closed Gold publication (catches *silent semantic drift* that structural schema enforcement misses).
- **Data Ownership:** Always assign Unity Catalog `OWNER` to a **group or service principal**, never a personal user account.
- **Data Lineage:** Trace table- and column-level edges (automatically captured in Unity Catalog `system.access.table_lineage` and `column_lineage`) for upstream root-cause triage and downstream breaking-change impact analysis; avoid unmanaged path hops that break lineage.

## 4. Engineering Discipline Checklists

- **Three-Tier Evidence Taxonomy:**
  1. `code present`: exists in Git / syntax valid only.
  1. `locally validated`: deterministic local tests/reconciliation passed (proves logic, not cloud behaviour).
  1. `cloud validated`: executed end-to-end in an authorised Azure Databricks workspace with Unity Catalog and observed run logs.
- **When Single-Server Beats Databricks:** Active data < ~100 GB, low concurrency, single-team scope, minimal multi-domain governance/streaming/ML unification -> DuckDB, PostgreSQL, or Python avoids distributed startup and platform overhead.
- **Current Verified Terminology (2026):** Git folders (was Repos), **Lakeflow Jobs** (was Workflows/Jobs), **Lakeflow Declarative Pipelines** (`pyspark.pipelines`, was DLT), **Declarative Automation Bundles** (was DABs), Standard/Dedicated access modes (was Shared/Single User), **Databricks AI Search** (formerly Mosaic AI Vector Search), DBR LTS **15.4 / 16.4 / 17.3 LTS**.
