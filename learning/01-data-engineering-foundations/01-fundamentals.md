# 01 — Fundamentals and Core Paradigms

## 1. What Data Engineering Is and Why It Exists

Data engineering is the discipline of designing, building, and operating the systems that move raw operational and external data from source systems into trustworthy, performant, and governed datasets ready for analytics, operational reporting, and machine learning.

Software applications generate data to serve immediate transactions: recording a payment, emitting a vehicle telemetry frame, logging a Formula 1 lap split, or capturing a factory sensor reading. That operational representation is optimised for fast, concurrent point writes and single-entity reads, not for multi-year cross-entity analysis, regulatory auditability, or feature extraction. Without a dedicated engineering layer between source systems and analytical consumers, organisations encounter four predictable failures:

1. **Operational contention:** Heavy analytical aggregations lock or saturate production databases, degrading customer-facing latency.
1. **Semantic inconsistency:** Different teams extract raw data independently and apply divergent definitions of revenue, downtime, or lap validity, producing irreconcilable dashboards.
1. **Fragile point-to-point coupling:** Downstream consumers query upstream database tables directly, so any upstream application refactor silently breaks reporting and models.
1. **Unverifiable provenance:** When a regulatory report or machine learning prediction is questioned, nobody can reconstruct which source records, schema version, and transformation logic produced the output.

Data engineering solves these problems by introducing decoupled ingestion, durable versioned storage, deterministic transformations, explicit contracts, and automated governance.

## 2. The Data Engineering Lifecycle

The **Data Engineering Lifecycle** provides a structured mental model for breaking down any analytical system into five sequential technical stages supported by six cross-cutting undercurrents.

```mermaid
flowchart LR
    GEN["1. Generation (OLTP, IoT, APIs, Files)"] --> ING["3. Ingestion (Batch, CDC, Streaming)"]
    ING --> STO["2. Storage (Object Store, Delta Tables)"]
    STO --> TRF["4. Transformation (Clean, Model, Enrich)"]
    TRF --> STO
    TRF --> SRV["5. Serving (BI, SQL, ML, Data Products)"]

    subgraph UC["Cross-Cutting Undercurrents"]
        direction LR
        U1["Security"]
        U2["Data Management"]
        U3["DataOps"]
        U4["Data Architecture"]
        U5["Orchestration"]
        U6["Software Engineering"]
    end

    UC -. "governs and supports" .-> ING
    UC -. "governs and supports" .-> STO
    UC -. "governs and supports" .-> TRF
    UC -. "governs and supports" .-> SRV
```

### Core Stages

| Stage                 | Primary Responsibility                                                                                            | Key Engineering Concerns                                                                                                              | Azure Databricks Mapping                                                                                                            |
| --------------------- | ----------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| **1. Generation**     | Source systems create events, records, or files (ERP, payment gateways, CAN-bus loggers, Formula 1 timing feeds). | Schema stability, rate of change, deletion semantics (hard vs soft deletes), timezone discipline, producer ownership.                 | External systems; Databricks does not own source generation, though Lakehouse Federation can query sources directly.                |
| **2. Storage**        | Persists raw, intermediate, and curated data durably across the entire lifecycle.                                 | Object layout, file format, ACID transactions, retention, encryption, lifecycle tiering, storage-compute separation.                  | ADLS Gen2 object storage + **Delta Lake** tables + **Unity Catalog** Volumes.                                                       |
| **3. Ingestion**      | Moves data reliably from source systems into the analytical platform.                                             | Pull vs push, full vs incremental, Change Data Capture (CDC), schema drift, corrupt-record capture, idempotency.                      | **Auto Loader**, `COPY INTO`, **Lakeflow Connect**, Structured Streaming, REST/JDBC extractors.                                     |
| **4. Transformation** | Validates, cleans, deduplicates, joins, models, and aggregates raw data into business-meaningful structures.      | Explicit grain, deterministic deduplication, late-arriving data, slowly changing dimensions, quarantine handling, compute efficiency. | **Apache Spark** (PySpark, Spark SQL), **Lakeflow Declarative Pipelines**, **Photon**.                                              |
| **5. Serving**        | Exposes curated datasets to downstream consumers with predictable latency and governance.                         | Concurrency, query latency, semantic consistency, access control, freshness SLAs, model feature parity.                               | **Databricks SQL** Warehouses, **AI/BI Dashboards**, **Genie**, Delta Sharing, **Mosaic AI** Feature Engineering and Model Serving. |

### Cross-Cutting Undercurrents

Storage, ingestion, transformation, and serving cannot operate reliably in isolation. Six undercurrents cut across every stage:

- **Security:** Least-privilege access, encryption in transit and at rest, secret management, network isolation, and audit logging.
- **Data Management:** Governance, master data, metadata catalogues, data quality rules, lineage, retention, and regulatory compliance (for example, GDPR erasure).
- **DataOps:** Automated testing, CI/CD, observability, incident response, and reproducible deployments across development, staging, and production environments.
- **Data Architecture:** Conscious trade-offs around latency, cost, scalability, coupling, and component boundaries before selecting specific tools.
- **Orchestration:** Scheduling, dependency management, retries, backfills, concurrency limits, and failure notifications (**Lakeflow Jobs**).
- **Software Engineering:** Modular, version-controlled, type-checked, testable code rather than ad-hoc, unreviewed scripts.

## 3. OLTP versus OLAP

Understanding the structural divide between **Online Transaction Processing (OLTP)** and **Online Analytical Processing (OLAP)** explains why operational databases make poor analytical engines and why analytical lakehouses make poor transactional application backends.

### Internal Mechanics Behind the Divide

- **Row-oriented storage (OLTP):** Databases such as PostgreSQL, SQL Server, and Oracle store all columns of a single record contiguously on disk pages (`[id=1, driver="VER", lap=12, ms=81420]`). Fetching or updating one record requires reading or locking a single page via a B-tree index. However, computing the average lap time across 500 million rows forces the engine to read every unused column (driver notes, weather text, audit strings) from disk into memory.
- **Column-oriented storage (OLAP):** Analytical engines and formats such as Parquet and **Delta Lake** store all values of a single column contiguously (`ms=[81420, 81510, 80995, ...]`). Queries selecting 3 columns out of 120 read only 3 column chunks, achieve substantially higher compression ratios (dictionary encoding, run-length encoding, delta encoding over homogeneous types), and enable vectorised CPU execution (**Photon** in Databricks). Conversely, updating a single row in a columnar file is expensive because columnar stripes are immutable and require rewriting a file or recording a deletion vector.

### Structured Comparison

| Dimension               | OLTP (Transactional)                                                                              | OLAP (Analytical)                                                                                        |
| ----------------------- | ------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| **Primary Workload**    | High-frequency, short point reads and writes (insert order, debit account, update sensor status). | Complex multi-table scans, aggregations, window functions, and historical trend analysis.                |
| **Data Model**          | Highly normalised (typically 3NF) to eliminate write anomalies and duplicate state.               | Denormalised or dimensional (Star/Snowflake schemas, wide feature tables) to minimise runtime join cost. |
| **Storage Layout**      | Row-oriented pages with B-tree / hash indexes.                                                    | Columnar files (Parquet / Delta) with min/max zone maps, Bloom filters, and clustering.                  |
| **Latency Profile**     | Single-digit milliseconds per transaction.                                                        | Seconds to minutes (interactive BI) or minutes to hours (large-scale batch transformations).             |
| **Concurrency Pattern** | Thousands to hundreds of thousands of short concurrent transactions.                              | Tens to hundreds of heavy concurrent analytical queries or scheduled batch pipelines.                    |
| **Historical Depth**    | Current operational state (often purged or archived after months).                                | Multi-year historical snapshots, slowly changing dimensions, and full audit trails.                      |
| **Example Systems**     | Azure SQL Database, PostgreSQL, Cosmos DB, Oracle.                                                | Azure Databricks Lakehouse (Delta Lake + Spark + Databricks SQL), Snowflake, BigQuery.                   |

### When Not to Mix Them

Running heavy analytical queries against an OLTP replica still risks replication lag, buffer-pool eviction, and query timeouts once joins span billions of historical rows. Conversely, using Delta Lake as a low-latency OLTP store for single-row user-facing writes causes severe small-file proliferation and optimistic concurrency conflicts. Even modern Hybrid Transactional/Analytical Processing (HTAP) engines involve trade-offs; for enterprise analytics across multiple source systems, decoupling OLAP into a dedicated Lakehouse remains standard practice.

## 4. ETL versus ELT

Both **ETL (Extract, Transform, Load)** and **ELT (Extract, Load, Transform)** move data from source systems into an analytical destination, but they differ fundamentally in *where* transformation occurs and *whether raw data is preserved before business rules are applied*.

```mermaid
flowchart TD
    subgraph ETL["ETL: Transform Before Load"]
        S1["Source Systems"] --> E1["Extract"]
        E1 --> T1["External Transform Engine (Filter, Aggregate, Schema Map)"]
        T1 --> L1["Load Curated Data into Target Warehouse"]
    end

    subgraph ELT["ELT: Load Raw First, Transform Inside Platform"]
        S2["Source Systems"] --> E2["Extract"]
        E2 --> L2["Load Raw Data into Lakehouse Bronze"]
        L2 --> T2["Transform Inside Platform (Spark / SQL to Silver and Gold)"]
    end
```

### Detailed Comparison

| Criterion                         | ETL (Extract, Transform, Load)                                                                                                 | ELT (Extract, Load, Transform)                                                                                             |
| --------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------- |
| **Historical Driver**             | Expensive, tightly coupled warehouse storage and compute in on-premises MPP appliances.                                        | Cheap, elastic cloud object storage (ADLS Gen2) and scalable distributed compute (Spark / Photon).                         |
| **Raw Data Preservation**         | Raw source payloads are typically discarded or archived outside the warehouse; only transformed rows land.                     | Raw source data is landed intact in the **Bronze** layer with ingestion metadata before cleansing.                         |
| **Replayability on Rule Change**  | Difficult or impossible without re-extracting historical snapshots from upstream OLTP systems (which may have purged history). | Straightforward: re-run Silver/Gold transformations directly against immutable Bronze history.                             |
| **Time to Ingest New Sources**    | Slower: full schema mapping and business logic must be finalised before loading.                                               | Faster: ingest raw data first, then iterate on Silver/Gold models as business requirements clarify.                        |
| **Sensitive Data (PII) Handling** | Advantageous when regulations forbid landing unmasked PII or secrets into the analytical platform; masking happens in flight.  | Requires strict Bronze access controls, encryption, column masks, or a pre-landing tokenisation step for regulated fields. |
| **Compute Placement**             | Dedicated external ETL server or middleware (often a scaling bottleneck).                                                      | Elastic cloud compute inside the Lakehouse, scaling independently per workload.                                            |

### The Real-World Hybrid Pattern (EtLT)

Production platforms rarely use pure ETL or pure ELT exclusively. A common pattern — sometimes called **EtLT** — performs lightweight, non-destructive pre-load processing (such as stripping forbidden secrets, tokenising direct PII, validating transport framing, or compressing raw files) before loading into **Bronze**, followed by full business transformations inside Azure Databricks (**Silver** and **Gold**).

## 5. Batch versus Streaming Processing

Every data pipeline operates along a **latency spectrum** from periodic bulk execution to continuous event-by-event processing. Choosing the right point on that spectrum is an economic and architectural decision, not a prestige contest.

### Definitions and Mechanics

- **Batch processing** accumulates records over a bounded time interval (hourly, daily, monthly) and processes the complete bounded dataset in scheduled runs. Because the input is finite and known upfront, batch jobs achieve high throughput, efficient columnar compression, straightforward sorting/compaction, and simple failure recovery (re-run the bounded slice).
- **Streaming processing** treats data as an unbounded, continuously arriving sequence of events. Systems process records incrementally — either in **micro-batches** (Apache Spark Structured Streaming, processing small bounded slices every few hundred milliseconds to seconds) or **record-at-a-time** (Apache Flink, Kafka Streams) — maintaining durable checkpoints and state stores for aggregations, deduplication, and windowed joins.

### Latency, Complexity, and Cost Trade-Offs

| Dimension                      | Batch Processing                                                                                                  | Micro-Batch Streaming (Spark Structured Streaming)                                                                                   | Continuous Low-Latency Streaming                                                                      |
| ------------------------------ | ----------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------- |
| **Typical End-to-End Latency** | Minutes to 24 hours.                                                                                              | Seconds to a few minutes (or near-real-time with low-latency triggers).                                                              | Milliseconds to sub-second.                                                                           |
| **Compute Cost Profile**       | Lowest: ephemeral job compute starts, processes densely, and terminates.                                          | Moderate: continuous clusters cost more; `AvailableNow` triggered micro-batches combine streaming statefulness with batch economics. | Highest: always-on distributed state, strict memory provisioning, and dedicated operational tooling.  |
| **State Management**           | Minimal: full or partition-scoped recomputation.                                                                  | Checkpointed state stores, event-time watermarks, and incremental Delta sinks.                                                       | Complex distributed state snapshots, exact-once sink coordination, and low-latency rebalancing.       |
| **Late-Arriving Data**         | Handled via lookback windows or partition overwrites.                                                             | Handled via watermarks (bounded lateness) or `MERGE` upserts into Delta Lake.                                                        | Requires explicit side-outputs or re-processing pipelines once watermark passes.                      |
| **Operational Complexity**     | Low: clear run boundaries, easy reconciliation against source totals.                                             | Moderate: checkpoint compatibility, small-file compaction, and schema evolution discipline.                                          | High: backpressure, state migration on code upgrades, continuous on-call monitoring.                  |
| **Best-Fit Use Cases**         | Daily financial reconciliation, Formula 1 post-race standings, monthly regulatory reporting, model batch scoring. | Near-real-time telemetry monitoring, incremental file ingestion (**Auto Loader**), operational dashboards with 1–5 minute SLAs.      | Fraud blocking during payment authorisation, real-time algorithmic bidding, active safety interlocks. |

### The `AvailableNow` Bridge on Databricks

A critical architectural insight for Azure Databricks engineers is that **streaming APIs do not mandate 24/7 running clusters**. Spark Structured Streaming supports `trigger(availableNow=True)`, which uses streaming checkpoints, **Auto Loader** file discovery, and stateful incremental mechanics to process all newly arrived data in micro-batches and then **terminate the cluster**. This yields incremental, exactly-once ingestion with batch-level compute costs.

### When Not to Stream

Do not build a continuously running streaming pipeline if:

- The downstream consumer is an executive dashboard reviewed once every morning at 08:00.
- The upstream source only exports a batch file once per night.
- Business correctness requires a closed accounting period (for example, end-of-day bank settlement) where partial intraday figures are misleading.

## 6. Continuous Reference Context: The Formula 1 Lakehouse

Throughout this curriculum, **Formula 1 motorsport analytics** serves as a continuous, domain-accessible reference project alongside industrial domains (automotive CAN-bus telemetry, vehicle test automation, manufacturing IoT, retail, and financial payment reconciliation).

Formula 1 data illustrates every foundational concept naturally:

- **OLTP vs OLAP:** Trackside timing loops and FIA race-control systems generate operational events; the Lakehouse analyses decades of races, circuits, drivers, constructors, qualifying results, pit stops, and lap times to determine historical dominance and race strategy performance.
- **Batch vs Streaming:** Historical race archives and post-race FIA classifications arrive as bounded **batch** datasets (circuits, constructors, drivers, race results), whilst live car telemetry and lap-split streams represent high-frequency **streaming** workloads.
- **ELT and Medallion:** Raw CSV and JSON feeds land unmodified in **Bronze** with ingestion metadata, are type-cast, deduplicated, and joined cleanly in **Silver**, and are aggregated into driver standings, constructor championship tables, and dominant-era KPIs in **Gold** to power **AI/BI Dashboards** and **Genie** natural-language queries.

In [02-architecture.md](02-architecture.md), we examine how Data Warehouses, Data Lakes, and the Data Lakehouse evolved to host these workloads, and dissect the eleven core components of the Azure Databricks platform.
