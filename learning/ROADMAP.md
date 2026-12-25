# Learning Roadmap

This roadmap defines **seven targeted learning paths** built over the same 32 authoritative chapters in `learning/`. No chapter content is duplicated; follow the sequence for your current objective and record verifiable study evidence in [PROGRESS.md](PROGRESS.md).

```mermaid
flowchart LR
    CORE["Foundations (Ch 01-06)"] --> SPARK["Spark & SQL (Ch 07-10)"]
    SPARK --> ARCH["Lakehouse, Delta & UC (Ch 11-15)"]
    ARCH --> PIPE["Pipelines & Streaming (Ch 16-21)"]
    PIPE --> PROD["Quality, Lakeflow & Perf (Ch 22-25)"]
    PROD --> ENT["Governance, Testing, IaC & Ops (Ch 26-30)"]
    ENT --> AI["BI, ML & AI (Ch 31-32)"]
```

## Study Schedule

This intensive plan covers all 32 chapters in **17 consecutive days, from 25 December 2026 to 10 January 2027**, with 8 to 10 hours of study per day. The daily workload is based on the length of the chapters.

The time is sufficient for the theory, the core examples, selected exercises and a compact capstone. It is **not** sufficient for every advanced exercise; leave those until after the deadline.

```mermaid
gantt
    title Intensive plan by chapter
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    tickInterval 2day
    todayMarker off
    section I Foundations
    01 Data Engineering Foundations :ch01, 2026-12-25, 12h
    02 Azure Cloud Foundations :ch02, after ch01, 12h
    03 Azure Databricks Platform :ch03, after ch02, 12h
    04 Databricks Compute :ch04, after ch03, 12h
    05 Notebooks and Development :ch05, after ch04, 12h
    06 Python for Data Engineering :ch06, after ch05, 12h
    section II Spark and SQL
    07 Apache Spark Fundamentals :ch07, after ch06, 12h
    08 PySpark DataFrame API :ch08, after ch07, 12h
    09 SQL and Spark SQL :ch09, after ch08, 12h
    10 Advanced Spark Processing :ch10, after ch09, 12h
    section III Architecture and Storage
    11 Data Modelling :ch11, after ch10, 12h
    12 Data Lakehouse Architecture :ch12, after ch11, 12h
    13 Delta Lake :ch13, after ch12, 12h
    Review and catch-up :active, rev, after ch13, 12h
    14 Unity Catalog :ch14, after rev, 12h
    15 Cloud Storage and Connectivity :ch15, after ch14, 12h
    section IV Pipelines and Processing
    16 Data Ingestion :ch16, after ch15, 12h
    17 Bronze Layer :ch17, after ch16, 12h
    18 Silver Layer :ch18, after ch17, 12h
    19 Gold Layer :ch19, after ch18, 12h
    20 Incremental Data Processing :ch20, after ch19, 12h
    21 Streaming Data Processing :ch21, after ch20, 12h
    section V Production Pipelines
    22 Data Quality and Reliability :ch22, after ch21, 8h
    23 Lakeflow Declarative Pipelines :ch23, after ch22, 8h
    24 Lakeflow Jobs and Orchestration :ch24, after ch23, 8h
    25 Performance and Optimization :ch25, after ch24, 8h
    section VI Enterprise Engineering
    26 Governance and Security :ch26, after ch25, 8h
    27 Data Engineering Testing :ch27, after ch26, 8h
    28 Infrastructure as Code :ch28, after ch27, 8h
    29 CI/CD and Deployment :ch29, after ch28, 8h
    30 Production Engineering :ch30, after ch29, 8h
    section VII Analytics ML and AI
    31 Databricks SQL and Analytics :ch31, after ch30, 6h
    32 Machine Learning and AI :ch32, after ch31, 6h
    section Completion
    Formula 1 capstone :active, cap, after ch32, 36h
    Final review :active, fin, after cap, 24h
```

The bars show the order and the day of each topic, not its exact study hours.

### Daily Plan

| Day | Date       | Work                                                                                                                                                   | Goal for the day                                                            |
| --- | ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------- |
| 1   | Fri 25 Dec | [01](01-data-engineering-foundations/README.md), [02](02-azure-cloud-foundations/README.md)                                                            | Set up tools and access; compare OLTP/OLAP, ETL/ELT and lakehouse           |
| 2   | Sat 26 Dec | [03](03-azure-databricks-platform/README.md), [04](04-databricks-compute/README.md)                                                                    | Choose suitable compute and access mode for a workload                      |
| 3   | Sun 27 Dec | [05](05-notebooks-and-development/README.md), [06](06-python-for-data-engineering/README.md)                                                           | Run a tested, typed Python module                                           |
| 4   | Mon 28 Dec | [07](07-apache-spark-fundamentals/README.md), [08](08-pyspark-dataframe-api/README.md)                                                                 | Explain jobs, stages, tasks and shuffles; write DataFrame transformations   |
| 5   | Tue 29 Dec | [09](09-sql-and-spark-sql/README.md), [10](10-advanced-spark-processing/README.md)                                                                     | Read an execution plan and justify a join strategy                          |
| 6   | Wed 30 Dec | [11](11-data-modelling/README.md), [12](12-data-lakehouse-architecture/README.md)                                                                      | Define a grain and model a star schema                                      |
| 7   | Thu 31 Dec | [13](13-delta-lake/README.md), Review and catch-up                                                                                                     | Explain `_delta_log`, `MERGE` and conflicts; close gaps from chapters 01–12 |
| 8   | Fri 1 Jan  | [14](14-unity-catalog/README.md), [15](15-cloud-storage-and-connectivity/README.md)                                                                    | Design governed access to tables and storage                                |
| 9   | Sat 2 Jan  | [16](16-data-ingestion/README.md), [17](17-bronze-layer/README.md)                                                                                     | Load files incrementally and repeatably                                     |
| 10  | Sun 3 Jan  | [18](18-silver-layer/README.md), [19](19-gold-layer/README.md)                                                                                         | Cleanse, quarantine and publish a reconciled fact table                     |
| 11  | Mon 4 Jan  | [20](20-incremental-data-processing/README.md), [21](21-streaming-data-processing/README.md)                                                           | Explain CDC, SCD Type 2, watermarks and checkpoints                         |
| 12  | Tue 5 Jan  | [22](22-data-quality-and-reliability/README.md), [23](23-lakeflow-declarative-pipelines/README.md), [24](24-lakeflow-jobs-and-orchestration/README.md) | Add quality gates and orchestrate with safe retries                         |
| 13  | Wed 6 Jan  | [25](25-performance-and-optimization/README.md), [26](26-governance-and-security/README.md), [27](27-data-engineering-testing/README.md)               | Diagnose a slow query; restrict access; test a transformation               |
| 14  | Thu 7 Jan  | [28](28-infrastructure-as-code/README.md), [29](29-cicd-and-deployment/README.md), [30](30-production-engineering/README.md)                           | Explain a deployment, its rollback and its service objectives               |
| 15  | Fri 8 Jan  | [31](31-databricks-sql-and-analytics/README.md), [32](32-machine-learning-and-ai/README.md), Formula 1 capstone                                        | Serve data for BI and ML; start the capstone                                |
| 16  | Sat 9 Jan  | Formula 1 capstone                                                                                                                                     | Finish the capstone and explain its design aloud                            |
| 17  | Sun 10 Jan | Final review                                                                                                                                           | Repeat all weak topics and the knowledge checks                             |

### Structure of a Study Day

| Block    | Time  | Activity                                                                               |
| -------- | ----- | -------------------------------------------------------------------------------------- |
| Recall   | 0.5 h | Answer yesterday's weak questions without notes                                        |
| Theory   | 3.5 h | Read files `01` to `08` of the day's chapters; use `10-summary.md` for familiar topics |
| Practice | 3.5 h | Run the core examples; solve one basic and one intermediate exercise per chapter       |
| Check    | 1 h   | Answer `09-knowledge-check.md` aloud, then compare the answers                         |
| Wrap-up  | 0.5 h | Record scores and gaps in [PROGRESS.md](PROGRESS.md)                                   |

This adds up to 9 hours. On an 8-hour day, shorten practice; on a 10-hour day, add an advanced exercise. Plan breaks separately.

### Databricks Courses

Databricks Free Edition offers its own courses. The available ones take about 82 hours in total, which is too long for this plan. A course therefore **replaces the practice block of the day**; it is not added to it. Titles and durations are those shown in the course catalogue in December 2026.

**Recommended (13 h 50 min):** They cover platform skills that cannot be practised locally.

| Day | Course                                                       | Duration   | Chapters |
| --- | ------------------------------------------------------------ | ---------- | -------- |
| 2   | Get started with Databricks for data engineering             | 3 h 55 min | 03, 04   |
| 12  | Build data pipelines with Apache Spark Declarative Pipelines | 4 h 00 min | 23       |
| 13  | Deploy workloads with Lakeflow Jobs                          | 4 h 40 min | 24       |
| 15  | Create Unity Catalog metric views                            | 55 min     | 31       |
| 15  | Create and share an AI/BI dashboard                          | 20 min     | 31       |

**Optional (20 h 30 min):** Choose one only if you are on schedule, or select the lessons on topics that are still unclear.

| Day  | Course                                         | Duration   | Chapters  |
| ---- | ---------------------------------------------- | ---------- | --------- |
| 8    | Get started with data governance on Databricks | 4 h 05 min | 14, 26    |
| 9–10 | Data ingestion with Lakeflow Connect           | 5 h 55 min | 16        |
| 11   | Building ETL pipelines with SQL                | 5 h 30 min | 09, 18–20 |
| 14   | DevOps essentials for Databricks               | 5 h 00 min | 27, 29    |

**After 10 January:**

| Area                      | Courses                                                                                                                                                                                                                                                                                                                  | Duration    |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------- |
| Machine learning and AI   | Get started with Databricks for machine learning; Get started with Databricks for generative AI; Get started with AI agents on Databricks                                                                                                                                                                                | 10 h 35 min |
| Analytics                 | AI/BI for data analysts; SQL analytics on Databricks; Get started with SQL analytics and BI on Databricks; Get started with Databricks for data warehousing; Building semantic models in Databricks with UC metric views; Building reliable conversational agents with Genie; Custom Dumbbell Chart; Custom Pareto Chart | 24 h 25 min |
| Applications and Lakebase | Get started with Databricks Apps; Building enterprise applications with Databricks Apps; Get started with Lakebase; Lakebase app integration and management                                                                                                                                                              | 12 h 00 min |
| No-code ETL               | No code ETL with Lakeflow Designer                                                                                                                                                                                                                                                                                       | 40 min      |

Work through a course with a question in mind and skip lessons you can already explain. On days with a course, solve only one exercise from the repository.

### Using Databricks Free Edition

[Databricks Free Edition](https://docs.databricks.com/gcp/en/getting-started/free-edition-limitations) is sufficient for most of the practice, but it is not Azure Databricks. It offers serverless compute only and has a usage quota. The [CLI cheat sheet](CLI-CHEATSHEET.md) contains the matching commands.

| Chapters           | With Free Edition                         | Alternative or limit                                                                         |
| ------------------ | ----------------------------------------- | -------------------------------------------------------------------------------------------- |
| 01, 06, 11, 27     | Mostly independent of the workspace       | Run the local Python and SQL examples                                                        |
| 02, 15             | Theory only for Azure resources           | Azure identities, networking and ADLS Gen2 require an Azure subscription                     |
| 03, 04             | Workspace, serverless compute, CLI        | No account console, classic clusters, pools or compute policies; study them as theory        |
| 05, 08, 09, 12, 13 | Practice possible in Python and SQL       | No Scala or R; load files through volumes rather than DBFS                                   |
| 07, 10, 25         | DataFrames, plans and query profiles      | No RDD API and no Spark UI; use local Spark for both                                         |
| 14, 26             | Catalogs, volumes and grants              | No SSO, SCIM or private networking; study account administration as theory                   |
| 16 to 20, 22       | Practice possible with files in volumes   | No Lakeflow Connect database connectors that use CDC; outbound internet access is restricted |
| 21                 | Structured Streaming with `availableNow`  | `processingTime` is not supported in serverless notebooks and jobs                           |
| 23, 24, 29         | Pipelines, jobs and bundles               | One active pipeline per type and five concurrent job tasks; omit cluster settings            |
| 28                 | Local Terraform tests                     | Azure resources require a subscription                                                       |
| 30, 31             | Monitoring concepts, dashboards and Genie | One SQL warehouse of size 2X-Small                                                           |
| 32                 | MLflow and small models                   | No GPU serving; one AI Search endpoint                                                       |

If the quota is exceeded, compute is unavailable for the rest of the day. Therefore, develop with small datasets, stop running queries that are no longer needed and use the local examples as a reserve.

### If You Fall Behind

1. Omit the optional courses first, then the recommended course on day 15.
1. Use the catch-up block on day 7 and shorten the capstone on day 15 if necessary.
1. Reduce chapters 02, 03, 28, 31 and 32 to `03-core-concepts.md`, `10-summary.md` and the knowledge check.
1. Do not shorten chapters 07, 09, 10, 11, 13, 14, 20 and 21. They contain the central concepts on which the others build.
1. Keep day 17 free of new material. Repeat every chapter scored below `2`.

To move the plan, replace `2026-12-25` in the first diagram entry; all following entries move with it. The dates in the table must be changed separately.

## Path 1 — Databricks Fundamentals

**Audience:** Engineers onboarding to Azure Databricks or refreshing core platform concepts after time away.

1. [01 Data Engineering Foundations](01-data-engineering-foundations/README.md) — Lakehouse mental model, Medallion contracts, ETL/ELT.
1. [02 Azure Cloud Foundations](02-azure-cloud-foundations/README.md) — Subscriptions, Entra ID, ADLS Gen2, RBAC, Key Vault.
1. [03 Azure Databricks Platform](03-azure-databricks-platform/README.md) — Control vs Compute planes, workspace UI, CLI, Git folders.
1. [04 Databricks Compute](04-databricks-compute/README.md) — Serverless vs Classic, access modes, DBR LTS, Photon, quotas.
1. [05 Notebooks and Development](05-notebooks-and-development/README.md) — Magic commands, `dbutils`, widgets, debugging, modular code.
1. [12 Data Lakehouse Architecture](12-data-lakehouse-architecture/README.md) — Medallion responsibilities and Formula 1 reference layout.
1. [13 Delta Lake](13-delta-lake/README.md) — `_delta_log`, ACID guarantees, time travel, `MERGE`.
1. [14 Unity Catalog](14-unity-catalog/README.md) — Metastore, 3-level namespace, volumes, managed vs external objects.

## Path 2 — Spark and SQL Refresher

**Audience:** Experienced engineers focusing specifically on distributed execution mechanics, PySpark idioms, advanced SQL, and query tuning.

1. [06 Python for Data Engineering](06-python-for-data-engineering/README.md) — Configuration-driven design, type hints, `pytest`, packaging.
1. [07 Apache Spark Fundamentals](07-apache-spark-fundamentals/README.md) — Driver/executors, DAGs, stages, tasks, lazy evaluation.
1. [08 PySpark DataFrame API](08-pyspark-dataframe-api/README.md) — Explicit schemas, nested types, joins, deduplication, expressions.
1. [09 SQL and Spark SQL](09-sql-and-spark-sql/README.md) — Logical execution order, 3-valued logic, windows (`ROWS`/`RANGE`), gaps and islands, ANSI SQL.
1. [10 Advanced Spark Processing](10-advanced-spark-processing/README.md) — Catalyst, Tungsten, AQE, broadcast/sort-merge joins, skew, salting, Arrow/Pandas UDFs.
1. [11 Data Modelling](11-data-modelling/README.md) — Grain, star schemas, fact additivity, SCD Type 2, fan-out prevention.
1. [25 Performance and Optimization](25-performance-and-optimization/README.md) — Spark UI, query profiles, `EXPLAIN`, shuffle, file sizing, Liquid Clustering, Photon.

## Path 3 — Data Engineering Professional

**Audience:** Full end-to-end Lakehouse pipeline builders delivering batch, incremental, streaming, and declarative production pipelines.

1. Phase I Foundations: [01](01-data-engineering-foundations/README.md), [03](03-azure-databricks-platform/README.md), [04](04-databricks-compute/README.md), [05](05-notebooks-and-development/README.md), [06](06-python-for-data-engineering/README.md).
1. Phase II Core Processing: [07](07-apache-spark-fundamentals/README.md), [08](08-pyspark-dataframe-api/README.md), [09](09-sql-and-spark-sql/README.md), [10](10-advanced-spark-processing/README.md).
1. Phase III Architecture and Storage: [11](11-data-modelling/README.md), [12](12-data-lakehouse-architecture/README.md), [13](13-delta-lake/README.md), [14](14-unity-catalog/README.md), [15](15-cloud-storage-and-connectivity/README.md).
1. Phase IV Pipelines: [16 Data Ingestion](16-data-ingestion/README.md), [17 Bronze](17-bronze-layer/README.md), [18 Silver](18-silver-layer/README.md), [19 Gold](19-gold-layer/README.md), [20 Incremental](20-incremental-data-processing/README.md), [21 Streaming](21-streaming-data-processing/README.md).
1. Phase V Production Pipelines: [22 Data Quality](22-data-quality-and-reliability/README.md), [23 Lakeflow Declarative Pipelines](23-lakeflow-declarative-pipelines/README.md), [24 Lakeflow Jobs](24-lakeflow-jobs-and-orchestration/README.md), [25 Performance](25-performance-and-optimization/README.md).
1. Phase VII Serving: [31 Databricks SQL and Analytics](31-databricks-sql-and-analytics/README.md).

## Path 4 — Azure Databricks Platform Engineer

**Audience:** Platform and infrastructure engineers responsible for landing zones, security boundaries, governance, IaC, and multi-environment deployment.

1. [02 Azure Cloud Foundations](02-azure-cloud-foundations/README.md) — Entra ID, RBAC, VNets, Private Endpoints, Key Vault, Azure Monitor.
1. [03 Azure Databricks Platform](03-azure-databricks-platform/README.md) — Account console, control/compute planes, SDK, CLI, REST API.
1. [04 Databricks Compute](04-databricks-compute/README.md) — Compute policies, access modes, serverless governance, quota management.
1. [14 Unity Catalog](14-unity-catalog/README.md) — Metastores, workspace bindings, credentials, external locations, Delta Sharing.
1. [15 Cloud Storage and Connectivity](15-cloud-storage-and-connectivity/README.md) — Access Connectors, managed identities, OAuth, Lakehouse Federation, network isolation.
1. [26 Governance and Security](26-governance-and-security/README.md) — Least privilege, RBAC, ABAC, RLS/column masks, GDPR, encryption, audit logs.
1. [28 Infrastructure as Code](28-infrastructure-as-code/README.md) — Terraform modules, AzureRM and Databricks providers, remote state, drift.
1. [29 CI/CD and Deployment](29-cicd-and-deployment/README.md) — Declarative Automation Bundles, GitHub Actions, Azure DevOps, service principals, promotion.
1. [30 Production Engineering](30-production-engineering/README.md) — System tables (`system.billing.usage`, `system.access.audit`), FinOps, DR.

## Path 5 — Production Data Engineer

**Audience:** Senior engineers focused on reliability, testing, fail-closed pipelines, observability, incident response, and cost engineering.

1. [13 Delta Lake](13-delta-lake/README.md) — OCC, concurrency conflicts, retention, `VACUUM`, `RESTORE`, Liquid Clustering.
1. [20 Incremental Data Processing](20-incremental-data-processing/README.md) — Idempotent `MERGE`, cross-batch conflicts, late data, backfills.
1. [21 Streaming Data Processing](21-streaming-data-processing/README.md) — Checkpoints, watermarks, `foreachBatch` idempotency, Kafka/Event Hubs.
1. [22 Data Quality and Reliability](22-data-quality-and-reliability/README.md) — Data contracts, quarantine, reconciliation, fail-closed publication gates.
1. [23 Lakeflow Declarative Pipelines](23-lakeflow-declarative-pipelines/README.md) — Expectations, event logs, `AUTO CDC`.
1. [24 Lakeflow Jobs and Orchestration](24-lakeflow-jobs-and-orchestration/README.md) — Repair runs, concurrency controls, triggers, notifications.
1. [25 Performance and Optimization](25-performance-and-optimization/README.md) — Spark UI triage, 10-step optimisation priority, benchmarking.
1. [27 Data Engineering Testing](27-data-engineering-testing/README.md) — Testing pyramid, hostile fixtures, invariant/property checks, contract tests.
1. [28 Infrastructure as Code](28-infrastructure-as-code/README.md) and [29 CI/CD and Deployment](29-cicd-and-deployment/README.md) — Reproducible deployments and 4-way rollback separation.
1. [30 Production Engineering](30-production-engineering/README.md) — SLAs/SLOs/SLIs, runbooks, system tables, FinOps, postmortems.

## Path 6 — Technical Interview Preparation

**Audience:** Experienced engineers preparing for Senior Data Engineer / Databricks Architect technical discussions. Focus on mechanisms, trade-offs, failure diagnosis, and evidence hygiene (distinguishing local validation from cloud validation).

### Priority Tier 1 (Core Technical Depth)

- **Spark and SQL Internals:** [07](07-apache-spark-fundamentals/README.md), [08](08-pyspark-dataframe-api/README.md), [09](09-sql-and-spark-sql/README.md), [10](10-advanced-spark-processing/README.md)
- **Modelling, Lakehouse, Delta, Unity Catalog:** [11](11-data-modelling/README.md), [12](12-data-lakehouse-architecture/README.md), [13](13-delta-lake/README.md), [14](14-unity-catalog/README.md)
- **Incremental and Streaming Guarantees:** [20](20-incremental-data-processing/README.md), [21](21-streaming-data-processing/README.md)
- **Reliability, Pipelines, Orchestration, Tuning:** [22](22-data-quality-and-reliability/README.md), [23](23-lakeflow-declarative-pipelines/README.md), [24](24-lakeflow-jobs-and-orchestration/README.md), [25](25-performance-and-optimization/README.md)
- **Testing, Terraform, CI/CD, Production Ops:** [27](27-data-engineering-testing/README.md), [28](28-infrastructure-as-code/README.md), [29](29-cicd-and-deployment/README.md), [30](30-production-engineering/README.md)

### Priority Tier 2 (Platform, Security, Serving, and AI)

- **Cloud and Platform:** [02](02-azure-cloud-foundations/README.md), [03](03-azure-databricks-platform/README.md), [04](04-databricks-compute/README.md)
- **Enterprise Governance:** [26](26-governance-and-security/README.md)
- **Analytics and BI Integration:** [31](31-databricks-sql-and-analytics/README.md)
- **ML and RAG Data Engineering:** [32](32-machine-learning-and-ai/README.md)

Use each chapter's `09-knowledge-check.md` and `08-production-scenarios.md` for timed verbal rehearsal, and validate hands-on SQL/PySpark skills with `../practice/EXERCISES.md`.

## Path 7 — Data Engineering for ML and AI

**Audience:** Data engineers building governed feature pipelines, MLflow workflows, vector indexes, and Retrieval-Augmented Generation (RAG) backends on Azure Databricks.

1. [06 Python for Data Engineering](06-python-for-data-engineering/README.md) — Reproducible packaging, `uv`, API clients, testing.
1. [08 PySpark DataFrame API](08-pyspark-dataframe-api/README.md) and [10 Advanced Spark Processing](10-advanced-spark-processing/README.md) — Arrow, Pandas UDFs, distributed feature transforms.
1. [13 Delta Lake](13-delta-lake/README.md) — Time travel for training dataset reproducibility, Change Data Feed for vector sync.
1. [14 Unity Catalog](14-unity-catalog/README.md) and [26 Governance and Security](26-governance-and-security/README.md) — Governed volumes, UC models, permission-aware RAG retrieval, PII masking.
1. [20 Incremental Data Processing](20-incremental-data-processing/README.md) — Point-in-time joins and leakage-free historical snapshots.
1. [22 Data Quality and Reliability](22-data-quality-and-reliability/README.md) — Data contracts and drift checks upstream of models.
1. [32 Machine Learning and AI](32-machine-learning-and-ai/README.md) — Feature Engineering in UC, MLflow tracking/registry, Model Serving, Batch Inference, Databricks AI Search (formerly Vector Search), RAG, MLOps.
