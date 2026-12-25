# 09 — Knowledge Check and Interview Preparation

Use these 14 technical questions to test deep conceptual understanding, practice concise architectural explanations, and prepare for Senior Data Engineer or Databricks Architect discussions. Attempt your own answer before expanding or reading the model answer, then work through the follow-up prompt.

______________________________________________________________________

## Question 1 (`ARCH-001`): What fundamental problem does the Data Lakehouse solve?

**Answer:**
A Data Lakehouse resolves the structural split between Data Warehouses and Data Lakes by storing all data types (structured, semi-structured, and unstructured) on low-cost, open cloud object storage whilst adding table-level ACID transactions, schema governance, versioning, and interactive SQL performance directly on top of those files. On Azure Databricks, **Delta Lake** supplies the transactional table layer and **Unity Catalog** supplies unified identity-based governance and lineage — enabling BI, SQL analytics, streaming, and ML/AI workloads to share one governed copy of data without maintaining a complex two-tier lake-plus-warehouse sync architecture or separate Lambda stacks.

**Follow-up:** Does adopting a Data Lakehouse automatically guarantee fast BI queries and clean data?
*Guidance:* No. A Lakehouse provides the architectural primitives, but poor table layout (small files, lack of Liquid Clustering), missing Data Contracts, or absent reconciliation gates will still produce slow queries and an untrustworthy data swamp.

______________________________________________________________________

## Question 2 (`ARCH-002`): How would you design an end-to-end analytical platform for a new domain from scratch?

**Answer:**
Start with **consumers, contracts, grains, and keys** — not cluster sizes or tools:

1. Define consumers, latency/freshness SLOs, security/PII classification, and owning domain groups.
1. Specify explicit Data Contracts (schema, types, units, logical grain, business keys, quality thresholds, and compatibility rules).
1. Design storage and layer boundaries (Landing Volumes -> immutable Bronze with ingestion provenance -> conformed Silver with deterministic deduplication and Quarantine -> consumer-scoped Gold Data Products).
1. Enforce independent reconciliation and a **fail-closed publication gate** before exposing Gold outputs.
1. Select execution and orchestration models (single-server vs Databricks; batch/`AvailableNow` vs continuous streaming; **Lakeflow Jobs** / **Lakeflow Declarative Pipelines**).
1. Establish governance, lineage, observability, rollback/recovery evidence, and CI/CD via **Declarative Automation Bundles** and Terraform.

**Follow-up:** What is the single biggest mistake engineers make when starting a new pipeline design?
*Guidance:* Jumping straight into writing transformation notebooks or provisioning clusters before defining table grains, primary/business keys, failure/quarantine handling, and who owns downstream correctness.

______________________________________________________________________

## Question 3 (`ARCH-003`): Why separate data into Bronze, Silver, and Gold layers?

**Answer:**
Each layer enforces a distinct engineering contract rather than merely mirroring a folder convention:

- **Bronze** preserves immutable raw evidence plus ingestion metadata (`_metadata.file_path`, batch ID, ingest timestamp) to guarantee auditability and deterministic replayability when business rules change.
- **Silver** enforces standardised types, units, UTC timestamps, business-key deduplication, referential integrity, and Quarantine routing for invalid records, creating reusable canonical domain facts.
- **Gold** serves declared analytical grains (star schemas, KPI aggregates, semantic views, or ML feature snapshots) optimised for specific downstream consumers (**AI/BI Dashboards**, **Genie**, Power BI, or models).

**Follow-up:** When is it appropriate to deviate from a strict three-layer Bronze -> Silver -> Gold layout?
*Guidance:* Whenever an extra layer adds real contract isolation (such as a dedicated Quarantine table or pre-publication staging/reconciliation table) or when a validated Silver canonical table can be consumed directly by ML feature pipelines without creating a redundant verbatim Gold copy.

______________________________________________________________________

## Question 4 (`ARCH-008`): How do you decide between classic compute and serverless compute on Azure Databricks?

**Answer:**
Evaluate four concrete dimensions against the target workspace rather than defaulting blindly to either option:

1. **Operating model and startup latency:** Serverless eliminates VM lifecycle management and starts in seconds, making it strong for bursty notebooks, SQL Warehouses, and supported Lakeflow Jobs/Pipelines.
1. **Feature and library compatibility:** Classic compute (especially Dedicated access mode) is still required for certain custom init scripts, non-standard OS/native libraries, legacy RDD/`sc` APIs, or specialised GPU/ML runtimes not yet supported on serverless in the target region.
1. **Networking and security policy:** Classic compute runs in the customer's Azure VNet; serverless runs in Databricks-managed compute infrastructure connected via Network Connectivity Configurations (NCC) and Private Link where approved. Verify organisational security approval for serverless networking.
1. **Cost evidence:** Benchmark DBU pricing versus idle VM waste (classic startup/auto-termination overhead) using actual workload profiles and `system.billing.usage`.

**Follow-up:** Does choosing serverless compute mean your ADLS Gen2 storage must be exposed to the public internet?
*Guidance:* No. Serverless compute supports private connectivity (such as Azure Private Link via NCC) and managed identity / Unity Catalog storage credentials; never conflate serverless execution with public network exposure.

______________________________________________________________________

## Question 5 (`ARCH-009`): Which compute resource should serve BI dashboards and concurrent SQL analysts, and why?

**Answer:**
Evaluate a **Databricks SQL Warehouse** (Serverless or Pro) as the primary starting point. SQL Warehouses are purpose-built for analytical SQL workloads: they bundle **Photon** vectorised execution, intelligent workload management, query queueing, multi-cluster horizontal autoscaling for high BI concurrency, query result caching, and rapid auto-stop to minimise idle cost. They read the exact same Unity Catalog-governed Delta tables written by Spark jobs without copying data.

**Follow-up:** When would a Databricks SQL Warehouse *not* be the right compute choice?
*Guidance:* When the workload requires arbitrary Python libraries, custom Spark DataFrame/Structured Streaming logic, distributed ML model training, or sub-second operational OLTP point updates.

______________________________________________________________________

## Question 6 (`ARCH-010`): Which compute resource should run nightly scheduled transformations, and why?

**Answer:**
Choose **ephemeral job compute** (serverless job compute or classic job compute attached to **Lakeflow Jobs**), not an always-on all-purpose interactive cluster. Job compute is priced lower per DBU than all-purpose compute, isolates production runs from interactive developer experiments, starts cleanly with pinned DBR LTS versions and libraries, and terminates automatically upon task completion. Selection between serverless and classic job compute depends on dependency support, startup overhead relative to job duration, networking constraints, and measured cost.

**Follow-up:** Why is running production nightly schedules on a shared interactive all-purpose cluster an operational anti-pattern?
*Guidance:* All-purpose clusters cost more per DBU, accumulate mutable session state/libraries installed interactively, create noisy-neighbour resource contention with developers, and remain idle between runs.

______________________________________________________________________

## Question 7 (`ARCH-012`): What is an Azure Databricks workspace, and how does it differ from an account, metastore, and catalog?

**Answer:**
A **workspace** is the collaboration, development, and execution environment holding notebooks, Git folders, Lakeflow Jobs, compute definitions, and SQL dashboards (typically separated by environment: `dev`, `test`, `prod`). It differs fundamentally from:

- **Account:** The enterprise administrative, billing, and identity-sync boundary above workspaces.
- **Unity Catalog Metastore:** The regional governance boundary managing catalogues, permissions, storage credentials, and lineage across attached workspaces.
- **Catalog (`catalog.schema.object`):** The top-level SQL data namespace. Critically, **having access to a workspace does not automatically grant access to tables**, and account/workspace names are never part of three-level SQL object names.

**Follow-up:** Should an organisation adopting Data Mesh create a separate Azure Databricks workspace for every domain team?
*Guidance:* Usually no. Use Unity Catalog catalogues for domain isolation within shared `dev`/`test`/`prod` workspaces unless strict regulatory, billing, or network-isolation boundaries genuinely require separate workspaces.

______________________________________________________________________

## Question 8 (`ARCH-014`): What belongs in production notebooks, and what does not?

**Answer:**
Production notebooks should serve only as **thin orchestration entry points** (accepting explicit widgets/job parameters, calling imported versioned functions, and logging run metrics) or interactive exploration/diagnostic tools. Core transformation logic, data contract validators, reconciliation rules, and reusable helpers belong in version-controlled, modular Python packages (deployed via Git folders or wheels and tested offline with `pytest`). Production notebooks must never rely on manual cell execution order, implicit global state, hardcoded secrets, or unreviewed UI edits in production.

**Follow-up:** How does separating pure transformation logic into Python modules improve testing speed and evidence hygiene?
*Guidance:* Engineers can validate edge cases, grain invariants, and contract failures locally in seconds (`locally validated` CI tests) before deploying thin bundle entry points for staging workspace integration (`cloud validated`).

______________________________________________________________________

## Question 9 (`FND-001`): Explain the internal storage difference between OLTP and OLAP systems and why mixing them degrades performance

**Answer:**
**OLTP** databases use **row-oriented storage** (storing all columns of one record contiguously on disk pages with B-tree indexes) and normalised schemas (3NF) to optimise millisecond point inserts, updates, and single-entity lookups. **OLAP** systems and formats like Parquet/Delta use **column-oriented storage** (storing values of each column contiguously with high compression, min/max zone maps, and vectorised CPU execution) and dimensional/denormalised schemas to scan millions of rows across a few columns rapidly. Running heavy OLAP scans on an OLTP database saturates I/O and buffer pools, causing lock contention and production latency spikes; conversely, issuing high-frequency single-row OLTP writes against Delta Lake creates small-file proliferation and optimistic concurrency conflicts.

**Follow-up:** If you have a read replica of an OLTP PostgreSQL database, when is it still insufficient for enterprise analytics?
*Guidance:* Once analytical queries need multi-year history (purged from OLTP), cross-system joins across multiple source databases, heavy full-table aggregations causing replication lag, or ML/unstructured data workloads.

______________________________________________________________________

## Question 10 (`FND-002`): When does ETL remain preferable to ELT, and how do modern Lakehouse teams combine them?

**Answer:**
**ELT** is the modern Lakehouse default because landing raw data in Bronze preserves full auditability and enables deterministic replay whenever business rules change. However, **ETL** (transforming before load) remains preferable when strict legal, privacy, or security policies prohibit landing raw unmasked PII, payment card data, or secrets into the analytical storage account, or when extreme edge-device bandwidth constraints require pre-filtering noisy telemetry before cloud upload. Production systems commonly apply **EtLT**: lightweight, non-destructive pre-load redaction/tokenisation or framing validation before Bronze, followed by full business modelling inside the Lakehouse.

**Follow-up:** Give a concrete scenario where destructive ETL permanently hurts a Formula 1 or automotive telemetry platform.
*Guidance:* Filtering out `pit_out_lap` records or discarding raw sector/sensor fields before loading means that when engineers later need tyre warm-up analysis or a revised anomaly threshold, historical data cannot be replayed without re-extracting from upstream systems that may no longer retain raw logs.

______________________________________________________________________

## Question 11 (`FND-003`): How do you decide between Batch processing, `AvailableNow` incremental micro-batching, and continuous Streaming?

**Answer:**
Base the decision on the **downstream consumer's true decision latency** and the **upstream source's emission cadence**, not technical novelty:

- Choose **scheduled Batch** or **Structured Streaming `trigger(availableNow=True)`** when consumers review data hourly/daily or sources arrive in periodic files — `AvailableNow` gives streaming checkpoint statefulness and incremental Auto Loader ingestion whilst terminating compute like a batch job.
- Choose **continuous Micro-Batch Streaming** when operational dashboards or alerting genuinely require seconds-to-minutes freshness from a continuous event broker (Kafka / Event Hubs).
- Choose a **dedicated low-latency stream processor** (outside Spark micro-batching) only for strict sub-second operational blocking (such as inline payment fraud authorisation).

**Follow-up:** Why do streaming aggregations sometimes disagree with overnight batch totals for the same time window?
*Guidance:* Late-arriving events (for example, buffered by offline IoT devices) arriving after the stream's event-time watermark are dropped or excluded from already-closed streaming windows, whereas an overnight batch job captures them within its broader cut-off.

______________________________________________________________________

## Question 12 (`FND-004`): What makes a Data Contract enforceable in production, and why is Delta Lake schema enforcement alone insufficient?

**Answer:**
An enforceable Data Contract is a version-controlled, machine-readable specification (covering schema types, nullability, grain, primary keys, value ranges, units, allowed enums, freshness SLAs, ownership, and SemVer compatibility rules) enforced at three automated gates: CI/CD schema checks, runtime ingestion/Silver validation with Quarantine routing, and a **fail-closed publication gate** before Gold release. Delta Lake schema enforcement catches *structural drift* (renamed columns, incompatible types), but **cannot** catch *silent semantic drift* — such as a sensor switching from volts to millivolts, a timezone shifting from UTC to local time, or a new status enum repurposing an existing code.

**Follow-up:** Why should invalid rows be routed to a Quarantine table instead of simply filtered out with `.dropna()` or `.filter()`?
*Guidance:* Silent filtering hides upstream producer regressions, breaks row-conservation audits (`raw == accepted + quarantined`), and makes it impossible to inspect defect root causes or replay corrected records.

______________________________________________________________________

## Question 13 (`FND-005`): Explain the four principles of Data Mesh and the risk of adopting Data Mesh prematurely

**Answer:**
Data Mesh rests on four interdependent principles: (1) **Domain-oriented ownership** (domain teams own their analytical datasets), (2) **Data as a Product** (curated, discoverable, addressable, trustworthy, documented, versioned outputs), (3) **Self-serve data platform** (central platform team provides automated templates, IaC, compute policies, and tooling), and (4) **Federated computational governance** (global security, PII masking, interoperability, and cost standards enforced automatically in code — via Unity Catalog on Databricks). Adopting Data Mesh prematurely — in a small organisation or without a strong self-serve platform and automated federated governance — creates duplicated source ingestion, inconsistent KPIs, spiralling compute costs, and fragmented silos ("data mess").

**Follow-up:** How do Data Ownership and Data Lineage support a Data Mesh in Unity Catalog?
*Guidance:* Assigning Unity Catalog `OWNER` to domain Entra ID groups/service principals makes accountability explicit, whilst automated table/column lineage (`system.access.table_lineage`) lets producing domains run cross-domain impact analysis before making breaking contract changes.

______________________________________________________________________

## Question 14 (`FND-006`): Explain the three-tier evidence taxonomy and when a single-server analytical tool beats Azure Databricks

**Answer:**
The **three-tier evidence taxonomy** separates engineering claims strictly by proof level:

1. **`code present`:** Files, SQL, or bundle configs exist in Git (proves intent and syntax only).
1. **`locally validated`:** Deterministic tests or scripts ran locally (Python/SQLite/DuckDB/local PySpark) with verified row counts, edge cases, and reconciliation passes (proves domain logic, not cloud runtime, networking, or governance).
1. **`cloud validated`:** Executed end-to-end in an authorised Azure Databricks workspace with Unity Catalog grants, ADLS Gen2 storage, and observed run logs/system tables.

A **single-server solution** (DuckDB, PostgreSQL, Polars, SQLite) beats Azure Databricks when active data fits comfortably on one machine (megabytes to low hundreds of gigabytes), concurrency and multi-domain governance requirements are modest, and sub-second startup matters — because distributed compute adds cluster startup latency, shuffle overhead, and cloud platform complexity.

**Follow-up:** Give an example of an overclaim during an architecture review involving a locally validated reconciliation pipeline.
*Guidance:* Claiming a pipeline is "production Databricks ready" solely because local Python/SQLite tests passed (for example, 212 raw / 200 accepted / 12 quarantined rows) and Spark/Lakeflow YAML files exist in Git — without having executed the Spark path inside an authorised Unity Catalog workspace.
