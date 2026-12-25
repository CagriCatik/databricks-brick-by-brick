# 06 — Engineering Standards and Decision Frameworks

Senior data engineers justify architectural decisions with measurable constraints — data volume, latency SLOs, concurrency, governance requirements, team skills, and total cost of ownership — rather than defaulting to the heaviest distributed tool available.

## 1. Decision Framework: When a Single-Server Solution Beats Databricks

Distributed computing is not free. **Apache Spark** and **Azure Databricks** introduce JVM/cluster startup latency, network serialisation, shuffle overhead, cloud networking governance, and ongoing platform administration. Claiming *"Databricks is scalable"* is never a complete engineering rationale; you must articulate why scale, multi-team reuse, unified governance, or managed operations genuinely outweigh single-node simplicity.

### Single-Server versus Azure Databricks Decision Matrix

| Evaluation Dimension               | Prefer Single-Server (DuckDB, PostgreSQL, Polars, SQLite)                                             | Prefer Azure Databricks Lakehouse                                                                                                                                          |
| ---------------------------------- | ----------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Active Analytical Dataset Size** | Tens of megabytes to low hundreds of gigabytes fitting comfortably on a single high-memory NVMe node. | Hundreds of gigabytes to petabytes, or rapidly growing historical multi-year archives.                                                                                     |
| **Team & Consumer Scale**          | Single team or small analytics group (< 10 consumers) with straightforward database RBAC.             | Multiple domains, dozens to thousands of BI/SQL/ML consumers requiring unified governance (**Unity Catalog**), row/column security, and cross-workspace sharing.           |
| **Workload Diversity**             | Primarily tabular SQL reporting or single-machine Python analysis.                                    | Mixed workloads on shared data: batch ETL/ELT, Structured Streaming, interactive BI (**Databricks SQL**), unstructured files (Volumes), ML/AI (**MLflow**, **Mosaic AI**). |
| **Concurrency & Elasticity**       | Predictable low concurrency; vertical scaling of one server is sufficient.                            | Bursty workloads, heavy concurrent BI queries alongside large nightly transformations requiring strict compute isolation.                                                  |
| **Data Freshness & Streaming**     | Simple cron scripts pulling bounded daily/hourly batches.                                             | Continuous or `AvailableNow` event/file streaming (**Auto Loader**, Event Hubs/Kafka) with ACID `MERGE` and time travel.                                                   |
| **Operational & Compliance Needs** | Minimal cross-team lineage or regulatory audit requirements.                                          | Automated table/column lineage, audit logs (`system.access.audit`), ACID rollback, CI/CD bundles, and enterprise Azure private networking.                                 |
| **Latency on Small Jobs (< 1 GB)** | Milliseconds to seconds (zero cluster cold start).                                                    | Higher fixed overhead (cluster/serverless startup + distributed task scheduling).                                                                                          |

**Rule of thumb:** Always prototype and unit-test business logic locally with fast single-node tools (`LOCAL_PYTHON` / `LOCAL_SQL`). Escalate to Azure Databricks when **data volume, multi-workload unification (BI + ML + streaming), enterprise governance, or team concurrency** justifies distributed architecture.

## 2. Architecture Selection Decision Flow

Start from **source contracts, consumers, volume/latency SLOs, and governance boundaries** before choosing compute node sizes or cluster settings.

```mermaid
flowchart TD
    Q1["Total active data > 100 GB OR multi-team governance / ML + BI unification needed?"]
    Q1 -- "No" --> SS["Single-Server Stack (PostgreSQL / DuckDB / Python)"]
    Q1 -- "Yes" --> Q2["Need sub-second operational point transactions (OLTP)?"]
    Q2 -- "Yes" --> OLTP["Operational Database (Azure SQL / PostgreSQL / Cosmos DB) + CDC to Lakehouse"]
    Q2 -- "No" --> LH["Azure Databricks Data Lakehouse (ADLS Gen2 + Delta Lake + Unity Catalog)"]
    LH --> Q3["Latency requirement?"]
    Q3 -- "Hourly / Daily" --> B["Scheduled Batch or AvailableNow Incremental (Lakeflow Jobs)"]
    Q3 -- "Seconds to Minutes" --> S["Spark Structured Streaming / Lakeflow Declarative Pipelines"]
    Q3 -- "Sub-second Blocking" --> RT["Dedicated Low-Latency Event Processor (Flink / Stream Service) + Lakehouse Sink"]
```

## 3. Compute Selection Starting Points

Distinguish **compute product**, **access mode**, **workload**, and **runtime** before tuning instance counts.

| Engineering Need                                       | Recommended Starting Point                                                                                                   | Reassess If                                                                                                                                    |
| ------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| **Interactive exploration and ad-hoc engineering**     | Serverless notebook compute or policy-approved classic all-purpose compute (Standard access mode).                           | Unsupported native libraries, custom init scripts, GPU requirements, or strict VNet-injected networking constraints.                           |
| **Scheduled batch or incremental transformations**     | **Lakeflow Jobs** running on serverless job compute or ephemeral classic job compute (terminates immediately on completion). | Specialised non-standard dependencies, JVM/RDD APIs, or strict single-tenant deployment policies.                                              |
| **BI dashboards and concurrent analyst SQL**           | **Databricks SQL Warehouse** (Serverless or Pro) with auto-stop configured.                                                  | Workload requires arbitrary Python execution, custom ML inference, or ultra-low-latency operational point lookups.                             |
| **Distributed ML training / GPU workloads**            | Dedicated access mode compute with Databricks Runtime ML (GPU-enabled where needed).                                         | Cost, model size fits single-node GPU, or serverless GPU compute becomes approved for the workspace.                                           |
| **Unit tests, contract checks, and pure domain logic** | Local Python (`pytest`) and optionally local PySpark / SQLite / DuckDB.                                                      | Validating Unity Catalog grants, Photon query plans, Auto Loader cloud notifications, or Azure private networking (requires cloud validation). |

### Databricks Runtime (DBR) Version Discipline

- Treat **Databricks Runtime LTS** releases as the mandatory baseline for production workloads: **15.4 LTS** (Spark 3.5.0, EoS Aug 2027), **16.4 LTS** (Spark 3.5.2, EoS May 2028), and **17.3 LTS** (Spark 4.0.0, Scala 2.13 only, EoS Oct 2028).
- Never assume local `pyspark` behaviour matches a target DBR release; pin runtime versions explicitly in Infrastructure as Code and **Declarative Automation Bundles**.
- Before upgrading across major Spark releases (for example, 3.5 to 4.0 / DBR 17.3 LTS), inspect release notes for ANSI SQL mode defaults (`spark.sql.ansi.enabled`), Scala 2.12 removal, timestamp casting rules, third-party JDBC/connector compatibility, and Delta table protocol features.

## 4. Production Standards for Notebooks, Contracts, and Medallion Layers

### Notebooks versus Modular Python Packages

- **Notebook role:** Interactive exploration interface and thin orchestration entry point (parsing parameters/widgets, invoking versioned library functions, logging run summaries).
- **Anti-pattern:** Multi-thousand-line production notebooks with hidden cell execution order, implicit global variables, mutable session state, and manual edits made directly in production workspaces.
- **Standard:** Store reusable transformation, validation, and contract code in version-controlled Python modules or wheels (deployed via **Git folders** and **Declarative Automation Bundles**) and unit-test them in CI before deployment.

### Data Contract Versioning Rules (Semantic Versioning)

| Change Category                       | Examples                                                                                                                                         | SemVer Bump | Operational Requirement                                                                                                                                       |
| ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ | ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Patch** (`x.y.Z`)                   | Documentation clarifications, internal performance tuning with zero schema/semantic change.                                                      | `PATCH`     | Standard CI validation.                                                                                                                                       |
| **Non-breaking / Additive** (`x.Y.0`) | Adding a new optional (nullable) column, relaxing a non-key check, adding a new documented enum value if consumers handle unknown values safely. | `MINOR`     | Update contract registry; verify downstream schema compatibility.                                                                                             |
| **Breaking** (`X.0.0`)                | Renaming or removing a column, changing data types or physical units, changing grain/primary keys, tightening nullability on existing fields.    | `MAJOR`     | Publish side-by-side `v2` table/view (expand-and-contract pattern), notify all lineage-identified consumers, enforce deprecation window before retiring `v1`. |

### Medallion Layer Anti-Patterns to Avoid

1. **Treating Bronze as a mutable staging table:** Overwriting or deleting Bronze rows destroys auditability and replayability. Keep Bronze append-only or deterministically partition-replayed with source metadata.
1. **Skipping Quarantine:** Silently dropping malformed rows hides upstream regressions and breaks financial or regulatory reconciliation (`accepted + quarantined != raw`).
1. **Publishing Gold before reconciliation:** Always run independent control checks (row conservation, primary-key uniqueness, signed numeric totals, quarantine-ratio threshold) *before* swapping or publishing the Gold serving table (fail-closed gate).
1. **Creating unnecessary layers:** Do not clone a table verbatim from Silver to Gold merely to satisfy a naming convention. Every layer hop must add a distinct contract value (cleansing, conformance, grain aggregation, or consumer isolation).

## 5. Return-to-Platform Checklist: Verified Terminology Evolution (2026)

Experienced engineers returning to Azure Databricks after time away will encounter several official product renames and architectural shifts:

| Legacy / Older Term                        | Current Official Term (2026)                                               | Practical Impact                                                                                                                                                                                                 |
| ------------------------------------------ | -------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Databricks Repos**                       | **Git folders**                                                            | Workspace Git integration; use version control and CI/CD rather than manual UI edits.                                                                                                                            |
| **Databricks Workflows / Jobs**            | **Lakeflow Jobs**                                                          | Unified task DAG orchestration with triggers, retries, repair runs, and alerts.                                                                                                                                  |
| **Delta Live Tables (DLT)** / `import dlt` | **Lakeflow Declarative Pipelines** (`from pyspark import pipelines as dp`) | Extends Apache Spark Declarative Pipelines; uses `@dp.table`, `@dp.materialized_view`, and `dp.create_auto_cdc_flow()` (replacing `dlt.apply_changes()`). Legacy `dlt` code still appears in older repositories. |
| **Databricks Asset Bundles (DABs)**        | **Declarative Automation Bundles**                                         | Non-breaking rename; `databricks.yml` and `databricks bundle validate/deploy/run` CLI commands remain unchanged.                                                                                                 |
| **Shared / Single User** access mode       | **Standard / Dedicated** access mode                                       | Dedicated supports single user or group-assigned compute; Standard uses process isolation / Spark Connect (no R, no GPU, no RDD/`sc`, no DBR ML).                                                                |
| **Databricks Vector Search**               | **Mosaic AI Vector Search** (also documented under **AI Search**)          | Integrated with Unity Catalog and Mosaic AI Model Serving; some REST/SDK paths retain Vector Search identifiers.                                                                                                 |
| **Hive Metastore + `/mnt/` mounts**        | **Unity Catalog** (`catalog.schema.table` + Volumes)                       | Three-level governance replaces legacy DBFS mounts and workspace-local Hive Metastore tables.                                                                                                                    |
| **Static Partitioning + `ZORDER`**         | **Liquid Clustering** (default modern layout)                              | Dynamic incremental clustering without manual partition-skew traps; existing partitioned layouts remain supported — benchmark before migrating legacy tables.                                                    |

## 6. Workspace UI Orientation Checklist (First 30 Minutes on a Returning Workspace)

When entering an unfamiliar or long-untouched Azure Databricks workspace, follow this read-only audit sequence:

1. **Identity and Scope:** Confirm active Databricks account, workspace URL/environment (`dev`/`test`/`prod`), your authenticated principal, and assigned groups.
1. **Catalog Explorer:** Inspect accessible Unity Catalog catalogues, schemas, managed vs external tables, object owners, permissions, table history, and upstream/downstream lineage graphs.
1. **Compute and SQL Warehouses:** Check available compute policies, active DBR LTS versions, Standard vs Dedicated access modes, serverless enablement, and SQL Warehouse auto-stop settings.
1. **Workspace and Git Folders:** Locate the version-controlled Git repositories acting as the source of truth; distinguish production-deployed bundle targets from personal scratch notebooks.
1. **Lakeflow Jobs and Pipelines:** Review scheduled task DAGs, run histories, service-principal `run_as` identities, parameters, retry policies, and alerting channels.
1. **SQL Editor, Dashboards, and Genie:** Inspect query-backed **AI/BI Dashboards**, backing SQL Warehouses, refresh schedules, and target consumer audiences.
1. **MLflow / Models (if applicable):** Check Unity Catalog registered models, experiment runs, feature tables, and serving endpoints.
1. **System Tables (if authorised):** Query `system.billing.usage`, `system.access.audit`, `system.access.table_lineage`, and `system.lakeflow.job_run_timeline` to verify real operational health and cost attribution.

In [07-troubleshooting.md](07-troubleshooting.md), we apply these mental models to diagnose and resolve the most common architectural and foundational failure modes.
