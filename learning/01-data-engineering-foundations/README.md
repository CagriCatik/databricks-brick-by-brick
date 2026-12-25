# Chapter 01 — Data Engineering Foundations

## 1. Chapter Overview

Modern data platforms rarely fail because an engineer chose the wrong syntax for a SQL join; they fail because teams confuse storage with compute, omit explicit contracts between producers and consumers, blur operational and analytical workloads, or adopt distributed infrastructure without a clear architectural justification.

This chapter establishes the conceptual, architectural, and operational foundations for data engineering on **Azure Databricks** and **Apache Spark**.

It introduces the end-to-end **Data Engineering Lifecycle**, contrasts **OLTP** and **OLAP** workloads, compares **ETL** versus **ELT** and **Batch** versus **Streaming** processing paradigms, traces the architectural evolution from **Data Warehouses** and **Data Lakes** to the **Data Lakehouse**, and establishes modern governance pillars including **Data Mesh**, **Data Products**, **Data Contracts**, **Data Ownership**, and **Data Lineage**.

Alongside these vendor-neutral foundations, this chapter introduces the mental model of the Azure Databricks platform, the **Medallion Architecture**, file and table format trade-offs, a rigorous **three-tier evidence taxonomy** (`code present`, `locally validated`, `cloud validated`), and a disciplined decision framework for recognising when a single-server analytical tool outperforms a distributed Lakehouse. All core concepts are illustrated across multiple engineering domains — including **Formula 1 motorsport analytics** (the continuous reference project across this curriculum), automotive vehicle telemetry, test automation, manufacturing IoT, retail, financial transaction reconciliation, and machine learning.

## 2. Learning Objectives

By the end of this chapter, you will be able to:

1. Map any analytical requirement onto the **Data Engineering Lifecycle** and identify the cross-cutting undercurrents (security, data management, DataOps, architecture, orchestration, software engineering) required for production reliability.
1. Select between **OLTP** and **OLAP** storage designs, **ETL** and **ELT** transformation strategies, and **Batch** versus **Streaming** execution models using measurable latency, throughput, replayability, and cost criteria.
1. Explain the historical limitations of **Data Warehouses** and **Data Lakes** and articulate how the **Data Lakehouse** resolves them through open cloud object storage, transactional table formats (**Delta Lake**), and unified governance (**Unity Catalog**).
1. Distinguish the eleven core components of the Azure Databricks platform — including what each component is and what it is not — and separate account, workspace, metastore, compute, and storage boundaries.
1. Design **Medallion Architecture** contracts (Landing, Bronze, Silver, Gold, and Quarantine) across diverse engineering domains without treating the pattern as a rigid three-job template.
1. Specify enforceable **Data Contracts**, assign unambiguous **Data Ownership**, design **Data Products** within or outside a **Data Mesh** topology, and trace end-to-end **Data Lineage** for impact analysis and root-cause debugging.
1. Apply the **three-tier evidence taxonomy** (`code present`, `locally validated`, `cloud validated`) to avoid conflating local prototypes with production cloud readiness, and judge objectively when a single-server tool beats a distributed Databricks deployment.

## 3. Prerequisites

- Practical software engineering experience with Python (functions, data structures, modules, CLI execution) and relational SQL (`SELECT`, `JOIN`, `GROUP BY`, schema design).
- Basic familiarity with cloud infrastructure concepts (object storage, virtual networks, identity and access management).
- No prior production Databricks experience is strictly required, though experienced engineers returning to Azure Databricks will benefit from the updated terminology mapping and platform orientation checklist.

## 4. Required Prior Chapters

None. This is the entry chapter of Phase I (*Platform and Engineering Foundations*) in the [Knowledge Base Curriculum](../README.md).

## 5. Chapter Contents

| File                                                     | Topic                                         | Summary                                                                                                                                                                      |
| -------------------------------------------------------- | --------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [01-fundamentals.md](01-fundamentals.md)                 | Fundamentals and Core Paradigms               | Data Engineering Lifecycle, undercurrents, OLTP vs OLAP, ETL vs ELT, Batch vs Streaming, Formula 1 reference project context                                                 |
| [02-architecture.md](02-architecture.md)                 | Platform and Lakehouse Architecture           | Data Warehouse vs Data Lake vs Data Lakehouse evolution, 11-component Databricks platform model, account/workspace/metastore planes, storage vs compute, 6-format comparison |
| [03-core-concepts.md](03-core-concepts.md)               | Contracts, Governance, and Medallion Design   | Medallion contracts across 6 domains, Data Mesh, Data Products, Data Contracts, Data Ownership, Data Lineage, 3-tier evidence taxonomy                                       |
| [04-implementation.md](04-implementation.md)             | Implementation Patterns                       | Executable patterns for ETL vs ELT replayability, data contract enforcement, column-level lineage graphs, batch vs streaming windowing, and read-only Databricks inspection  |
| [05-advanced-topics.md](05-advanced-topics.md)           | Advanced Mechanics and Edge Cases             | Transaction-log mechanics behind Lakehouse ACID, silent semantic drift, Lambda vs Kappa vs unified Lakehouse, Data Mesh governance mechanics, lineage blind spots            |
| [06-best-practices.md](06-best-practices.md)             | Engineering Standards and Decision Frameworks | Single-server vs Databricks decision framework, compute and format selection matrices, contract versioning rules, terminology migration checklist, workspace UI orientation  |
| [07-troubleshooting.md](07-troubleshooting.md)           | Failure Modes and Diagnostics                 | Diagnosing schema contract breaks, lineage gaps, reconciliation mismatches, late-arriving streaming data, OLTP extraction contention, and evidence overclaiming              |
| [08-production-scenarios.md](08-production-scenarios.md) | Multi-Domain Production Scenarios             | End-to-end architectural walkthroughs for Formula 1 analytics, automotive telemetry, manufacturing IoT, financial payment reconciliation, and prototype-to-cloud promotion   |
| [09-knowledge-check.md](09-knowledge-check.md)           | Knowledge Check and Interview Prep            | 14 technical depth questions (including `ARCH-*` platform questions) with precise answers and structured follow-ups                                                          |
| [10-summary.md](10-summary.md)                           | Compact Revision Sheet                        | High-density summary of models, matrices, anti-patterns, and architectural heuristics                                                                                        |

## 6. Practical Examples

All practical examples in this chapter are documented in [examples/README.md](examples/README.md) and run offline on deterministic synthetic datasets:

| Example                                                                           | Environment Tag | Focus                                                                                                                                                                |
| --------------------------------------------------------------------------------- | --------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [01-etl-vs-elt-pipeline.py](examples/01-etl-vs-elt-pipeline.py)                   | `LOCAL_PYTHON`  | Contrasts ETL transform-before-load with ELT Bronze/Silver/Gold persistence and demonstrates deterministic replay after a business-rule change                       |
| [02-data-contract-validator.py](examples/02-data-contract-validator.py)           | `LOCAL_PYTHON`  | Validates synthetic automotive telemetry and payment records against an explicit Data Contract, routing failures to Quarantine with a fail-closed publication gate   |
| [03-lineage-tracker.py](examples/03-lineage-tracker.py)                           | `LOCAL_PYTHON`  | Builds a table- and column-level lineage DAG across Medallion layers and executes automated upstream root-cause tracing and downstream impact analysis               |
| [04-batch-vs-streaming-simulator.py](examples/04-batch-vs-streaming-simulator.py) | `LOCAL_PYTHON`  | Simulates fixed-schedule batch processing versus event-time micro-batch streaming with watermarks over IoT sensor telemetry, quantifying latency versus completeness |

## 7. Exercises and Solutions

Structured hands-on and failure-oriented exercises are provided in [exercises/README.md](exercises/README.md) with complete worked solutions kept separately:

- **Basic:** [01-basic-exercises.md](exercises/01-basic-exercises.md) | [01-basic-solutions.md](solutions/01-basic-solutions.md)
- **Intermediate:** [02-intermediate-exercises.md](exercises/02-intermediate-exercises.md) | [02-intermediate-solutions.md](solutions/02-intermediate-solutions.md)
- **Advanced:** [03-advanced-exercises.md](exercises/03-advanced-exercises.md) | [03-advanced-solutions.md](solutions/03-advanced-solutions.md)

## 8. Execution Environment Requirements

| Requirement                           | Purpose                                                                                              | Minimum Version / Notes                                                                             |
| ------------------------------------- | ---------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| Python 3                              | Running all `LOCAL_PYTHON` examples and local validation exercises                                   | Python 3.10+ (validated on Python 3.12.10, standard library only — zero external packages required) |
| Azure Databricks Workspace (optional) | Running the read-only Unity Catalog and `SparkSession` inspection snippets in `04-implementation.md` | Databricks Runtime 15.4 LTS, 16.4 LTS, or 17.3 LTS with Unity Catalog enabled                       |

All four chapter examples execute purely with the Python standard library and require no cloud credentials, JVM installation, or external network access.

## 9. Expected Learning Outcomes

Upon completing this chapter and verifying your understanding against the exercises and knowledge check, you will be able to:

- Produce an unambiguous architecture diagram for a new workload showing ingestion, storage layers, contract boundaries, lineage, compute resources, and serving consumers.
- Defend an architectural choice between a single-server analytical database, a Data Warehouse, a Data Lake, and a Data Lakehouse using concrete operational and economic criteria.
- Define table grains, primary/business keys, quarantine rules, and fail-closed reconciliation gates before writing transformation code.
- Communicate system maturity honestly by distinguishing `code present`, `locally validated`, and `cloud validated` evidence.

## 10. Related Chapters

- [Chapter 02 — Azure Cloud Foundations](../02-azure-cloud-foundations/README.md): Azure subscriptions, Entra ID, RBAC, ADLS Gen2, Key Vault, and private networking underlying Azure Databricks.
- [Chapter 03 — Azure Databricks Platform](../03-azure-databricks-platform/README.md): Deep dive into control and compute planes, Account Console, CLI, SDK, and Git folders.
- [Chapter 04 — Databricks Compute](../04-databricks-compute/README.md): Classic versus serverless compute, access modes, DBR LTS versions, Photon, and SQL Warehouses.
- [Chapter 11 — Data Modelling](../11-data-modelling/README.md): Grain specification, normalisation, dimensional star schemas, and SCD patterns.
- [Chapter 12 — Data Lakehouse Architecture](../12-data-lakehouse-architecture/README.md): Detailed Medallion layer contracts, domain boundaries, and the Formula 1 reference architecture.
- [Chapter 13 — Delta Lake](../13-delta-lake/README.md): Transaction log internals (`_delta_log`), optimistic concurrency control, and table maintenance.
- [Chapter 14 — Unity Catalog](../14-unity-catalog/README.md): Three-level namespace governance, ownership, and automated lineage capture.
- [Chapter 22 — Data Quality and Reliability](../22-data-quality-and-reliability/README.md): Operationalising data contracts, expectations, quarantine, and fail-closed publication gates.

## 11. Official References

See [REFERENCES.md](REFERENCES.md) for the complete, dated catalogue of verified official documentation covering Azure Databricks architecture, Delta Lake, Unity Catalog, Medallion design, Lakeflow, and Apache Spark.
