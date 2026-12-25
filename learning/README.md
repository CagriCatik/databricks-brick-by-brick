# Azure Databricks and Spark Data Engineering Knowledge Base

## Purpose

This directory is the single authoritative technical knowledge base for **Azure Databricks and Apache Spark Data Engineering**. It consolidates and expands platform architecture, distributed computing, SQL and dimensional modelling, Delta Lake, Unity Catalog, Medallion data pipelines, incremental and streaming processing, data quality, Lakeflow orchestration, enterprise governance, testing, Infrastructure as Code, CI/CD, production operations, Databricks SQL analytics, and ML/AI data engineering into one coherent 32-chapter curriculum.

The knowledge base is written for experienced software and data engineers refreshing and extending production-grade Azure Databricks skills. It supports:

- Systematic self-study across seven progressive learning phases.
- Targeted technical knowledge refresh and architecture design reference.
- Practical implementation using deterministic local examples and workspace templates.
- Production engineering, troubleshooting, and operational runbooks.
- Technical interview preparation backed by verifiable engineering depth.

## Curriculum Overview

The curriculum is structured into **32 sequential chapters** across **7 learning phases**. The numbering defines the recommended learning progression, whilst each chapter also serves as a self-contained technical reference.

!!! info "Incremental Brick-by-Brick Repository"
    Source code, practice labs, Databricks notebooks, and Git milestone scripts live in
    [CagriCatik/databricks-brick-by-brick](https://github.com/CagriCatik/databricks-brick-by-brick). Chapters are added
    under `learning/` progressively as each chapter is studied, validated, and sealed with an immutable `chapter/<slug>`
    Git tag — planned chapter links below activate automatically as each new brick is laid.

```mermaid
flowchart TD
    P1["Phase I: Platform and Engineering Foundations (Ch 01-06)"]
    P2["Phase II: Apache Spark and SQL (Ch 07-10)"]
    P3["Phase III: Data Architecture and Storage (Ch 11-15)"]
    P4["Phase IV: Data Pipelines and Processing (Ch 16-21)"]
    P5["Phase V: Production Pipelines (Ch 22-25)"]
    P6["Phase VI: Enterprise Engineering and DevOps (Ch 26-30)"]
    P7["Phase VII: Analytics, ML and AI (Ch 31-32)"]

    P1 --> P2 --> P3 --> P4 --> P5 --> P6 --> P7
```

Cross-cutting engineering disciplines — **Governance and Security (Ch 26)**, **Data Quality (Ch 22)**, **Testing (Ch 27)**, and **Production Observability (Ch 30)** — apply throughout every layer of the architecture.

## Root Navigation Documents

| Document                               | Purpose                                                                          |
| -------------------------------------- | -------------------------------------------------------------------------------- |
| [ROADMAP.md](ROADMAP.md)               | Role-based and goal-oriented learning paths referencing the 32 chapters          |
| [CURRICULUM.md](CURRICULUM.md)         | Complete curriculum matrix with topics, prerequisites, difficulty, and outcomes  |
| [PROGRESS.md](PROGRESS.md)                                       | Personal study tracker separating documentation availability from study evidence |
| [LOCAL-VS-DATABRICKS-WORKFLOW.md](LOCAL-VS-DATABRICKS-WORKFLOW.md) | Best practices for local development, VS Code live sync, and Databricks Connect  |
| [CLI-CHEATSHEET.md](CLI-CHEATSHEET.md)                           | Compact Databricks CLI reference, including Free Edition limits                  |
| [GLOSSARY.md](GLOSSARY.md)             | Alphabetical technical glossary linked to authoritative chapters                 |
| [REFERENCES.md](REFERENCES.md)         | Central index of verified official technical documentation                       |

## Learning Phases and Chapter Navigation

### Phase I — Platform and Engineering Foundations

| Ch  | Chapter                                                                   | Core Focus                                                                                 |
| --- | ------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ |
| 01  | [Data Engineering Foundations](01-data-engineering-foundations/README.md) | Lifecycle, ETL/ELT, OLTP/OLAP, Lakehouse, Data Mesh, Contracts, Lineage                    |
| 02  | [Azure Cloud Foundations](02-azure-cloud-foundations/README.md)           | Subscriptions, Entra ID, RBAC, Managed Identities, ADLS Gen2, Key Vault, Networking        |
| 03  | [Azure Databricks Platform](03-azure-databricks-platform/README.md)       | Control/Compute Planes, Account Console, CLI, SDK, REST API, Git Folders, Serverless       |
| 04  | [Databricks Compute](04-databricks-compute/README.md)                     | Classic vs Serverless, SQL Warehouses, Access Modes, DBR LTS, Photon, Policies, Cost       |
| 05  | [Notebooks and Development](05-notebooks-and-development/README.md)       | Magic Commands, `dbutils`, Widgets, Python Modules, Databricks Connect, VS Code, Debugging |
| 06  | [Python for Data Engineering](06-python-for-data-engineering/README.md)   | Type Hints, Dataclasses, Config, Logging, Generators, Packaging, `uv`, `pytest`, APIs      |

### Phase II — Apache Spark and SQL

| Ch  | Chapter                                                             | Core Focus                                                                                     |
| --- | ------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| 07  | [Apache Spark Fundamentals](07-apache-spark-fundamentals/README.md) | Distributed Execution, `SparkSession`, Driver/Executors, RDDs, DAGs, Stages, Tasks, Lazy Eval  |
| 08  | [PySpark DataFrame API](08-pyspark-dataframe-api/README.md)         | Explicit Schemas, Column Expressions, Joins, Nulls, Nested Types, Explode, Pivot, Dedup        |
| 09  | [SQL and Spark SQL](09-sql-and-spark-sql/README.md)                 | DDL/DML, Joins, CTEs, Window Functions, Views, Set Operations, Execution Plans, ANSI SQL       |
| 10  | [Advanced Spark Processing](10-advanced-spark-processing/README.md) | Catalyst, Tungsten, AQE, Shuffle, Broadcast/Sort-Merge Joins, Skew, Salting, Arrow/Pandas UDFs |

### Phase III — Data Architecture and Storage

| Ch  | Chapter                                                                       | Core Focus                                                                                                                   |
| --- | ----------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| 11  | [Data Modelling](11-data-modelling/README.md)                                 | Conceptual/Logical/Physical Models, ERDs, Normalisation, Star/Snowflake, Facts, Dimensions, SCD, Data Vault                  |
| 12  | [Data Lakehouse Architecture](12-data-lakehouse-architecture/README.md)       | Medallion Architecture, Landing/Bronze/Silver/Gold, Data Products, Domain Boundaries, Formula 1 Reference                    |
| 13  | [Delta Lake](13-delta-lake/README.md)                                         | Parquet, `_delta_log`, ACID, OCC, Schema Enforcement/Evolution, MERGE, Time Travel, Liquid Clustering, CDF, Deletion Vectors |
| 14  | [Unity Catalog](14-unity-catalog/README.md)                                   | Metastore, 3-Level Namespace, Volumes, Managed/External Objects, Credentials, Grants, Lineage, RLS/Masks, Delta Sharing      |
| 15  | [Cloud Storage and Connectivity](15-cloud-storage-and-connectivity/README.md) | ADLS Gen2, ABFS, Access Connectors, Managed Identities, OAuth, External Locations, JDBC, Lakehouse Federation                |

### Phase IV — Data Pipelines and Processing

| Ch  | Chapter                                                                 | Core Focus                                                                                                             |
| --- | ----------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| 16  | [Data Ingestion](16-data-ingestion/README.md)                           | CSV/JSON/XML/Parquet, REST/JDBC, Readers/Writers, Auto Loader, `COPY INTO`, Lakeflow Connect, Corrupt Records          |
| 17  | [Bronze Layer](17-bronze-layer/README.md)                               | Raw Persistence, Ingestion Metadata, Source Traceability, Append Patterns, Replayability, Schema Drift, Idempotency    |
| 18  | [Silver Layer](18-silver-layer/README.md)                               | Cleansing, Standardisation, Validation, Deduplication, Enrichment, Canonical Models, Referential Integrity, Quarantine |
| 19  | [Gold Layer](19-gold-layer/README.md)                                   | Dimensional Models, Facts and Dimensions, KPIs, Data Marts, Semantic Models, Materialized Views, Serving Layers        |
| 20  | [Incremental Data Processing](20-incremental-data-processing/README.md) | Full vs Incremental, High-Water Marks, CDC, CDF, MERGE, SCD Type 1/2, Late Data, Backfills, Idempotency                |
| 21  | [Streaming Data Processing](21-streaming-data-processing/README.md)     | Structured Streaming, Micro-Batches, Triggers, Checkpoints, Output Modes, Event Time, Watermarks, Kafka, Event Hubs    |

### Phase V — Production Pipelines

| Ch  | Chapter                                                                         | Core Focus                                                                                                              |
| --- | ------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| 22  | [Data Quality and Reliability](22-data-quality-and-reliability/README.md)       | Quality Dimensions, Data Contracts, Expectations, Reconciliation, Quarantine, Fail-Closed Gates, Error Thresholds       |
| 23  | [Lakeflow Declarative Pipelines](23-lakeflow-declarative-pipelines/README.md)   | Declarative Pipelines (`pyspark.pipelines`), Streaming Tables, Materialized Views, Expectations, `AUTO CDC`, Event Logs |
| 24  | [Lakeflow Jobs and Orchestration](24-lakeflow-jobs-and-orchestration/README.md) | Tasks, DAGs, Parallelism, Parameters, Job Compute, Cron/File/Table Triggers, Retries, Repair Runs, Notifications        |
| 25  | [Performance and Optimization](25-performance-and-optimization/README.md)       | Spark UI, Query Profiles, `EXPLAIN`, Shuffle, Small Files, Pruning, Data Skipping, Liquid Clustering, Photon, FinOps    |

### Phase VI — Enterprise Engineering and DevOps

| Ch  | Chapter                                                           | Core Focus                                                                                                         |
| --- | ----------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| 26  | [Governance and Security](26-governance-and-security/README.md)   | Least Privilege, RBAC, ABAC, UC Permissions, PII, GDPR, Encryption, Audit Logs, Network Isolation, Secrets         |
| 27  | [Data Engineering Testing](27-data-engineering-testing/README.md) | Unit, Integration, E2E, PySpark Assertions, SQL/Schema/Contract/Regression Tests, Synthetic Deterministic Fixtures |
| 28  | [Infrastructure as Code](28-infrastructure-as-code/README.md)     | Terraform Fundamentals, State, Modules, Local Testing, AzureRM & Databricks Providers, Remote State, Drift         |
| 29  | [CI/CD and Deployment](29-cicd-and-deployment/README.md)          | Git Workflows, GitHub Actions, Azure DevOps, Declarative Automation Bundles, Targets, Service Principals, Rollback |
| 30  | [Production Engineering](30-production-engineering/README.md)     | Observability, Logging, Alerting, SLAs/SLOs, Incidents, Runbooks, DR, Backfills, System Tables, FinOps             |

### Phase VII — Analytics, ML and AI

| Ch  | Chapter                                                                   | Core Focus                                                                                                               |
| --- | ------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| 31  | [Databricks SQL and Analytics](31-databricks-sql-and-analytics/README.md) | SQL Warehouses, SQL Editor, AI/BI Dashboards, Genie, Query Profiles, Power BI DirectQuery/Import, Semantic Models        |
| 32  | [Machine Learning and AI](32-machine-learning-and-ai/README.md)           | Feature Engineering, MLflow Tracking/Registry, UC Models, Serving, Batch Inference, Vector Search, RAG, MLOps, Mosaic AI |

## Standard Chapter Structure

Every chapter follows the same internal structure so you can navigate directly to theory, architecture, code, troubleshooting, or practice:

- `README.md` — Overview, learning objectives, prerequisites, contents, and environment requirements.
- `01-fundamentals.md` — Foundations, motivation, and problem statement.
- `02-architecture.md` — Architecture, internal components, data flows, and Mermaid diagrams.
- `03-core-concepts.md` — Technical core mechanics and design models.
- `04-implementation.md` — Concrete implementation patterns in Python, PySpark, SQL, YAML, or HCL.
- `05-advanced-topics.md` — Internal behaviour, edge cases, and advanced capabilities.
- `06-best-practices.md` — Engineering standards, decision matrices, and trade-offs.
- `07-troubleshooting.md` — Failure modes, diagnostic workflows, and resolutions.
- `08-production-scenarios.md` — Realistic multi-domain production applications.
- `09-knowledge-check.md` — Technical understanding and interview questions with precise answers and follow-ups.
- `10-summary.md` — Compact revision sheet.
- `REFERENCES.md` — Verified official technical sources.
- `examples/` — Executable code examples with documented environment classification.
- `exercises/` and `solutions/` — Basic, intermediate, and advanced practical tasks with complete separate solutions.

## Execution Environments

Every practical example is explicitly tagged with its required runtime:

| Environment Tag        | Description                                                                                                 |
| ---------------------- | ----------------------------------------------------------------------------------------------------------- |
| `LOCAL_PYTHON`         | Standard Python 3.12 (stdlib / PyYAML / `unittest` / `pytest`) runnable offline without cloud resources     |
| `LOCAL_SQL`            | Local SQL engine (`sqlite3` or DuckDB) runnable offline on deterministic fixtures                           |
| `LOCAL_SPARK`          | Local Apache Spark / PySpark runtime (requires JDK 17+ and PySpark)                                         |
| `LOCAL_DELTA`          | Local PySpark with `delta-spark` package configured                                                         |
| `LOCAL_TERRAFORM`      | Local Terraform CLI (`>= 1.6`, tested on `1.17.3`) using providerless `terraform_data` and `terraform test` |
| `DATABRICKS_WORKSPACE` | Requires an Azure Databricks workspace (Unity Catalog, Auto Loader, Lakeflow, SQL Warehouse, or Mosaic AI)  |
| `AZURE_REQUIRED`       | Requires an Azure subscription with permissions for ADLS Gen2, Entra ID, Key Vault, or networking resources |

## Practical Reference Projects

This knowledge base integrates with existing practical implementations in the repository without duplicating their source code:

- **Formula 1 Lakehouse Reference Project** (`../projects/formula1-lakehouse/` and `../project/`): Continuous end-to-end Medallion implementation (Landing, Bronze, Silver, Gold, Analytics Views, Incremental Load patterns, and Lakeflow Jobs) referenced across Chapters 11, 12, 14–20, 24, and 31.
- **Local SQL, PySpark, Databricks, and Terraform Practice Labs** (`../practice/`): Supplementary deterministic fixtures (`practice/shared/fixture.py`), DuckDB/SQLite SQL runner (`practice/sql/`), PySpark 3.5 and 4.0 exercises (`practice/pyspark/`), and Databricks workspace templates (`practice/databricks/`).
- **Additional Engineering Domains**: Automotive telemetry, vehicle test automation, IoT sensor fleets, manufacturing quality, financial transaction reconciliation, e-commerce order processing, and technical document RAG pipelines are used throughout the chapters to keep core explanations domain-independent.

## Recommended Learning Paths

See [ROADMAP.md](ROADMAP.md) for seven structured study tracks (Databricks Fundamentals, Spark and SQL Refresher, Data Engineering Professional, Azure Databricks Platform Engineer, Production Data Engineer, Technical Interview Preparation, and Data Engineering for ML and AI).

## Source Repository and Tagging Workflow

All practice environments, runnable Databricks `.py` notebooks, Declarative Automation Bundle configurations
(`databricks.yml`), and chapter-completion scripts are maintained in
[CagriCatik/databricks-brick-by-brick](https://github.com/CagriCatik/databricks-brick-by-brick). See
[Local-to-Databricks Development & Sync Best Practices](LOCAL-VS-DATABRICKS-WORKFLOW.md) for local and cloud setup.
