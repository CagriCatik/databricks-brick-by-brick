# 02 — Platform and Lakehouse Architecture

## 1. Architectural Evolution: Data Warehouse to Data Lake to Data Lakehouse

Modern analytical architectures did not appear by accident; each generation emerged to fix concrete structural failures in the generation before it.

```mermaid
flowchart LR
    subgraph G1["1st Gen: Data Warehouse (1980s+)"]
        DW_S["Structured OLTP Sources"] --> DW_E["ETL Pipelines"]
        DW_E --> DW_DB["Proprietary MPP Storage + Compute"]
        DW_DB --> DW_BI["BI Reports and Data Marts"]
    end

    subgraph G2["2nd Gen: Data Lake + Warehouse (2011+)"]
        DL_S["Structured, Semi-Structured, Unstructured"] --> DL_ST["Cheap Object Storage (HDFS / ADLS / S3)"]
        DL_ST --> DL_ML["Data Science and ML"]
        DL_ST --> DL_ETL["Complex Sync ETL"]
        DL_ETL --> DL_DW["Separate Data Warehouse"]
        DL_DW --> DL_BI["BI Dashboards"]
    end

    subgraph G3["3rd Gen: Data Lakehouse (2020+)"]
        LH_S["All Data Types (Batch + Streaming)"] --> LH_ST["Cloud Object Storage + Delta Lake ACID + Unity Catalog"]
        LH_ST --> LH_BI["BI / Databricks SQL / Genie"]
        LH_ST --> LH_ML["Data Science / ML / AI"]
    end
```

### First Generation: Data Warehouses (Early 1980s Onwards)

Organisations built centralised **Data Warehouses** to unify departmental silos into a single, governed source of truth for executive reporting and KPIs. Operational data was extracted, cleansed, conformed into structured schemas, and loaded via **ETL** into subject-specific **data marts**.

Although Data Warehouses delivered strong SQL performance, ACID transactions, and governance, six limitations became acute as data volumes and analytical ambitions expanded:

| Limitation                         | Engineering Detail                                                                                                                                                        |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **No unstructured data**           | Designed for structured relational tables (and limited semi-structured JSON/XML), unable to store raw images, audio, video, vehicle CAN logs, or technical PDFs natively. |
| **Slow onboarding of new sources** | Schema-on-write and upfront ETL delayed data availability until full modelling and cleansing were completed.                                                              |
| **Proprietary lock-in**            | Data lived inside closed, engine-specific storage formats, blocking external engines from reading data directly without costly exports.                                   |
| **Coupled storage and compute**    | Traditional on-premises MPP appliances forced teams to purchase expensive compute nodes merely to expand historical storage capacity.                                     |
| **High storage cost**              | Retaining multi-year raw history at full granularity was economically prohibitive.                                                                                        |
| **Weak DS / ML / AI support**      | SQL-centric execution struggled with iterative machine learning, Python libraries, deep learning, and unstructured feature extraction.                                    |

### Second Generation: Data Lakes (Circa 2011 Onwards)

**Data Lakes** inverted the trade-off by landing structured, semi-structured, and unstructured data directly onto inexpensive distributed storage (HDFS, later cloud object storage such as Azure Data Lake Storage Gen2 and Amazon S3) using open file formats (Parquet, ORC, Avro).

Data Lakes accelerated ingestion and enabled data science at scale, but introduced severe reliability and governance gaps because raw object storage lacks **ACID** transactions (**Atomicity, Consistency, Isolation, Durability**):

- **Partial writes on failure:** A failed Spark job left half-written Parquet files in a directory, requiring manual cleanup before re-running.
- **Inconsistent concurrent reads:** Analysts querying a folder while a pipeline wrote new files observed incomplete, mixed-version snapshots.
- **Expensive updates and GDPR erasure:** Correcting a single record or fulfilling a regulatory deletion request required reading and rewriting entire partitions or files.
- **No table versioning or rollback:** Recovering from a bad deployment meant restoring backups or re-ingesting from scratch.
- **Poor interactive BI performance:** Uncompacted small files, missing statistics, and weak governance forced enterprises into a **two-tier architecture** — maintaining a Data Lake for ML and raw staging, then copying curated subsets into a separate Data Warehouse for BI, alongside separate batch and streaming stacks (**Lambda architecture**). Without disciplined governance, Data Lakes rapidly degraded into untrustworthy **data swamps**.

### Third Generation: The Data Lakehouse

A **Data Lakehouse** combines the **open, low-cost, scalable cloud object storage** of a Data Lake with the **ACID transactions, schema governance, indexing, and SQL performance** of a Data Warehouse on a single unified platform. On Azure Databricks, this convergence rests on two foundational pillars:

1. **Delta Lake** — an open transactional table format layered directly over Parquet files in ADLS Gen2, adding an atomic transaction log (`_delta_log`), snapshot isolation, time travel, `MERGE`/`UPDATE`/`DELETE`, schema enforcement, and unified batch/streaming semantics.
1. **Unity Catalog** — centralised data and AI governance providing a three-level namespace (`catalog.schema.object`), identity-based access controls, fine-grained row/column security, and automated lineage across SQL, Spark, and ML workloads.

### Architectural Comparison Matrix

| Capability                                             | Data Warehouse                        | Data Lake                             | Data Lakehouse                                                    |
| ------------------------------------------------------ | ------------------------------------- | ------------------------------------- | ----------------------------------------------------------------- |
| **BI and Interactive SQL**                             | Strong native support                 | Poor without secondary serving layer  | Strong native support (Databricks SQL + Photon)                   |
| **Data Science, ML, and AI**                           | Limited (requires data export)        | Strong native support                 | Strong native support (direct table, volume, and feature access)  |
| **Structured, Semi-Structured, and Unstructured Data** | Structured (limited semi-structured)  | All data types                        | All data types (Delta tables + Unity Catalog Volumes)             |
| **ACID Transactions and Time Travel**                  | Supported                             | Not supported natively on raw files   | Supported (via Delta Lake / Iceberg transaction logs)             |
| **Open Formats on Low-Cost Object Storage**            | Proprietary or tightly coupled        | Open files on cheap object storage    | Open Parquet-backed tables on cheap cloud object storage          |
| **Unified Batch and Streaming**                        | Primarily batch / micro-batch loading | Often requires separate Lambda stacks | Unified batch and streaming over the same tables                  |
| **Governance and Access Control**                      | Mature table-level governance         | Fragmented file/ACL permissions       | Unified table, view, volume, and model governance (Unity Catalog) |

The Data Lakehouse is an architectural capability, not an automatic guarantee of performance or data quality. Poor table layout, missing data contracts, or unmaintained small files can degrade a Lakehouse just as quickly as an unmanaged lake.

## 2. Azure Databricks Platform Mental Model

Azure Databricks is a managed data and AI platform combining distributed compute, orchestration, governance, analytics, and ML lifecycle tooling over customer-owned cloud object storage. It is **not** a Python library, **not** merely a managed Spark cluster, **not** a traditional single-node database server, **not** a general-purpose file system, and **not** a wholesale replacement for every Azure service.

### The 11 Core Platform Components

| Component                          | Purpose                                                                                                                                            | What It Is Not                                                                                             |
| ---------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| **ADLS Gen2 / Object Storage**     | Durable storage for raw files, Unity Catalog Volumes, and Delta Lake table data.                                                                   | Spark executor memory or a relational SQL engine.                                                          |
| **Apache Spark**                   | Distributed compute engine executing SQL, DataFrame, RDD, and Structured Streaming workloads.                                                      | A storage engine providing table-level ACID transactions on its own.                                       |
| **Delta Lake**                     | Transactional table format over Parquet files providing ACID commits, versioning, `MERGE`, and time travel.                                        | A compute cluster, graphical interface, or workflow orchestrator.                                          |
| **Unity Catalog**                  | Centralised data and AI governance: identity-based access control, three-level metadata namespace, auditing, and lineage.                          | Spark compute or a universal cloud network firewall.                                                       |
| **Databricks Runtime (DBR)**       | Tested, versioned runtime packaging Apache Spark, Python/Scala libraries, Delta optimisations, and Databricks integrations.                        | A single independently versioned PyPI package (`pyspark`).                                                 |
| **Lakeflow Jobs**                  | Task orchestration providing DAG dependencies, schedules, file/table triggers, retries, repair runs, and alerts.                                   | The business transformation logic itself.                                                                  |
| **Lakeflow Declarative Pipelines** | Declarative dataset processing (extending Apache Spark Declarative Pipelines) with dependency planning, expectations, and incremental maintenance. | An automatically correct business contract or substitute for domain modelling.                             |
| **Databricks SQL**                 | Managed SQL analytics experience including SQL Warehouses, SQL Editor, query profiles, and BI connectivity.                                        | A separate mandatory ETL framework or separate copy of storage.                                            |
| **AI/BI Dashboards**               | Publishing governed, query-backed visualisations and data products (alongside **Genie** natural-language spaces) to business consumers.            | Data storage, ingestion middleware, or a data quality validation layer.                                    |
| **MLflow**                         | Experiment tracking, model packaging, Unity Catalog model registration, and model lifecycle integration.                                           | A distributed ETL or data-warehousing engine.                                                              |
| **Photon**                         | Native C++ vectorised execution engine accelerating supported Spark SQL and DataFrame operations.                                                  | A replacement for Spark's entire programming model (custom Python UDFs do not execute natively in Photon). |

### Conceptual Platform Interaction Flow

```mermaid
flowchart TB
    USR["Engineers, Analysts, Applications"] --> WS["Azure Databricks Workspace (Notebooks, Git Folders, SQL, Jobs)"]
    WS --> JOBS["Lakeflow Jobs and Lakeflow Declarative Pipelines"]
    WS --> SQLW["Databricks SQL Warehouses"]
    JOBS --> COMP["Serverless or Classic Compute (DBR + Spark + Photon)"]
    SQLW --> STOR[("ADLS Gen2 Durable Storage (Delta Lake Tables and Volumes)")]
    COMP --> STOR
    UC["Unity Catalog (Identities, Grants, Metadata, Lineage)"] -. "governs" .-> COMP
    UC -. "governs" .-> SQLW
    UC -. "governs" .-> STOR
    STOR --> BI["AI/BI Dashboards, Genie, Power BI"]
    STOR --> ML["MLflow, Feature Engineering, Mosaic AI"]
```

This diagram is a logical view, not a literal Azure VNet topology. A single Unity Catalog metastore can govern tables shared across multiple workspaces within the same cloud region, subject to explicit catalog-workspace bindings and identity grants.

## 3. Account, Workspace, Metastore, and Azure Cloud Boundaries

A frequent source of confusion for engineers returning to Azure Databricks is conflating administrative, execution, governance, and cloud boundaries. Each layer answers a distinct question:

| Boundary                                  | Question Answered                                                                              | Concrete Scope                                                                                                                                       |
| ----------------------------------------- | ---------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Databricks Account**                    | Who owns the enterprise Databricks environment, billing, identity sync, and metastores?        | Top-level administrative boundary managed in the Account Console.                                                                                    |
| **Unity Catalog Metastore**               | What is the governance boundary for catalogues, permissions, storage credentials, and lineage? | One metastore per cloud region; governs `catalog.schema.object`. Account and workspace names are **not** levels in SQL table names.                  |
| **Databricks Workspace**                  | Where do teams collaborate, organise notebooks/Git folders, and execute jobs or SQL queries?   | Development and execution environment (for example, `dev`, `test`, `prod`). Access to a workspace does **not** automatically grant access to tables. |
| **Compute Resource**                      | Where and under what runtime/identity does code execute?                                       | Classic all-purpose/job compute, serverless compute, or SQL Warehouses.                                                                              |
| **Azure Subscription and Resource Group** | How are underlying Azure infrastructure resources billed, isolated, and lifecycle-managed?     | Cloud infrastructure boundary (not a Unity Catalog namespace).                                                                                       |

### Control Plane versus Compute Plane

- **Control Plane:** Managed by Databricks; hosts the web application, workspace metadata, notebooks, job definitions, cluster management services, and Unity Catalog metadata services.
- **Classic Compute Plane (Azure):** Compute VMs run inside the customer's Azure subscription and VNet (configured via VNet injection, private endpoints, and NSGs according to organisational security policy).
- **Serverless Compute Plane:** Operated by Databricks in managed infrastructure with network connectivity controls (such as Network Connectivity Configurations and Private Link where configured). Do not equate serverless with public storage access, nor assume private networking automatically enforces least-privilege data access.

### Core Azure Building Blocks to Recognise

- **ADLS Gen2 Storage Account and Containers:** Hierarchical-namespace object storage holding Delta files and Volumes; accessed via Managed Identities and Access Connectors rather than static account keys.
- **Entra ID Managed Identities and Service Principals:** Non-human identities for production jobs, CI/CD, and storage access; cloud RBAC on storage accounts is distinct from Unity Catalog privileges on tables.
- **Azure Key Vault:** Manages external secrets (for example, third-party API tokens or legacy JDBC passwords); prefer passwordless workload identities wherever supported.
- **VNet, Private Endpoints, DNS, and Firewalls:** Control network reachability. When a pipeline throws an authorisation or storage error, verify whether the block is at the network layer, Azure RBAC layer, or Unity Catalog grant layer rather than blindly relaxing firewall rules.
- **Azure Data Factory (ADF) or External Orchestrators:** Useful when coordinating broader hybrid enterprise workflows outside Databricks; within the Lakehouse, **Lakeflow Jobs** typically owns internal task DAGs. Define orchestration ownership explicitly to avoid duplicate schedules.

## 4. Storage versus Compute Separation

Decoupling durable storage from ephemeral compute is a defining property of the cloud Data Lakehouse:

- **Persistent state lives in storage:** A Delta table written to ADLS Gen2 survives compute termination intact. Both a scheduled Spark job and an interactive Databricks SQL Warehouse can read the exact same Unity Catalog-governed table simultaneously without copying data.
- **Session state is ephemeral:** Python variables, PySpark `DataFrame` handles, temporary views (`CREATE TEMP VIEW`), executor memory caches (`.cache()`), and local NVMe shuffle disks vanish the moment a session ends or a cluster terminates.
- **Operational implications:** Independent scaling reduces resource contention and eliminates idle compute spend during off-peak hours. However, separation does **not** eliminate object-storage I/O latency, storage retention charges, transaction log contention under heavy concurrent writes, or network egress considerations across cloud regions.

### Tables, Files, and Volumes

- A **table** has a logical schema, catalog identity (`catalog.schema.table`), transaction history, and governance rules; files in ADLS Gen2 are merely its physical representation.
- **Managed tables** versus **external tables** differ primarily in **storage lifecycle ownership**: dropping a Unity Catalog managed table marks its underlying data files for deletion (following retention rules), whereas dropping an external table removes only the metadata registration whilst leaving underlying files intact.
- A **Unity Catalog Volume** governs access to non-tabular files (raw CSV/JSON landing drops, XML test reports, PDFs, ML artefacts) rather than row-and-column SQL table semantics.

## 5. File and Table Formats Comparison

Choosing the physical storage format directly determines schema reliability, scan cost, compression efficiency, and transactional safety.

| Format             | Orientation                                                   | Strengths                                                                                                                                                                                                                  | Limitations                                                                                                                                                                          | Typical Lakehouse Role                                                                                                         |
| ------------------ | ------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------ |
| **CSV**            | Row-based text                                                | Universal interchange, human-readable, trivial to export from legacy tools.                                                                                                                                                | Weak or absent typing, fragile quoting/escaping, full-file scans, high storage footprint, frequent schema drift.                                                                     | External landing zone drop only; never a curated analytical serving format.                                                    |
| **JSON**           | Row-based semi-structured text                                | Preserves nested structs, arrays, and sparse fields naturally from APIs and event streams.                                                                                                                                 | Verbose storage overhead, costly parsing, unstable schema inference across sparse batches.                                                                                           | Raw API/event landing zone; convert to typed Delta tables in Bronze/Silver.                                                    |
| **Avro**           | Row-based binary                                              | Compact binary encoding with embedded schema; strong fit for schema-registry streaming interchange (Kafka/Event Hubs) and fast sequential writes.                                                                          | Not optimised for selective analytical column scans or columnar predicate pushdown.                                                                                                  | Streaming message serialisation and high-throughput raw event interchange.                                                     |
| **Parquet**        | Columnar binary                                               | Strongly typed schema, high columnar compression, column pruning, and row-group min/max statistics for fast analytical scans.                                                                                              | Individual Parquet files do **not** provide table-level ACID commits, atomic multi-file overwrites, time travel, or safe concurrent updates.                                         | Physical data-file layer beneath Delta Lake and Iceberg; standalone Parquet only for transient or single-writer local exports. |
| **Delta Lake**     | Columnar table format (Parquet + `_delta_log`)                | Full ACID transactions, optimistic concurrency control, schema enforcement/evolution, `MERGE`/`UPDATE`/`DELETE`, time travel, Liquid Clustering, Deletion Vectors, Change Data Feed, native Azure Databricks optimisation. | Protocol reader/writer feature versions require runtime compatibility checks; periodic maintenance (`OPTIMIZE`, `VACUUM` or predictive optimisation) is needed.                      | Default table format across Bronze, Silver, and Gold layers in Azure Databricks.                                               |
| **Apache Iceberg** | Open columnar table format (Parquet/ORC/Avro + metadata tree) | Open governance, snapshot isolation, hidden partitioning, partition evolution, broad multi-engine ecosystem support.                                                                                                       | Distinct protocol and feature semantics from Delta; cross-format interoperability (for example, via Delta UniForm) requires verifying supported features and target reader versions. | Multi-engine open table environments or interoperable sharing where external consumers mandate Iceberg readers.                |

In [03-core-concepts.md](03-core-concepts.md), we build on this platform architecture to define how teams organise datasets, contracts, ownership, and lineage across domains using the Medallion Architecture, Data Mesh, Data Products, Data Contracts, and the three-tier evidence taxonomy.
