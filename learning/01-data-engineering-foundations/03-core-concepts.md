# 03 — Core Concepts: Medallion, Mesh, Products, Contracts, Ownership, and Lineage

Architectural technology (Spark, Delta Lake, Unity Catalog) supplies the primitives, but sustainable data platforms depend on organisational and logical design contracts. This document defines the core conceptual models that turn raw cloud storage into trustworthy enterprise data assets.

## 1. Medallion Architecture as a Contract Pattern

The **Medallion Architecture** organises Lakehouse datasets into progressively refined layers — **Bronze**, **Silver**, and **Gold** — often preceded by a **Landing Zone** (Unity Catalog Volumes or raw ADLS Gen2 containers) and flanked by **Quarantine** tables for rejected records.

A critical senior-engineer principle: **Medallion is a logical contract pattern, not a rigid three-job template.** Putting a table in a schema named `gold` does not magically make it accurate, deduplicated, or safe for executive reporting; automated quality checks, declared grain, and publication gates do. Some domains require additional staging or reconciliation tables; others expose a validated Silver canonical table directly to ML feature pipelines without an unnecessary Gold copy.

### Layer Contracts

| Layer            | Primary Contract                                                                                                                                                                             | Typical Transformations                                                                                          | Consumers                                                                        |
| ---------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| **Landing Zone** | Raw transport boundary (files in Volumes or message brokers).                                                                                                                                | None; immutable source drop prior to table ingestion.                                                            | Ingestion pipelines (**Auto Loader**, `COPY INTO`, streaming readers).           |
| **Bronze**       | **Evidence and replayability.** Preserves source identity, raw payload, and ingestion metadata (`_metadata.file_path`, batch ID, ingest timestamp).                                          | Append-only or idempotent capture; minimal structural parsing; no destructive business filtering.                | Data engineers, Silver pipelines, audit/replay investigations.                   |
| **Silver**       | **Validated domain truth.** Conformed types, standardised units/timezones, resolved business keys, deterministic deduplication, referential checks, and Quarantine routing for invalid rows. | Cleansing, casting, deduplication, enrichment, SCD Type 2 history where required, row-level quality enforcement. | Gold pipelines, data scientists, ML feature engineering, cross-domain consumers. |
| **Quarantine**   | **Isolated defect evidence.** Holds records that failed Silver schema or business-rule checks alongside exact failure reason codes and source provenance.                                    | None; retained for producer triage, alerting, and controlled replay after upstream remediation.                  | Data engineers, source system owners, data quality dashboards.                   |
| **Gold**         | **Consumer-ready analytical serving.** Explicit business grain (dimensional star schemas, KPI aggregates, semantic views, ML training snapshots).                                            | Aggregations, business KPIs, slowly changing dimension joins, pre-computed serving tables / Materialized Views.  | **AI/BI Dashboards**, **Genie**, Power BI, external APIs, executive reporting.   |

### Medallion Contracts Across Six Engineering Domains (Plus Formula 1)

| Domain                               | Raw / Bronze                                                                                          | Validated / Silver                                                                                                                     | Serving / Gold                                                                                                  |
| ------------------------------------ | ----------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| **Formula 1 Analytics**              | Raw CSV/JSON drops for races, drivers, constructors, pit stops, and lap times + source file metadata. | Conformed timestamps, millisecond lap durations, canonical `race_id`/`driver_id` keys, deduplicated pit stops, invalid-row quarantine. | Driver and constructor championship standings, dominant-era KPIs, race-strategy views for Dashboards and Genie. |
| **Vehicle Telemetry**                | CAN-bus derived event frames + vehicle VIN, logger firmware, and source ingestion metadata.           | Typed physical signals, standardised SI units (kW, °C, km/h), UTC timestamps, signal quality flags, corrupted frame quarantine.        | Energy consumption, thermal stress, and battery health KPIs per trip and vehicle fleet segment.                 |
| **Test Automation**                  | Raw XML / JUnit / JSON test execution reports from CI runners and HIL (Hardware-in-the-Loop) benches. | Normalised test run, test case, step, and error-signature fact tables linked to firmware/build versions.                               | Pass rates, flaky-test rankings, regression trends, and failure-category breakdowns per release.                |
| **Manufacturing**                    | High-frequency PLC machine state events and line sensor readings + factory/line provenance.           | Normalised machine state intervals, validated asset IDs, clock-skew corrected timestamps, sensor-dropout flags.                        | Unplanned downtime per shift, Overall Equipment Effectiveness (OEE), and asset utilisation metrics.             |
| **Retail / E-Commerce**              | Raw order checkout events, payment callbacks, and inventory adjustment streams.                       | Deduplicated unique order lines, reconciled currencies, versioned product/pricing catalogue (SCD Type 2).                              | Net revenue, return rates, basket analytics, and stock-health replenishment alerts.                             |
| **Financial Transactions / Banking** | Raw transaction, ledger, and settlement event batches with immutable `(batch_id, row_id)` identity.   | Canonical financial facts with strict integer minor-unit amounts (cents), currency code validation, and rejected-currency quarantine.  | Monthly currency totals, settlement reconciliation controls, and exception queues for operations.               |
| **Machine Learning**                 | Raw measurements, telemetry logs, and ground-truth outcome labels with capture timestamps.            | Leakage-free feature tables with point-in-time provenance and validated feature distributions.                                         | Versioned training snapshots, online/offline feature serving tables, and model drift monitoring views.          |

## 2. Data Mesh

**Data Mesh** is a sociotechnical architectural paradigm introduced to solve a specific scaling bottleneck: when a single centralised data engineering team becomes a queue and domain-translation bottleneck for dozens of fast-moving business domains.

Data Mesh is **not** a specific software tool, nor is it "giving every team its own isolated Databricks workspace and hoping for the best". It rests on four interdependent principles:

| Principle                                 | Meaning                                                                                                                                                                                        | Concrete Azure Databricks Realisation                                                                                            |
| ----------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| **1. Domain-Oriented Ownership**          | Analytical data is owned by the domain team closest to its source and meaning (e.g. Powertrain Telemetry, Retail Orders, Race Operations), not handed over a wall to a central IT silo.        | Dedicated Unity Catalog **catalogs** per domain (`telemetry_prod`, `retail_prod`) owned by domain engineering groups.            |
| **2. Data as a Product**                  | Domains publish curated analytical outputs treated with the same engineering rigour as software APIs (SLAs, documentation, versioning, monitoring, quality tests).                             | Well-defined Gold tables, Materialized Views, and Metric Views tagged, documented, and versioned in Unity Catalog.               |
| **3. Self-Serve Data Platform**           | A central platform engineering team builds reusable infrastructure, templates, CI/CD pipelines, and governance automation so domain teams do not reinvent Spark or Terraform.                  | Standardised **Declarative Automation Bundles**, Terraform landing-zone modules, compute policies, and shared quality libraries. |
| **4. Federated Computational Governance** | Global standards (security, PII masking, interoperability, naming, lineage, cost tags) are agreed across domain leads and enforced automatically in code rather than manual committee reviews. | **Unity Catalog** centralised metastore, ABAC tags, row filters/column masks, system-table FinOps audits, and CI policy checks.  |

### When Data Mesh Fits — and When It Fails

- **Use Data Mesh** in medium-to-large organisations with multiple autonomous product/domain engineering teams that possess sufficient data engineering capability and face real central-team bottlenecks.
- **Avoid premature Data Mesh** in small organisations or teams lacking domain-embedded data engineers. Decentralising ownership without a strong self-serve platform and automated federated governance creates fragmented silos, duplicated ingestion, inconsistent KPIs, and spiralling cloud costs — a "data mess" rather than a mesh.

## 3. Data Products

A **Data Product** is a curated, versioned, governed analytical asset (or cohesive bundle of tables, views, streams, or APIs) purposefully engineered for downstream consumption beyond its producing team. Raw Bronze tables and internal Silver staging tables are **internal implementation details**, not Data Products.

To qualify as a production Data Product, an asset must satisfy seven operational characteristics:

1. **Discoverable:** Registered in a searchable catalogue (**Unity Catalog** Catalog Explorer) with business descriptions, tags, owner contacts, and sample queries.
1. **Addressable:** Accessible via a stable, canonical identifier (`prod_f1.gold.constructor_standings`) decoupled from transient storage paths or notebook locations.
1. **Trustworthy:** Backed by automated quality checks, reconciliation controls, and published freshness/completeness SLAs.
1. **Self-Describing:** Explicit column types, units, grain definitions, nullability semantics, and version history.
1. **Interoperable:** Conforms to enterprise standards (ISO-8601 UTC timestamps, ISO-4217 currency codes, canonical entity identifiers, open Delta/Parquet formats).
1. **Secure:** Enforces least-privilege access grants, row/column masking for sensitive attributes, and full audit logging.
1. **Accountable:** Has a named owning group responsible for incident response, deprecation notices, and schema evolution.

## 4. Data Contracts

A **Data Contract** is a formal, machine-verifiable agreement between a **data producer** and its **downstream consumers** specifying the structure, semantics, quality invariants, freshness, and evolution rules of a shared dataset.

Without Data Contracts, upstream application engineers treat database schemas as private implementation details. A seemingly harmless rename (`amount_cents` to `amount`), unit change (milliseconds to seconds), or new enum code silently breaks downstream Silver transforms, Gold dashboards, and ML models.

### Anatomy of a Production Data Contract

| Contract Section                   | What It Specifies                                                                                          | Example (Automotive Telemetry / Financial Events)                                                                     |
| ---------------------------------- | ---------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| **Identity & Ownership**           | Contract ID, semantic version (`major.minor.patch`), producer team, escalation channel, consumer registry. | `vehicle_trip_telemetry` v`1.2.0`, Owner: `powertrain-data-eng`.                                                      |
| **Logical Grain & Keys**           | Exact definition of one row, primary/business key, uniqueness guarantee.                                   | Grain: one reading per `(vehicle_id, recorded_at_utc, signal_name)`.                                                  |
| **Schema & Types**                 | Column names, strict data types, nullability, nested structure definitions.                                | `battery_temp_c: float64 (not null)`, `currency: string (enum: EUR, USD, CHF)`.                                       |
| **Semantic & Quality Rules**       | Domain bounds, units, valid enums, referential integrity, reconciliation invariants.                       | `-40.0 <= battery_temp_c <= 120.0`; `sum(accepted) + sum(quarantined) == sum(raw)`.                                   |
| **Freshness & Volume SLAs**        | Expected delivery cadence, maximum acceptable delay, anomaly bounds on row counts.                         | Daily batch landed by `05:30 UTC`; streaming lag p99 `< 120s`; row drop `< 20%` vs 7-day rolling median.              |
| **Evolution & Deprecation Policy** | Rules for backward-compatible additions vs breaking changes and migration windows.                         | Adding nullable columns = `MINOR`; renaming/removing columns or changing units = `MAJOR` with 60-day dual-run notice. |
| **Security & Retention**           | PII classification, masking requirement, retention period, deletion SLA.                                   | `vin` classified as pseudonymous identifier; 3-year retention; GDPR deletion within 30 days.                          |

### Where Contracts Are Enforced

A Markdown document sitting in a wiki is not an enforced contract. Effective Data Contracts live in version-controlled machine-readable files (YAML/JSON) and execute at **three enforcement points**:

1. **CI/CD (Shift-Left):** Producer schema pull requests are validated against registered contracts to block accidental breaking changes before deployment.
1. **Ingestion / Silver Gate:** Runtime validation (**Lakeflow Declarative Pipelines** expectations or explicit Python/PySpark contract validators) rejects or quarantines non-conforming rows.
1. **Publication Gate (Fail-Closed):** Reconciliation controls verify counts, sums, and key uniqueness before publishing or updating the downstream Gold serving layer.

## 5. Data Ownership

Unclear ownership is the primary cause of unresolved pipeline alerts and stale tables. Production organisations separate three distinct ownership roles:

| Role                              | Accountability                                                                                                                                                              | Typical Assignment                                                                                       |
| --------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| **Technical / Platform Owner**    | Availability of Azure infrastructure, Databricks workspaces, Unity Catalog metastore, compute policies, and CI/CD tooling.                                                  | Central Data Platform Engineering team.                                                                  |
| **Data Product / Pipeline Owner** | Correctness, schema contract adherence, freshness SLOs, incident remediation, and Unity Catalog object `OWNER` assignment for a domain's datasets.                          | Domain Data Engineering group (always an Entra ID **group**, never an individual personal user account). |
| **Business Data Steward**         | Authoritative business definitions (for example, what constitutes a "valid completed lap" or "net settled revenue"), regulatory classification, and access approval policy. | Domain Product Manager or Business Risk/Compliance lead.                                                 |

In **Unity Catalog**, always assign object ownership (`ALTER TABLE ... OWNER TO ...`) to a **service principal or group**, never to a personal user identity. When an individual engineer changes roles or leaves the organisation, personal ownership creates orphaned objects that break deployments and access administration.

## 6. Data Lineage

**Data Lineage** is the complete, auditable graph tracing where data originated, every transformation and join applied to it, and every downstream table, dashboard, report, and ML model that consumes it.

### Two Complementary Perspectives

- **Technical Lineage (Table and Column Level):** Captures exact read/write edges across jobs, notebooks, SQL queries, views, and pipelines — down to individual column derivations (for example, `bronze.lap_times.milliseconds` -> `silver.lap_times.lap_duration_ms` -> `gold.driver_pace.avg_lap_ms`).
- **Business / Provenance Lineage:** Links technical columns back to source file paths (`_metadata.file_path`), ingestion batch IDs, code Git commit SHAs, and business KPI definitions.

### Why Lineage Matters Operationally

1. **Impact Analysis (Before Change):** Before altering or deprecating `silver.telemetry_signals.pack_voltage_v`, engineers traverse downstream lineage edges to identify every affected Gold table, BI dashboard, and ML feature table.
1. **Root-Cause Analysis (During Incident):** When an executive dashboard displays an anomalous total, engineers traverse upstream lineage edges to locate the exact batch, job run, or upstream schema break responsible.
1. **Regulatory Audit and Compliance:** Financial, automotive safety, and privacy regulations require provable end-to-end traceability from reported figures back to immutable source records.

On Azure Databricks, **Unity Catalog** captures runtime table- and column-level lineage automatically across Spark DataFrames, Spark SQL, Lakeflow Declarative Pipelines, Lakeflow Jobs, Databricks SQL queries, and AI/BI Dashboards, exposing it both visually in Catalog Explorer and programmatically via `system.access.table_lineage` and `system.access.column_lineage` (typically retained for 1 year).

## 7. The Three-Tier Evidence Taxonomy

A hallmark of senior engineering discipline — especially during architecture reviews, production readiness gates, and technical interviews — is **evidence hygiene**: never conflating written code or local tests with validated cloud execution.

Every data engineering deliverable sits at one of three distinct evidence tiers:

| Evidence Tier            | Exact Meaning                                                                                                                                                                                                                               | What It Proves                                                                                                               | What It Does **Not** Prove                                                                                                                                                             |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **1. Code Present**      | Source files, SQL scripts, Terraform HCL, or `databricks.yml` bundle definitions exist in the repository (perhaps passing syntax checks or linting).                                                                                        | Architectural intent and syntactic structure exist in version control.                                                       | Does **not** prove the logic executes cleanly, produces accurate outputs, or works with target runtimes or permissions.                                                                |
| **2. Locally Validated** | Deterministic automated tests or runnable scripts executed locally (Python stdlib, SQLite/DuckDB, local PySpark, or providerless `terraform test`) with verified pass results, row counts, and reconciliation checks.                       | Business logic, grain, deduplication, contract rules, and edge-case handling behave deterministically on synthetic fixtures. | Does **not** prove Azure Databricks runtime compatibility, Unity Catalog grants, ADLS Gen2 private networking, Photon behaviour, distributed cluster sizing, or regulatory compliance. |
| **3. Cloud Validated**   | Executed end-to-end in an authorised Azure Databricks workspace against cloud storage, Unity Catalog governance, real compute policies, and orchestration triggers, backed by observed run logs, query profiles, and system-table evidence. | End-to-end operational behaviour under target cloud identity, networking, runtime, concurrency, and governance constraints.  | Still scoped to the tested environment (`dev`/`staging`/`prod`), data scale, and runtime version — must be re-validated on major runtime or contract changes.                          |

### Practical Application Example

Consider a synthetic financial payment reconciliation pipeline:

- Running a local Python + SQLite prototype on 20 customers and 2 batches producing **212 raw rows, 200 accepted Silver rows, and 12 quarantined rows** with all currency controls passing constitutes **locally validated** evidence.
- Having Spark/Delta backend modules and a `Lakeflow Jobs` YAML configuration alongside it in Git constitutes **code present** for the cloud path.
- Claiming the pipeline is "production Databricks ready" before running it inside a Unity Catalog-governed workspace with service-principal execution and private ADLS Gen2 access would be a factual overclaim. Senior engineers state the exact boundary between what is locally validated and what remains a proposed cloud path.

In [04-implementation.md](04-implementation.md), we translate these foundations into concrete, runnable implementation patterns and read-only Databricks inspection templates.
