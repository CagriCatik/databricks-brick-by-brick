# Technical Glossary

Alphabetical reference of terms and abbreviations from data engineering, data science, Apache Spark, Delta Lake, Azure and Azure Databricks. Each entry gives a concise definition. *See* links to a chapter that covers or uses the term; *Related* marks terms that are defined only here and points to the nearest subject area.

**Jump to:** [0-9](#0-9) · [A](#a) · [B](#b) · [C](#c) · [D](#d) · [E](#e) · [F](#f) · [G](#g) · [H](#h) · [I](#i) · [J](#j) · [K](#k) · [L](#l) · [M](#m) · [N](#n) · [O](#o) · [P](#p) · [Q](#q) · [R](#r) · [S](#s) · [T](#t) · [U](#u) · [V](#v) · [W](#w) · [X](#x) · [Z](#z)

## Frequently Confused Terms

| Pair                                 | Short distinction                                                                  |
| ------------------------------------ | ---------------------------------------------------------------------------------- |
| OLTP / OLAP                          | Many small transactions / few large analytical queries                             |
| ETL / ELT                            | Transform before loading / load first, then transform in the target                |
| Batch / streaming                    | Bounded data per run / unbounded data processed continuously                       |
| Full / incremental load              | Everything on every run / only new and changed records                             |
| Data lake / warehouse / lakehouse    | Open files / modelled tables / open files with tables, transactions and governance |
| Normalised / denormalised            | Little redundancy, more joins / more redundancy, fewer joins                       |
| Fact / dimension                     | Measured event / descriptive context                                               |
| SCD Type 1 / Type 2                  | Overwrite / keep versions                                                          |
| Narrow / wide transformation         | Within a partition / requires a shuffle                                            |
| Coalescing partitions / `COALESCE()` | Fewer Spark partitions / first value that is not `NULL`                            |
| `repartition` / `coalesce`           | Full shuffle, more or fewer partitions / no full shuffle, fewer partitions         |
| Table partitioning / Spark partition | Directory layout in storage / unit of work for one task                            |
| Managed / external table             | Platform manages files / files at a specified path                                 |
| Schema-on-read / schema-on-write     | Interpret during the query / check before storing                                  |
| Precision / recall                   | Correct among predicted positives / found among actual positives                   |
| Data drift / concept drift           | Inputs change / relationship to the target changes                                 |

## 0-9

- **3NF (Third Normal Form):** Normalisation level in which non-key attributes depend only on the key, the whole key and nothing but the key. See [Chapter 11](11-data-modelling/README.md).

## A

- **A/B Test:** Controlled experiment in which randomly assigned groups receive different variants. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **ABAC (Attribute-Based Access Control):** Governance model enforcing access policies dynamically using governed tags, user attributes, and context rather than manual table-by-table grants. See [Chapter 26](26-governance-and-security/README.md).
- **ABFS / ABFSS (Azure Blob File System Secure):** Hadoop-compatible driver and URI scheme (`abfss://<container>@<account>.dfs.core.windows.net/<path>`) for accessing ADLS Gen2 with TLS encryption. See [Chapter 15](15-cloud-storage-and-connectivity/README.md).
- **Access Connector for Azure Databricks:** First-party Azure resource providing a Managed Identity that Unity Catalog uses to authenticate to ADLS Gen2 without static keys. See [Chapter 15](15-cloud-storage-and-connectivity/README.md).
- **Access Mode (Standard / Dedicated):** Compute security isolation configuration controlling multi-user isolation, Unity Catalog enforcement, and supported APIs/languages. See [Chapter 04](04-databricks-compute/README.md).
- **Accumulator:** Variable to which tasks can add values and which the driver reads. Repeated tasks can count more than once inside transformations. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **Accuracy:** Share of all predictions that are correct; misleading when classes are strongly imbalanced. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **ACID Transactions:** Atomicity, Consistency, Isolation, and Durability guarantees provided over cloud object storage via the Delta Lake transaction log. See [Chapter 13](13-delta-lake/README.md).
- **ACL (Access Control List):** List of permissions on an individual object, such as a directory in ADLS Gen2 or a workspace object. See [Chapter 15](15-cloud-storage-and-connectivity/README.md).
- **Action:** Operation such as `count`, `collect` or a write that triggers the execution of the planned transformations. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **Ad Hoc Query:** One-off query written to answer a specific question rather than run as part of a regular report. See [Chapter 31](31-databricks-sql-and-analytics/README.md).
- **Adaptive Query Execution (AQE):** Runtime Spark SQL optimisation that re-optimises physical plans mid-query using actual shuffle statistics (coalescing partitions, switching join strategies, splitting skewed partitions). See [Chapter 10](10-advanced-spark-processing/README.md).
- **ADLS Gen2 (Azure Data Lake Storage Gen2):** Azure Storage with Hierarchical Namespace enabled, providing directory-level operations and POSIX-like ACLs over blob object storage. See [Chapter 02](02-azure-cloud-foundations/README.md) and [Chapter 15](15-cloud-storage-and-connectivity/README.md).
- **Aggregate Table:** Table with precomputed summaries that makes frequent queries faster than calculating from detailed data. See [Chapter 20](20-incremental-data-processing/README.md).
- **Aggregation:** Combining several rows into summary values, for example with `SUM`, `COUNT` or `AVG`. See [Chapter 09](09-sql-and-spark-sql/README.md).
- **AI Agent:** Application in which a language model plans steps and uses tools to complete a task. See [Chapter 32](32-machine-learning-and-ai/README.md) and [Chapter 31](31-databricks-sql-and-analytics/README.md).
- **AI Functions:** Built-in Databricks functions that apply AI models to data directly from SQL or Python, such as `ai_query` or `ai_parse_document`. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **AI, ML and Deep Learning:** Artificial intelligence is the broad field; machine learning derives models from data; deep learning is machine learning with multi-layer neural networks. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **AI/BI Dashboards:** Governed low-code analytics dashboards integrated with Databricks SQL warehouses and Unity Catalog. See [Chapter 31](31-databricks-sql-and-analytics/README.md).
- **AI/BI Genie:** Conversational natural-language analytics interface grounded in Unity Catalog tables, metadata, and curated SQL instructions. See [Chapter 31](31-databricks-sql-and-analytics/README.md).
- **All-Purpose Compute:** Cluster for interactive, shared work in notebooks; billed at a higher DBU rate than job compute. See [Chapter 04](04-databricks-compute/README.md).
- **Anomaly Detection:** Identification of values or patterns that deviate significantly from expected behaviour. See [Chapter 22](22-data-quality-and-reliability/README.md).
- **ANSI Mode:** Spark SQL behaviour that follows the SQL standard more closely and raises errors for cases such as invalid casts or overflow, rather than silently returning `NULL`. See [Chapter 09](09-sql-and-spark-sql/README.md).
- **Apache Airflow:** Open-source orchestrator in which workflows are defined as DAGs in Python. Related: [Chapter 24](24-lakeflow-jobs-and-orchestration/README.md).
- **Apache Arrow:** Language-independent columnar in-memory format enabling zero-copy/vectorised data exchange between the Spark JVM and Python workers (Pandas UDFs). See [Chapter 10](10-advanced-spark-processing/README.md).
- **Apache Hudi:** Open table format focused on incremental processing and record-level updates. See [Chapter 13](13-delta-lake/README.md).
- **Apache Iceberg:** Open table format that manages table state using snapshots and manifest files. See [Chapter 13](13-delta-lake/README.md).
- **Apache Kafka:** Distributed event streaming platform that stores ordered, partitioned and replayable logs of events in topics. See [Chapter 21](21-streaming-data-processing/README.md).
- **Apache Spark:** Distributed open-source engine for batch, SQL, streaming and machine learning workloads on clusters. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **API (Application Programming Interface):** Defined interface through which programs exchange data or functions; source APIs commonly require authentication, pagination and rate-limit handling. See [Chapter 16](16-data-ingestion/README.md).
- **Append-Only:** Write pattern that only adds records and never changes existing ones, preserving history and replayability. See [Chapter 17](17-bronze-layer/README.md).
- **AQE Partition Coalescing:** Automatic merging of small shuffle partitions at runtime, based on their measured size and controlled by `spark.sql.adaptive.coalescePartitions.enabled`. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Artefact:** Versioned build result, such as a wheel, that is built once and promoted unchanged through the environments. See [Chapter 29](29-cicd-and-deployment/README.md).
- **At-Least-Once Delivery:** Guarantee that no record is lost, although records may be delivered more than once; the consumer must deduplicate or write idempotently. See [Chapter 21](21-streaming-data-processing/README.md).
- **At-Most-Once Delivery:** Delivery without retries: a record is never processed twice but can be lost. See [Chapter 21](21-streaming-data-processing/README.md) and [Chapter 07](07-apache-spark-fundamentals/README.md).
- **Audit Columns:** Technical metadata such as ingestion time, source file and batch ID used for traceability. See [Chapter 17](17-bronze-layer/README.md).
- **Audit Log:** Traceable record of who performed which action on which object and when. See [Chapter 26](26-governance-and-security/README.md).
- **AUTO CDC:** Declarative pipeline operation that applies ordered change events to a target table as SCD Type 1 or Type 2, using keys and a sequencing column (formerly `APPLY CHANGES`). See [Chapter 20](20-incremental-data-processing/README.md) and [Chapter 23](23-lakeflow-declarative-pipelines/README.md).
- **Auto Compaction:** Automatic combination of small files after a successful write to a Delta table. See [Chapter 13](13-delta-lake/README.md).
- **Auto Loader (`cloudFiles`):** Databricks incremental file ingestion source that tracks discovered files and schema evolution using RocksDB state and cloud file notifications or directory listing. See [Chapter 16](16-data-ingestion/README.md).
- **Auto-Termination:** Automatic shutdown of compute after a defined period of inactivity. See [Chapter 04](04-databricks-compute/README.md).
- **AutoML:** Automated selection and tuning of features, algorithms and hyperparameters. See [Chapter 04](04-databricks-compute/README.md).
- **Autoscaling:** Automatic adjustment of the number of workers within configured limits according to load. See [Chapter 25](25-performance-and-optimization/README.md).
- **AvailableNow Trigger:** Streaming trigger that processes all data available at start, possibly in several micro-batches, and then stops; useful for scheduled incremental jobs. See [Chapter 21](21-streaming-data-processing/README.md) and [Chapter 16](16-data-ingestion/README.md).
- **Avro:** Row-oriented binary format with an embedded or registered schema, common in messaging and event streams. See [Chapter 13](13-delta-lake/README.md) and [Chapter 16](16-data-ingestion/README.md).
- **Azure CLI:** Command-line tool (`az`) for managing Azure resources. See [Chapter 02](02-azure-cloud-foundations/README.md).
- **Azure Data Factory (ADF):** Azure service for moving data and orchestrating pipelines with a large set of connectors. See [Chapter 02](02-azure-cloud-foundations/README.md).
- **Azure Databricks:** Data and AI platform based on Apache Spark and Delta Lake, provided as a first-party Azure service. See [Chapter 03](03-azure-databricks-platform/README.md).
- **Azure Event Hubs:** Managed Azure event ingestion service with partitions and consumer groups, which also offers a Kafka-compatible endpoint. See [Chapter 21](21-streaming-data-processing/README.md).
- **Azure Key Vault:** Azure service for storing secrets, keys and certificates. See [Chapter 02](02-azure-cloud-foundations/README.md).
- **Azure Resource Manager (ARM):** Azure management layer that processes the creation, modification and deletion of resources. See [Chapter 02](02-azure-cloud-foundations/README.md).
- **Azure Subscription:** Billing and administrative boundary in Azure that contains resource groups. See [Chapter 02](02-azure-cloud-foundations/README.md).

## B

- **Backfill:** Processing historical periods after the fact, for example after adding a column, correcting a defect or introducing a new pipeline. See [Chapter 20](20-incremental-data-processing/README.md).
- **Backpressure:** Situation or mechanism in which a slower consumer limits the rate at which data is taken from a faster producer. See [Chapter 21](21-streaming-data-processing/README.md).
- **Baseline:** Simple reference model that a more complex solution must demonstrably outperform. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Batch ID:** Unique identifier of a load, with which its records can be reconciled, repeated or removed. See [Chapter 17](17-bronze-layer/README.md).
- **Batch Processing:** Processing a bounded set of data as one unit, on a schedule or trigger. Simpler to test and rerun than streaming, but results are only as fresh as the last run. See [Chapter 01](01-data-engineering-foundations/README.md).
- **BCNF (Boyce-Codd Normal Form):** Stricter form of 3NF in which every determinant is a candidate key. See [Chapter 11](11-data-modelling/README.md).
- **Benchmark:** Reproducible measurement of performance with a defined dataset, configuration and number of repetitions. See [Chapter 25](25-performance-and-optimization/README.md).
- **BI (Business Intelligence):** Tools and methods for reporting, dashboards and interactive analysis of business data. See [Chapter 31](31-databricks-sql-and-analytics/README.md).
- **Bias-Variance Trade-Off:** Balance between error from an overly simple model (bias) and error from excessive sensitivity to the training data (variance). Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Bicep:** Azure's own declarative language for deploying Azure resources. See [Chapter 03](03-azure-databricks-platform/README.md).
- **Binning (Discretisation):** Converting a continuous value into a limited number of intervals. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Bitemporal Modelling:** Recording both when a fact was valid in the business and when the platform learned of it. See [Chapter 11](11-data-modelling/README.md).
- **Bloom Filter:** Compact probabilistic structure that can prove a value is absent but can only indicate that it may be present. See [Chapter 21](21-streaming-data-processing/README.md).
- **Blue/Green Deployment:** Release with two parallel environments between which traffic is switched, allowing a quick return. See [Chapter 29](29-cicd-and-deployment/README.md).
- **BNLJ (Broadcast Nested Loop Join):** Join strategy that compares row pairs and is used, for example, for non-equality conditions; very expensive with large inputs. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Bounded vs Unbounded Data:** Bounded data has a known end and can be read completely; unbounded data keeps growing, so results are produced incrementally. See [Chapter 21](21-streaming-data-processing/README.md).
- **Bridge Table:** Table that resolves a many-to-many relationship, optionally with a weighting factor to prevent double counting. See [Chapter 11](11-data-modelling/README.md).
- **Broadcast Hash Join:** Physical Spark join strategy that replicates a small table to every executor to eliminate shuffling of the larger table. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Broadcast Threshold:** Size limit, set by `spark.sql.autoBroadcastJoinThreshold`, up to which Spark considers a table small enough for an automatic broadcast join. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Broadcast Variable:** Read-only value that Spark distributes once to each executor rather than with every task. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Bronze Layer:** Medallion landing persistence layer capturing raw source records with audit metadata and minimal transformation to preserve replayability. See [Chapter 17](17-bronze-layer/README.md).
- **Bucketing:** Distribution of rows into a fixed number of buckets by hash of a column to reduce later shuffles. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Budget Policy / Cost Tag:** Tags and rules that assign usage to teams or projects and make costs analysable. See [Chapter 30](30-production-engineering/README.md).
- **Burn Rate:** Speed at which an error budget is consumed in relation to the planned rate. See [Chapter 30](30-production-engineering/README.md).

## C

- **Cache / Persist:** Storing a DataFrame for reuse in memory or on disk; worthwhile only if it is used several times and recomputation is expensive. See [Chapter 10](10-advanced-spark-processing/README.md) and [Chapter 25](25-performance-and-optimization/README.md).
- **CAF (Cloud Adoption Framework):** Microsoft guidance for the organisation, naming, governance and introduction of Azure. See [Chapter 02](02-azure-cloud-foundations/README.md).
- **Canary Release:** Gradual release to a small share of users or data before full rollout. See [Chapter 29](29-cicd-and-deployment/README.md).
- **Canonical Model:** Shared, source-independent representation of a business entity. See [Chapter 18](18-silver-layer/README.md).
- **CAP Theorem:** Statement that a distributed data store cannot guarantee both consistency and availability during a network partition. Related: [Chapter 01](01-data-engineering-foundations/README.md).
- **Cardinality:** Number of distinct values in a column, or the type of relationship between tables (1:1, 1:n, n:m). See [Chapter 11](11-data-modelling/README.md).
- **Cartesian Product:** Combination of every row on one side with every row on the other, often the result of a missing join condition. See [Chapter 10](10-advanced-spark-processing/README.md) and [Chapter 08](08-pyspark-dataframe-api/README.md).
- **Casting / TRY_CAST:** Converting a value to another data type; `TRY_CAST` returns `NULL` for an invalid value rather than raising an error. See [Chapter 08](08-pyspark-dataframe-api/README.md).
- **Catalog:** Top level of the three-level Unity Catalog namespace, often used to separate environments or domains. See [Chapter 14](14-unity-catalog/README.md).
- **Catalyst Optimizer:** Apache Spark's extensible rule-based and cost-based query optimiser translating logical plans into optimised physical plans. See [Chapter 10](10-advanced-spark-processing/README.md).
- **CBO / RBO (Cost-Based / Rule-Based Optimisation):** RBO applies fixed rewrite rules; CBO uses table statistics to select, for example, a join order. See [Chapter 10](10-advanced-spark-processing/README.md).
- **CDC (Change Data Capture):** Pattern capturing row-level inserts, updates, and deletes from operational systems for incremental downstream propagation. See [Chapter 20](20-incremental-data-processing/README.md).
- **CDF (Change Data Feed):** Delta Lake feature recording row-level change events (`insert`, `update_preimage`, `update_postimage`, `delete`) across table versions. See [Chapter 13](13-delta-lake/README.md) and [Chapter 20](20-incremental-data-processing/README.md).
- **Change Event:** Record that describes an insertion, update or deletion in a source, usually with a key, operation and sequence. See [Chapter 20](20-incremental-data-processing/README.md).
- **CHECK Constraint:** Enforced Delta Lake rule that causes a write to fail if a row violates the condition. See [Chapter 11](11-data-modelling/README.md) and [Chapter 13](13-delta-lake/README.md).
- **Checkpoint (Streaming):** Durable cloud-storage directory holding Structured Streaming offsets, metadata, and RocksDB state for fault-tolerant recovery. See [Chapter 21](21-streaming-data-processing/README.md).
- **Chunking:** Splitting documents into sections that are indexed and retrieved individually for RAG. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **CI/CD (Continuous Integration / Continuous Delivery):** Automated checking of every change and automated, repeatable delivery to further environments. See [Chapter 29](29-cicd-and-deployment/README.md).
- **CIDR (Classless Inter-Domain Routing):** Notation for IP address ranges, such as `10.0.0.0/24`. See [Chapter 02](02-azure-cloud-foundations/README.md).
- **Circuit Breaker:** Mechanism that stops processing after defined failures, so that faults do not spread. See [Chapter 20](20-incremental-data-processing/README.md).
- **Class Imbalance:** Strongly uneven class frequencies, for which accuracy alone is a misleading metric. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Classification:** Prediction of a category, such as defective or intact. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Clean Room:** Protected environment in which parties analyse data jointly without disclosing the underlying records to one another. Related: [Chapter 14](14-unity-catalog/README.md).
- **Cloud Computing (IaaS, PaaS, SaaS):** On-demand provision of IT resources as infrastructure, as a managed platform or as finished software; responsibility shifts increasingly to the provider. See [Chapter 02](02-azure-cloud-foundations/README.md).
- **Cluster:** Group of machines consisting of a driver and optional workers on which Spark workloads run. See [Chapter 04](04-databricks-compute/README.md).
- **Cluster Manager:** Component that allocates machines and resources to a Spark application; managed by the platform in Databricks. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **Clustering (Machine Learning):** Grouping of similar data points without predefined classes, for example with k-means. Unrelated to compute clusters and liquid clustering. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **CMK (Customer-Managed Key):** Encryption key that the customer controls in its own key management service rather than one managed by the provider. See [Chapter 26](26-governance-and-security/README.md).
- **COALESCE (SQL Function):** SQL and DataFrame function that returns the first non-`NULL` argument, for example to supply a default value. Unrelated to coalescing partitions. See [Chapter 09](09-sql-and-spark-sql/README.md).
- **Coalescing (Partitions):** Combining several Spark partitions into fewer, larger ones, either explicitly with `coalesce(n)` or automatically by AQE after a shuffle. It reduces small tasks and files, but a very low `n`, such as `coalesce(1)`, can also reduce the parallelism of the preceding work. See [Chapter 10](10-advanced-spark-processing/README.md) and [Chapter 07](07-apache-spark-fundamentals/README.md).
- **Cold Start:** Delay before new compute or a service is ready to process its first request. See [Chapter 04](04-databricks-compute/README.md).
- **Collect:** Action that returns all rows to the driver; suitable only for small results. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **Column Expression:** Description of a calculation on columns that Spark analyses and optimises before executing it. See [Chapter 08](08-pyspark-dataframe-api/README.md).
- **Column Mapping:** Delta Lake feature that separates logical column names from physical ones, allowing columns to be renamed or dropped without rewriting files. See [Chapter 13](13-delta-lake/README.md).
- **Column Mask:** Unity Catalog SQL UDF dynamically redacting or transforming sensitive column values at query time based on caller identity or group membership. See [Chapter 14](14-unity-catalog/README.md) and [Chapter 26](26-governance-and-security/README.md).
- **Column Pruning:** Reading only the columns a query needs, which is particularly effective with columnar formats. See [Chapter 25](25-performance-and-optimization/README.md).
- **Compaction:** Combining small files into fewer larger files without changing the table content. See [Chapter 13](13-delta-lake/README.md).
- **Composite Key:** Key consisting of several columns that are unique only in combination. See [Chapter 11](11-data-modelling/README.md).
- **Compression Codec (Snappy, Zstandard, Gzip):** Algorithm that reduces file size. Snappy prioritises speed, Gzip a smaller size, and Zstandard offers a balance of both. See [Chapter 13](13-delta-lake/README.md).
- **Compute Plane:** Execution tier running Spark VMs or SQL warehouses — Classic Compute runs in the customer's Azure subscription, whilst Serverless Compute runs in Databricks-managed infrastructure. See [Chapter 03](03-azure-databricks-platform/README.md).
- **Compute Policy (Cluster Policy):** Rules that restrict or preset compute settings, for example the machine type, tags or auto-termination. See [Chapter 04](04-databricks-compute/README.md).
- **Conceptual, Logical and Physical Model:** Three levels of a data model: business entities, technology-independent attributes and keys, and the concrete implementation as tables and types. See [Chapter 11](11-data-modelling/README.md).
- **Concurrency:** Number of executions running at the same time; limiting it prevents runs of the same job from interfering with one another. See [Chapter 24](24-lakeflow-jobs-and-orchestration/README.md).
- **Confidence Interval:** Range calculated so that, over many repeated samples, a defined share of such intervals contains the true value. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Configuration Drift:** Deviation between the described and the actual infrastructure, often caused by manual changes. See [Chapter 28](28-infrastructure-as-code/README.md).
- **Conformed Dimension:** Dimension with the same meaning and keys across several fact tables, allowing results to be compared. See [Chapter 11](11-data-modelling/README.md).
- **Conforming:** Aligning names, types, units, codes and keys from different sources with a common definition. See [Chapter 18](18-silver-layer/README.md).
- **Confusion Matrix:** Table of correct and incorrect predictions by actual and predicted class. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Consumer Group:** Set of consumers that share the partitions of a topic and maintain their own reading position, independently of other groups. See [Chapter 21](21-streaming-data-processing/README.md).
- **Consumer Lag:** Distance between the newest record in a stream and the last record a consumer has processed; steadily growing lag indicates insufficient throughput. See [Chapter 21](21-streaming-data-processing/README.md).
- **Context Window:** Maximum number of tokens a language model can take into account in one request. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Control Plane:** Databricks-managed backend services hosting the Web UI, cluster manager, Lakeflow orchestrator, Unity Catalog service, and metadata APIs. See [Chapter 03](03-azure-databricks-platform/README.md).
- **COPY INTO:** SQL command that loads files from cloud storage into a Delta table and skips files that were already loaded. See [Chapter 16](16-data-ingestion/README.md).
- **Copy-on-Write / Merge-on-Read (CoW / MoR):** Copy-on-write rewrites affected files on change; merge-on-read records changes separately and combines them during reading. See [Chapter 13](13-delta-lake/README.md).
- **Correlation vs Causation:** Correlation describes variables changing together; it does not prove that one causes the other. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Critical Path:** Longest chain of dependent tasks, which determines the minimum total duration. See [Chapter 24](24-lakeflow-jobs-and-orchestration/README.md).
- **Cron Expression:** Compact notation for recurring times; Lakeflow Jobs uses Quartz cron syntax, which includes a seconds field. See [Chapter 24](24-lakeflow-jobs-and-orchestration/README.md).
- **Cross-Validation:** Repeated evaluation with changing training and validation portions; time series require splits in chronological order. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **CSV (Comma-Separated Values):** Simple text format without types or a formal schema; delimiters, quoting, encoding and missing values must be agreed. See [Chapter 16](16-data-ingestion/README.md).
- **CTE (Common Table Expression):** Named subquery introduced with `WITH` that makes a statement easier to read; it is not automatically materialised. See [Chapter 09](09-sql-and-spark-sql/README.md).
- **Cutover:** Planned switch from an old system or pipeline to its replacement. Related: [Chapter 20](20-incremental-data-processing/README.md).

## D

- **DAG (Directed Acyclic Graph):** Dependency graph of execution stages in Apache Spark or tasks in Lakeflow Jobs and Lakeflow Declarative Pipelines. See [Chapter 07](07-apache-spark-fundamentals/README.md) and [Chapter 24](24-lakeflow-jobs-and-orchestration/README.md).
- **Data Catalogue:** Searchable inventory of datasets with descriptions, owners and classifications. See [Chapter 30](30-production-engineering/README.md).
- **Data Classification:** Assignment of data to protection classes, such as public, internal or confidential. See [Chapter 26](26-governance-and-security/README.md).
- **Data Cleansing:** Correcting, standardising or rejecting faulty data according to documented rules. See [Chapter 18](18-silver-layer/README.md).
- **Data Contract:** Explicit, versioned agreement between data producers and consumers specifying schema, semantics, quality invariants, and freshness SLAs. See [Chapter 01](01-data-engineering-foundations/README.md) and [Chapter 22](22-data-quality-and-reliability/README.md).
- **Data Downtime:** Period in which data is missing, wrong or unavailable to its users. Related: [Chapter 22](22-data-quality-and-reliability/README.md).
- **Data Drift / Concept Drift:** Data drift is a change in input distributions; concept drift is a change in the relationship between inputs and target. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Data Engineering:** Discipline of designing, building and operating the systems that make data available, reliable and usable for analytics, science and applications. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Data Enrichment:** Adding information from other sources, such as customer attributes or exchange rates, to existing records. Related: [Chapter 18](18-silver-layer/README.md).
- **Data Exfiltration:** Unauthorised transfer of data out of a protected environment. See [Chapter 26](26-governance-and-security/README.md) and [Chapter 02](02-azure-cloud-foundations/README.md).
- **Data Fabric:** Architectural approach that connects distributed data sources through shared metadata, integration and governance services. Related: [Chapter 12](12-data-lakehouse-architecture/README.md).
- **Data Freshness:** Age of the most recent data in relation to the agreed expectation. See [Chapter 01](01-data-engineering-foundations/README.md) and [Chapter 30](30-production-engineering/README.md).
- **Data Governance:** Rules, roles and controls for the ownership, access, quality, protection and use of data. See [Chapter 26](26-governance-and-security/README.md).
- **Data Ingestion:** Bringing data from source systems into the platform by file, database, API, message stream or managed connector. See [Chapter 16](16-data-ingestion/README.md).
- **Data Lake:** Store for structured, semi-structured and unstructured data in open file formats on low-cost object storage; without governance it risks becoming a data swamp. See [Chapter 01](01-data-engineering-foundations/README.md) and [Chapter 12](12-data-lakehouse-architecture/README.md).
- **Data Lakehouse:** Unified architecture combining low-cost open cloud object storage with ACID transactions, governance, BI performance, and ML support. See [Chapter 12](12-data-lakehouse-architecture/README.md).
- **Data Leakage:** Use of information in training that would not be available at prediction time, leading to unrealistically good results. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Data Lineage:** Traceable origin and use of data across tables, columns, jobs and dashboards. See [Chapter 14](14-unity-catalog/README.md).
- **Data Locality:** Preference for running a task close to its data in order to reduce network transfer. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **Data Mart:** Subject-specific subset of analytical data prepared for a department or use case. See [Chapter 11](11-data-modelling/README.md).
- **Data Masking:** Replacement or concealment of sensitive values for unauthorised users. See [Chapter 26](26-governance-and-security/README.md) and [Chapter 14](14-unity-catalog/README.md).
- **Data Mesh:** Organisational approach with domain-owned data products, a self-service platform and federated governance. See [Chapter 12](12-data-lakehouse-architecture/README.md).
- **Data Modelling:** Defining entities, attributes, keys and relationships so that data has a clear meaning and supports its queries. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Data Observability:** Continuous insight into freshness, volume, schema, distribution and lineage in order to detect data problems early. Related: [Chapter 22](22-data-quality-and-reliability/README.md).
- **Data Owner / Data Steward:** The owner is accountable for access, quality and use of a dataset; the steward maintains its definitions and quality in daily work. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Data Pipeline:** Sequence of automated steps that moves and transforms data from sources to a consumable target. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Data Platform:** Shared set of storage, compute, governance and tooling on which teams build data products. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Data Producer / Data Consumer:** The producer creates and is responsible for data; the consumer uses it. A data contract defines the interface between them. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Data Product:** Dataset, model or dashboard managed as a product, with an owner, documented interface, quality commitment and known consumers. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Data Profiling:** Statistical examination of a dataset, including distributions, null rates and distinct values. See [Chapter 22](22-data-quality-and-reliability/README.md).
- **Data Quality Dimensions:** Aspects such as completeness, accuracy, consistency, timeliness, validity and uniqueness by which data quality is assessed. See [Chapter 22](22-data-quality-and-reliability/README.md).
- **Data Quality Monitoring:** Databricks capability for anomaly detection and data profiling of Unity Catalog tables (formerly Lakehouse Monitoring). See [Chapter 22](22-data-quality-and-reliability/README.md).
- **Data Residency:** Requirement or commitment concerning the geographic location in which data is stored or processed. See [Chapter 02](02-azure-cloud-foundations/README.md).
- **Data Retention:** Rules for how long data is kept and when it must be deleted; table history and backups must be included. See [Chapter 13](13-delta-lake/README.md) and [Chapter 26](26-governance-and-security/README.md).
- **Data Science:** Discipline that combines statistics, programming and domain knowledge to derive findings and models from data. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Data Silo:** Data held in isolation by one team or system, which prevents consistent use elsewhere. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Data Skew:** Uneven distribution of keys across Spark partitions causing straggler tasks, memory spill, or OOM failures. See [Chapter 10](10-advanced-spark-processing/README.md) and [Chapter 25](25-performance-and-optimization/README.md).
- **Data Skipping:** Omitting files whose minimum and maximum statistics show that they cannot contain matching rows. See [Chapter 25](25-performance-and-optimization/README.md).
- **Data Swamp:** Data lake that has become hard to use because metadata, ownership, quality control or structure are missing. See [Chapter 12](12-data-lakehouse-architecture/README.md).
- **Data Transformation:** Changing the structure, type, granularity or content of data, for example by casting, joining, aggregating or applying business rules. See [Chapter 12](12-data-lakehouse-architecture/README.md).
- **Data Validation:** Checking data against rules for schema, value ranges, uniqueness and relationships. See [Chapter 22](22-data-quality-and-reliability/README.md) and [Chapter 18](18-silver-layer/README.md).
- **Data Vault:** Modelling method that separates business keys (hubs), relationships (links) and historised attributes (satellites) to support auditable integration of many sources. See [Chapter 11](11-data-modelling/README.md).
- **Data Warehouse:** Central analytical store with a defined schema, integrated and historised for reporting and OLAP. See [Chapter 01](01-data-engineering-foundations/README.md) and [Chapter 12](12-data-lakehouse-architecture/README.md).
- **Data Wrangling:** Exploratory cleaning and reshaping of data into a form suitable for analysis. Related: [Chapter 01](01-data-engineering-foundations/README.md).
- **Databricks Account Console:** Administration interface for workspaces, users, metastores and account-wide settings. See [Chapter 03](03-azure-databricks-platform/README.md).
- **Databricks AI Search:** Managed service for vector and hybrid search over Delta tables (formerly Mosaic AI Vector Search). See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Databricks CLI:** Command-line tool for the workspace, jobs, Unity Catalog and bundles. See [Chapter 05](05-notebooks-and-development/README.md).
- **Databricks Connect:** Client library allowing local IDEs (such as VS Code) to execute Spark code remotely against Azure Databricks compute over Spark Connect. See [Chapter 05](05-notebooks-and-development/README.md).
- **Databricks Free Edition:** Free, non-commercial Databricks offering for learning, with serverless compute only, usage quotas, one workspace and no access to the account console. Related: [Chapter 03](03-azure-databricks-platform/README.md).
- **Databricks Marketplace:** Exchange for data, models and applications, based on Delta Sharing (now OpenSharing). See [Chapter 03](03-azure-databricks-platform/README.md).
- **Databricks Runtime (DBR):** Curated runtime distribution bundling Apache Spark, Delta Lake, Photon, optimised connectors, and system libraries (e.g., 15.4 LTS, 16.4 LTS, 17.3 LTS). See [Chapter 04](04-databricks-compute/README.md).
- **Databricks Workspace:** Environment with notebooks, jobs, compute and access settings for one or more teams. See [Chapter 03](03-azure-databricks-platform/README.md).
- **Dataclass:** Python class with automatically generated methods, commonly used for typed configuration and records. See [Chapter 06](06-python-for-data-engineering/README.md).
- **DataFrame:** Distributed, immutable table with named, typed columns, whose operations Spark plans lazily. See [Chapter 07](07-apache-spark-fundamentals/README.md) and [Chapter 08](08-pyspark-dataframe-api/README.md).
- **DataOps:** Application of DevOps practices such as automation, testing and monitoring to data pipelines. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Date Dimension:** Dimension with one row per calendar day and attributes such as week, month, quarter and public holiday. See [Chapter 11](11-data-modelling/README.md).
- **DAX (Data Analysis Expressions):** Formula language for measures and calculated columns in Power BI semantic models. See [Chapter 12](12-data-lakehouse-architecture/README.md).
- **DBFS (Databricks File System):** Older file system abstraction over workspace storage; Unity Catalog volumes are recommended for new work. See [Chapter 03](03-azure-databricks-platform/README.md).
- **dbt (data build tool):** Tool for defining, testing and documenting SQL transformations as versioned models. See [Chapter 31](31-databricks-sql-and-analytics/README.md).
- **DBU (Databricks Unit):** Normalised unit of processing capability per hour used to meter Databricks platform consumption independently of underlying Azure VM charges. See [Chapter 04](04-databricks-compute/README.md) and [Chapter 30](30-production-engineering/README.md).
- **dbutils (Databricks Utilities):** Tools available in notebooks for files, secrets, widgets and notebook control. See [Chapter 05](05-notebooks-and-development/README.md).
- **DDL / DML / DCL:** SQL statement groups: Data Definition Language (`CREATE`, `ALTER`), Data Manipulation Language (`INSERT`, `UPDATE`, `DELETE`, `MERGE`) and Data Control Language (`GRANT`, `REVOKE`). See [Chapter 09](09-sql-and-spark-sql/README.md).
- **Dead-Letter Queue:** Separate destination for messages that cannot be processed, allowing the remaining stream to continue. See [Chapter 21](21-streaming-data-processing/README.md).
- **Decision Tree / Random Forest:** A decision tree splits data by rules; a random forest combines many different trees for a more stable prediction. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Declarative Automation Bundles (formerly Databricks Asset Bundles / DABs):** Code-first YAML/CLI packaging mechanism (`databricks.yml`) for validating, deploying, and promoting jobs, pipelines, and workspace artefacts across environments. See [Chapter 29](29-cicd-and-deployment/README.md).
- **Declarative vs Imperative:** Declarative code describes the desired result; imperative code specifies the individual steps. See [Chapter 23](23-lakeflow-declarative-pipelines/README.md).
- **Deduplication:** Removing repeated records according to a defined key and a deterministic rule for selecting the record to retain. See [Chapter 18](18-silver-layer/README.md) and [Chapter 20](20-incremental-data-processing/README.md).
- **Degenerate Dimension:** Descriptive identifier stored directly in the fact table without its own dimension table, for example an order number. See [Chapter 11](11-data-modelling/README.md).
- **Deletion Vectors:** Delta Lake storage optimisation marking deleted or updated rows in bitmap sidecar files to avoid immediate full Parquet file rewrites (merge-on-read). See [Chapter 13](13-delta-lake/README.md).
- **Delta Lake:** Open-source storage protocol pairing Parquet data files with an atomic JSON/checkpoint transaction log (`_delta_log`). See [Chapter 13](13-delta-lake/README.md).
- **Delta Sharing (OpenSharing):** Open protocol for secure, zero-copy live data sharing across organisations and platforms via Unity Catalog. Current Microsoft documentation uses the name OpenSharing. See [Chapter 14](14-unity-catalog/README.md).
- **Delta Transaction Log (`_delta_log`):** Ordered record of all commits to a Delta table and the authoritative source for which files belong to a version. See [Chapter 13](13-delta-lake/README.md).
- **Denormalisation:** Deliberately storing data redundantly to reduce joins and simplify analytical queries. See [Chapter 11](11-data-modelling/README.md).
- **Dependency Pinning / Lock File:** Fixing exact library versions so that an environment can be reproduced. See [Chapter 05](05-notebooks-and-development/README.md) and [Chapter 28](28-infrastructure-as-code/README.md).
- **Determinism:** Property that the same input always produces the same result; sorting without a unique tie-breaker can violate it. See [Chapter 08](08-pyspark-dataframe-api/README.md).
- **Dimension Table:** Table of descriptive attributes, such as customer, product or date, used to filter and group facts. See [Chapter 11](11-data-modelling/README.md).
- **Dimensional Modelling:** Modelling approach that separates measurable business events (facts) from their descriptive context (dimensions). See [Chapter 11](11-data-modelling/README.md).
- **Directory Listing Mode:** Auto Loader discovery mode that finds new files by listing the input path. See [Chapter 16](16-data-ingestion/README.md).
- **Disaster Recovery (DR):** Plan and measures for restoring data and services after a serious failure. See [Chapter 30](30-production-engineering/README.md).
- **Disk Cache:** Copy of remote Parquet data on the local SSDs of a cluster, which accelerates repeated reads. See [Chapter 25](25-performance-and-optimization/README.md).
- **DNS (Domain Name System):** Translation of names into IP addresses; private endpoints additionally require suitable private DNS zones. See [Chapter 02](02-azure-cloud-foundations/README.md) and [Chapter 15](15-cloud-storage-and-connectivity/README.md).
- **Driver:** Process that runs the main program, creates the execution plan and coordinates executors. Collecting large results can exhaust its memory. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **dropDuplicatesWithinWatermark:** Streaming operation that removes events with the same key within the watermark period without retaining state indefinitely. See [Chapter 21](21-streaming-data-processing/README.md).
- **DuckDB:** Embedded analytical database that queries local files such as Parquet with SQL. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Dynamic Allocation:** Spark feature that requests and releases executors according to the workload. Related: [Chapter 10](10-advanced-spark-processing/README.md).
- **Dynamic Partition Overwrite:** Overwrite mode that replaces only the partitions for which the new data contains rows. See [Chapter 18](18-silver-layer/README.md).
- **Dynamic View:** View whose visible rows or columns depend on the identity or group membership of the caller. See [Chapter 14](14-unity-catalog/README.md).

## E

- **ECU / CAN (Electronic Control Unit / Controller Area Network):** An ECU is a control unit in a vehicle; CAN is a bus system through which control units exchange messages. See [Chapter 01](01-data-engineering-foundations/README.md).
- **EDA (Exploratory Data Analysis):** First examination of a dataset using statistics and charts to understand distributions, relationships and problems. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **ELT (Extract, Load, Transform):** Integration pattern that loads raw data first and transforms it inside the target platform, which preserves the raw input for replay; the usual pattern in a lakehouse. Contrast with ETL. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Embedding:** Numeric vector that represents the meaning of text, images or other objects, so that similarity can be calculated. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Encryption (at Rest / in Transit):** Protection of stored data and of data during transmission, the latter usually with TLS. See [Chapter 26](26-governance-and-security/README.md).
- **End-to-End Test:** Test of the complete path from source to consumable result. See [Chapter 27](27-data-engineering-testing/README.md).
- **Entity Resolution:** Determining which records from different sources describe the same real-world entity. See [Chapter 18](18-silver-layer/README.md).
- **Entra ID (Microsoft Entra ID):** Microsoft's cloud identity and access management service providing SSO, groups, Service Principals, and Managed Identities for Azure Databricks. See [Chapter 02](02-azure-cloud-foundations/README.md).
- **Environment (Dev, Test, Prod):** Separate areas for development, verification and production with their own data, identities and permissions. See [Chapter 29](29-cicd-and-deployment/README.md).
- **Epoch / Batch Size:** An epoch is one complete pass through the training data; the batch size is the number of examples per parameter update. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **ERD (Entity-Relationship Diagram):** Diagram showing entities, their attributes and their relationships. See [Chapter 11](11-data-modelling/README.md).
- **ERP / CRM / MES:** Enterprise Resource Planning, Customer Relationship Management and Manufacturing Execution System: common operational source systems for business, customer and production data. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Error Budget:** Amount of permitted unreliability resulting from an SLO, for example 0.1% at a target of 99.9%. See [Chapter 30](30-production-engineering/README.md).
- **ETL (Extract, Transform, Load):** Integration pattern that transforms data before loading it into the target, so only prepared data arrives there. Contrast with ELT. See [Chapter 01](01-data-engineering-foundations/README.md).
- **EtLT (Extract, small transform, Load, Transform):** ELT variant with a light transformation before loading, such as masking personal data or converting a format, followed by the main transformation in the target. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Event-Driven Architecture:** Design in which components communicate by publishing and reacting to events rather than by calling one another directly. Related: [Chapter 21](21-streaming-data-processing/README.md).
- **Event Time vs Processing Time:** Event time is when an event occurred at the source; processing time is when the streaming engine observes it. See [Chapter 21](21-streaming-data-processing/README.md).
- **Eventual Consistency:** Property that replicas converge to the same state if no new changes occur, although reads can temporarily return older data. See [Chapter 02](02-azure-cloud-foundations/README.md).
- **Exactly-Once Semantics (EoS):** Guarantee that each record affects the final result once, even after a failure. It holds only for a defined combination of replayable source, checkpoint and idempotent or transactional sink. See [Chapter 21](21-streaming-data-processing/README.md).
- **Exchange:** Operator in a Spark physical plan that represents a shuffle or broadcast. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Execution Plan (Logical / Physical):** Description of how Spark executes a query, from the logical operations to the selected joins, scans and exchanges; shown by `EXPLAIN`. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Executor:** Process on a worker node that executes tasks and holds cached and intermediate data. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **Expand-Migrate-Contract:** Safe schema change in three steps: add the new structure, move consumers, then remove the old structure. See [Chapter 29](29-cicd-and-deployment/README.md).
- **Expectations:** Declarative data quality rules in Lakeflow Declarative Pipelines that warn, drop invalid rows, or fail pipeline updates. See [Chapter 22](22-data-quality-and-reliability/README.md) and [Chapter 23](23-lakeflow-declarative-pipelines/README.md).
- **Experiment Tracking:** Recording parameters, metrics, data versions and artefacts of training runs, for example with MLflow. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **EXPLAIN:** SQL statement that displays the planned execution of a query without running the query itself. See [Chapter 09](09-sql-and-spark-sql/README.md).
- **Explainability (SHAP):** Methods for explaining predictions; SHAP assigns each feature a contribution to a prediction. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Explode / Posexplode:** Functions that turn each element of an array or map into its own row; `posexplode` also returns the position, and the `_outer` variants keep rows with empty or missing arrays. See [Chapter 08](08-pyspark-dataframe-api/README.md).
- **Exponential Backoff:** Retry strategy that increases the waiting time after every failure, usually with random jitter so that clients do not retry simultaneously. See [Chapter 16](16-data-ingestion/README.md).
- **External Location:** Unity Catalog securable pairing an ADLS Gen2 container/path with a Storage Credential to govern file and table storage access. See [Chapter 14](14-unity-catalog/README.md) and [Chapter 15](15-cloud-storage-and-connectivity/README.md).
- **External Table:** Table with files at an explicitly specified path; dropping it removes only the metadata. See [Chapter 14](14-unity-catalog/README.md).

## F

- **F1 Score:** Harmonic mean of precision and recall. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Fact Table:** Table of measurable events or states at a defined grain, containing measures and foreign keys to dimensions. See [Chapter 11](11-data-modelling/README.md).
- **Factless Fact Table:** Fact table without numeric measures that records only that an event or relationship occurred. See [Chapter 11](11-data-modelling/README.md).
- **Fail-Closed Publication Gate:** Pipeline pattern ensuring Gold consumer tables or publication pointers are only exposed after all reconciliation and quality invariants pass. See [Chapter 22](22-data-quality-and-reliability/README.md).
- **Fan-Out:** Unintended multiplication of rows by a join with a non-unique key, which can inflate sums without an error. See [Chapter 11](11-data-modelling/README.md) and [Chapter 09](09-sql-and-spark-sql/README.md).
- **Fan-Out / Fan-In (Workflow):** Fan-out starts several tasks in parallel after one task; fan-in continues once their results are available. See [Chapter 24](24-lakeflow-jobs-and-orchestration/README.md).
- **Fault Tolerance:** Ability to continue correctly after a failure; Spark recomputes lost partitions from their recorded lineage. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **Feature:** Input variable of a model. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Feature Engineering:** Creating suitable input variables from raw data, such as averages over a past period. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Feature Engineering in Unity Catalog:** Governed Delta tables with primary keys and optional timestamp keys used for point-in-time ML training lookups and online serving. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Feature Scaling:** Adjusting numeric features to a comparable range, for example by standardisation or min-max scaling. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Feature Store:** Central management of reusable features for training and inference; implemented in Databricks through Unity Catalog. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Feature View:** Declarative definition of a feature computation in Databricks, recommended there for new use cases. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Fetch Size:** Number of rows a JDBC driver retrieves per round trip to the database. See [Chapter 15](15-cloud-storage-and-connectivity/README.md).
- **FGAC (Fine-Grained Access Control):** Access control at row or column level rather than only at table level. See [Chapter 26](26-governance-and-security/README.md).
- **File Notification Mode:** Auto Loader discovery mode that uses cloud storage events and a queue rather than listing directories, which suits large numbers of files. See [Chapter 16](16-data-ingestion/README.md).
- **Fine-Tuning:** Further training of a pretrained model on data for a specific task. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **FinOps:** Financial operations discipline attributing cloud and DBU expenditure to teams, workloads, and business value using system tables and cost guardrails. See [Chapter 30](30-production-engineering/README.md).
- **Flattening:** Converting nested structures into ordinary columns and rows. See [Chapter 08](08-pyspark-dataframe-api/README.md).
- **Flow:** Processing step in a declarative pipeline that reads from a source and writes to a target. See [Chapter 23](23-lakeflow-declarative-pipelines/README.md).
- **For Each Task:** Lakeflow Jobs task that runs another task for every element of a list, with configurable parallelism. See [Chapter 24](24-lakeflow-jobs-and-orchestration/README.md).
- **foreachBatch:** Structured Streaming sink that passes each micro-batch as a DataFrame to a function, commonly used for `MERGE` or writes to several targets. The function should be idempotent because a batch can be repeated. See [Chapter 21](21-streaming-data-processing/README.md).
- **Forecasting:** Prediction of future values from time-ordered data; evaluation must respect the time order. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Foreign Key (FK):** Column that refers to the primary key of another table. In Unity Catalog the constraint is informational and not enforced. See [Chapter 11](11-data-modelling/README.md).
- **Foundation Model:** Large pretrained model that can be used or adapted for many tasks. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Full Load:** Loading the complete source dataset on every run. Simple and self-correcting, but increasingly expensive as data grows. See [Chapter 16](16-data-ingestion/README.md) and [Chapter 20](20-incremental-data-processing/README.md).
- **FUSE (Filesystem in Userspace):** Mechanism through which remote storage, such as a volume, appears as a local file path. See [Chapter 03](03-azure-databricks-platform/README.md).

## G

- **GA / Preview:** General Availability marks a feature released for production use with full support; preview features can change and may be subject to restrictions. See [Chapter 03](03-azure-databricks-platform/README.md) and [Chapter 30](30-production-engineering/README.md).
- **Gaps and Islands:** SQL pattern for identifying consecutive sequences and the interruptions between them. See [Chapter 09](09-sql-and-spark-sql/README.md).
- **GC (Garbage Collection):** Automatic release of unused memory in the JVM; long GC times indicate memory pressure. See [Chapter 10](10-advanced-spark-processing/README.md).
- **GDPR (General Data Protection Regulation):** EU regulation on the processing of personal data, including purpose limitation, data minimisation and rights of access and erasure. See [Chapter 26](26-governance-and-security/README.md).
- **Generated Column:** Delta column whose value is calculated from other columns by a defined expression. See [Chapter 11](11-data-modelling/README.md).
- **Generative AI (GenAI):** Models that create new content such as text, images or code. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Generator:** Python function that yields values one at a time and therefore does not hold the complete result in memory. See [Chapter 06](06-python-for-data-engineering/README.md).
- **Git:** Distributed version control system for source code. See [Chapter 29](29-cicd-and-deployment/README.md).
- **Git Folders (formerly Repos):** Workspace-integrated Git repositories enabling branch workflows, code review, and modular `.py` imports in Azure Databricks. See [Chapter 03](03-azure-databricks-platform/README.md) and [Chapter 05](05-notebooks-and-development/README.md).
- **GitHub Actions / Azure DevOps:** Platforms on which CI/CD workflows run, among other functions. See [Chapter 29](29-cicd-and-deployment/README.md).
- **Gold Layer:** Consumption-oriented Medallion layer containing dimensional star schemas, aggregated KPIs, semantic models, and data marts. See [Chapter 19](19-gold-layer/README.md).
- **Golden Dataset:** Checked input or expected result with which the output of a pipeline is compared. Related: [Chapter 27](27-data-engineering-testing/README.md).
- **Golden Record:** Consolidated best version of an entity derived from several sources by defined precedence rules. Related: [Chapter 18](18-silver-layer/README.md).
- **Governed Tag:** Centrally defined tag with controlled values that can be used for classification and ABAC policies. See [Chapter 14](14-unity-catalog/README.md).
- **GPU (Graphics Processing Unit):** Processor with many parallel units, used mainly to train and run neural networks. See [Chapter 04](04-databricks-compute/README.md).
- **Gradient Boosting:** Method that builds trees one after another, with each correcting previous errors; XGBoost and LightGBM are well-known implementations. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Gradient Descent:** Optimisation method that adjusts model parameters step by step in the direction that reduces the error. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Grain:** Explicit definition of what a single row represents in a fact or dimension table. See [Chapter 11](11-data-modelling/README.md).
- **Guardrails:** Checks and limits for the inputs, outputs and actions of an AI application. Related: [Chapter 32](32-machine-learning-and-ai/README.md).

## H

- **Hallucination:** Plausible-sounding but false or unsupported output of a language model. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Hash Partitioning:** Assigning rows to partitions by the hash of a key, so that equal keys are placed in the same partition. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Hash (SHA-256):** Fixed-length digest of data, used for change detection, integrity checks and deterministic keys. See [Chapter 06](06-python-for-data-engineering/README.md) and [Chapter 17](17-bronze-layer/README.md).
- **HDFS / MapReduce (Hadoop):** Distributed file system and disk-oriented processing model of the Hadoop ecosystem, which preceded Spark and cloud object storage. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **High Availability (HA):** Design that keeps a service running despite the failure of individual components. See [Chapter 30](30-production-engineering/README.md).
- **High-Water Mark (HWM):** Persisted cursor (timestamp, sequence ID, or batch ID) tracking the boundary of previously ingested or processed records. See [Chapter 20](20-incremental-data-processing/README.md).
- **HIL (Hardware-in-the-Loop):** Test method in which real control hardware is connected to a simulated environment; it produces large volumes of measurement data. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Hive Metastore:** Older workspace-level catalogue without the central governance of Unity Catalog; tables in it should be migrated. See [Chapter 14](14-unity-catalog/README.md).
- **HMAC (Hash-Based Message Authentication Code):** Keyed hash that proves integrity and authenticity; also usable for pseudonyms that cannot be reproduced without the key. See [Chapter 26](26-governance-and-security/README.md).
- **HNS (Hierarchical Namespace):** Storage account setting that provides real directories with atomic renaming and access control lists; it distinguishes ADLS Gen2 from flat blob storage. See [Chapter 02](02-azure-cloud-foundations/README.md).
- **HTAP (Hybrid Transactional/Analytical Processing):** Architecture that serves transactional and analytical workloads from one system, avoiding a separate copy pipeline at the cost of workload isolation. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Human-in-the-Loop:** Design in which a person reviews or approves decisions of an automated system. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Hyperparameter Tuning:** Search for suitable settings chosen before training, such as tree depth or learning rate. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Hypothesis Test / p-Value:** Statistical procedure for assessing an assumption. The p-value is the probability of a result at least as extreme if the null hypothesis is true, not the probability that the hypothesis is true. Related: [Chapter 32](32-machine-learning-and-ai/README.md).

## I

- **IaC (Infrastructure as Code):** Description of infrastructure in versioned files that are reviewed and applied reproducibly. See [Chapter 28](28-infrastructure-as-code/README.md).
- **IAM (Identity and Access Management):** Management of identities and their permissions. See [Chapter 02](02-azure-cloud-foundations/README.md) and [Chapter 26](26-governance-and-security/README.md).
- **IDE (Integrated Development Environment):** Development program with an editor, debugger and code assistance, such as Visual Studio Code. See [Chapter 05](05-notebooks-and-development/README.md).
- **Idempotency:** Property ensuring repeated execution of a pipeline or write operation over the same inputs yields identical final state without duplicate side effects. See [Chapter 17](17-bronze-layer/README.md), [Chapter 20](20-incremental-data-processing/README.md), and [Chapter 22](22-data-quality-and-reliability/README.md).
- **Identity Column:** Delta column that generates unique numeric values; the values are not guaranteed to be consecutive. See [Chapter 11](11-data-modelling/README.md).
- **Immutability:** Property that an object does not change after creation; a DataFrame transformation therefore returns a new DataFrame. See [Chapter 08](08-pyspark-dataframe-api/README.md).
- **Import vs DirectQuery:** Import copies data into the Power BI model for fast queries; DirectQuery sends queries to the source on interaction and therefore depends on its performance. See [Chapter 31](31-databricks-sql-and-analytics/README.md).
- **Imputation:** Replacement of missing values according to a defined rule, such as the median of the training data. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Incident / Postmortem:** An incident is an unplanned disruption; a postmortem documents its causes and improvements without assigning personal blame. See [Chapter 30](30-production-engineering/README.md).
- **Incremental Load:** Loading only records that are new or changed since the previous run, using for example a high-water mark, CDC or file tracking. See [Chapter 16](16-data-ingestion/README.md) and [Chapter 20](20-incremental-data-processing/README.md).
- **Inference (Batch / Real-Time):** Applying a trained model, either to many records at once or immediately per request. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Init Script:** Shell script that runs on every node during cluster start; use compute-scoped libraries or policies where they suffice. See [Chapter 04](04-databricks-compute/README.md).
- **Instance Pool:** Set of idle virtual machines that shortens cluster start and scaling times. Azure charges for idle machines, whereas Databricks charges no DBUs for them. See [Chapter 04](04-databricks-compute/README.md).
- **Integration Test:** Test of several components working together, for example a pipeline with storage and catalogue. See [Chapter 27](27-data-engineering-testing/README.md).
- **Interpolation:** Estimating missing intermediate values from neighbouring observations, for example in sensor data. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **IoT (Internet of Things):** Networked devices and sensors that produce telemetry, typically as high-volume, time-stamped event data. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Isolation Level (Serializable / WriteSerializable):** Rule for which concurrent changes are allowed. `WriteSerializable` is the default for Delta tables on Databricks; `Serializable` is stricter. See [Chapter 13](13-delta-lake/README.md).

## J

- **JAR (Java Archive):** Package format for compiled Java and Scala code. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **JDBC / ODBC (Java / Open Database Connectivity):** Standard interfaces for connecting applications to databases. Spark uses JDBC to read relational sources, optionally in parallel by partition column. See [Chapter 15](15-cloud-storage-and-connectivity/README.md) and [Chapter 16](16-data-ingestion/README.md).
- **JDK (Java Development Kit):** Java runtime and development tools; a local Spark installation requires a compatible version. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **Job Compute:** Cluster created for a job run and terminated afterwards, giving isolation and lower cost for automated workloads. See [Chapter 04](04-databricks-compute/README.md).
- **Job, Stage and Task (Spark):** An action starts one or more jobs; shuffles divide a job into stages; each stage consists of one task per partition. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **Join Hint:** Instruction in a query, such as `BROADCAST` or `MERGE`, that suggests a join strategy to the optimiser. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Join Types:** Inner, left, right, full, cross, semi and anti joins determine which matched and unmatched rows appear in the result. See [Chapter 09](09-sql-and-spark-sql/README.md).
- **JSON / JSONL (NDJSON):** JSON is a text format for nested data; JSON Lines, also called newline-delimited JSON, stores one object per line and can be split for parallel reading. See [Chapter 16](16-data-ingestion/README.md).
- **Junk Dimension:** Dimension that combines several low-cardinality flags and indicators to keep them out of the fact table. See [Chapter 11](11-data-modelling/README.md).
- **JVM (Java Virtual Machine):** Runtime environment for Java and Scala programs in which the Spark driver and executors run. See [Chapter 07](07-apache-spark-fundamentals/README.md) and [Chapter 10](10-advanced-spark-processing/README.md).

## K

- **k-Anonymity:** Property that each record is indistinguishable from at least k-1 others with respect to its quasi-identifiers. See [Chapter 26](26-governance-and-security/README.md).
- **Kappa Architecture:** Architecture that uses a single streaming path for both live processing and reprocessing by replaying the event log. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Kimball vs Inmon:** Two warehouse approaches: Kimball builds dimensional marts around conformed dimensions; Inmon starts from a central normalised enterprise warehouse. See [Chapter 11](11-data-modelling/README.md).
- **KMS (Key Management Service):** Service that creates, stores and rotates cryptographic keys, such as Azure Key Vault. See [Chapter 12](12-data-lakehouse-architecture/README.md).
- **KPI (Key Performance Indicator):** Metric with a defined calculation, grain and target that shows whether an objective is being achieved. See [Chapter 19](19-gold-layer/README.md).
- **KQL (Kusto Query Language):** Query language for logs and telemetry in Azure Monitor and Azure Data Explorer. See [Chapter 02](02-azure-cloud-foundations/README.md).

## L

- **Label (Target):** Value that a supervised model is intended to predict. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Lag Feature / Rolling Feature:** Feature derived from an earlier value or from a moving time window; it must use only information available at prediction time. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Lakebase:** Managed PostgreSQL-compatible database on Databricks for operational (OLTP) workloads and low-latency access. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Lakeflow Connect:** Managed ingestion connectors bringing SaaS, database CDC, and file sources into Unity Catalog. See [Chapter 16](16-data-ingestion/README.md).
- **Lakeflow Declarative Pipelines (formerly Delta Live Tables / DLT):** Declarative SQL/Python (`pyspark.pipelines`) pipeline framework managing dependency graphs, streaming tables, materialized views, expectations, and `AUTO CDC`. See [Chapter 23](23-lakeflow-declarative-pipelines/README.md).
- **Lakeflow Jobs (formerly Databricks Workflows):** Native multi-task DAG orchestrator supporting job compute, serverless runs, triggers, retries, repair runs, and alerts. See [Chapter 24](24-lakeflow-jobs-and-orchestration/README.md).
- **Lakehouse Federation:** Querying external databases (PostgreSQL, SQL Server, Snowflake, etc.) directly through Unity Catalog connections without prior data copying. See [Chapter 15](15-cloud-storage-and-connectivity/README.md).
- **Lambda Architecture:** Architecture with separate batch and speed layers whose results are combined at query time; its main drawback is duplicated logic. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Landing Zone:** Prepared Azure environment with networking, identity, policies and monitoring for workloads. In data engineering also the storage area where source files arrive. See [Chapter 02](02-azure-cloud-foundations/README.md).
- **Late-Arriving Data:** Records that arrive after the period to which their event time belongs has already been processed. See [Chapter 21](21-streaming-data-processing/README.md) and [Chapter 20](20-incremental-data-processing/README.md).
- **Late-Arriving Dimension:** Dimension record that arrives after the facts that reference it; commonly handled with an inferred or unknown member that is updated later. See [Chapter 11](11-data-modelling/README.md).
- **Latency vs Throughput:** Latency is the time until a single result is available; throughput is the amount processed per unit of time. Improving one can worsen the other. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Lazy Evaluation:** Spark execution model deferring computation of transformations until an action triggers DAG optimisation and execution. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **Lineage (Spark):** Record of the transformations from which a dataset was derived, used to recompute lost partitions. Different from data lineage in governance. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **Linear / Logistic Regression:** Linear regression predicts numbers from a weighted sum; logistic regression predicts class probabilities. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Linter / Formatter:** A linter detects errors and style problems; a formatter applies a uniform code layout. Ruff provides both for Python. See [Chapter 06](06-python-for-data-engineering/README.md).
- **Liquid Clustering:** Adaptive Delta Lake physical data clustering layout replacing static Hive-style partitioning and `ZORDER`, allowing clustering keys to evolve without full table rewrites. See [Chapter 13](13-delta-lake/README.md) and [Chapter 25](25-performance-and-optimization/README.md).
- **LLM Judge:** Language model that evaluates outputs against criteria; its judgements should be compared with human assessments. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **LLM (Large Language Model):** Language model trained on large amounts of text that processes and generates text as tokens. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Loss Function:** Function that expresses the prediction error and is minimised during training. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **LRS / ZRS / GRS / GZRS:** Azure Storage redundancy options: locally redundant, zone-redundant, geo-redundant and geo-zone-redundant storage. See [Chapter 02](02-azure-cloud-foundations/README.md).
- **LTS (Long-Term Support):** Version supported for an extended period, preferred for production workloads. See [Chapter 04](04-databricks-compute/README.md).

## M

- **MAE / RMSE / MAPE:** Error metrics for regression: mean absolute error, root mean squared error (penalises large errors more) and mean absolute percentage error (problematic for values near zero). See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Magic Command:** Notebook instruction beginning with `%`, such as `%sql`, `%run` or `%pip`. See [Chapter 05](05-notebooks-and-development/README.md).
- **Managed Identity:** Azure-managed Entra ID identity automatically rotating credentials for Azure resources (such as Access Connectors) without storing secrets. See [Chapter 02](02-azure-cloud-foundations/README.md) and [Chapter 15](15-cloud-storage-and-connectivity/README.md).
- **Managed Resource Group:** Azure resource group created and locked for a workspace, in which Databricks manages its resources. See [Chapter 03](03-azure-databricks-platform/README.md).
- **Managed Table:** Table whose files and lifecycle Unity Catalog manages; dropping it also removes the data after a retention period. See [Chapter 14](14-unity-catalog/README.md).
- **Management Group:** Azure level above subscriptions at which policies and access can be applied to several subscriptions. See [Chapter 02](02-azure-cloud-foundations/README.md).
- **Materialisation:** Storing the result of a calculation so that later queries can read it rather than recompute it. See [Chapter 19](19-gold-layer/README.md).
- **Materialized View:** Precomputed query result stored as a governed Delta table that refreshes incrementally where supported. See [Chapter 19](19-gold-layer/README.md) and [Chapter 23](23-lakeflow-declarative-pipelines/README.md).
- **maxFilesPerTrigger / maxOffsetsPerTrigger:** Options that limit the amount of file or Kafka input per micro-batch and thereby control its size. See [Chapter 21](21-streaming-data-processing/README.md).
- **MCP (Model Context Protocol):** Open protocol through which AI applications access tools and data sources in a uniform way. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **MDM (Master Data Management):** Management of consistent, authoritative core data such as customers, products and suppliers. See [Chapter 11](11-data-modelling/README.md).
- **Mean, Median and Percentile:** The mean is the average, the median the middle value, and a percentile the value below which a given share of observations lies. Median and percentiles are robust to outliers. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Measure (Additive, Semi-Additive, Non-Additive):** Numeric value of a fact. Additive measures can be summed over all dimensions, semi-additive ones not over time (such as stock levels), and non-additive ones not at all (such as ratios). See [Chapter 11](11-data-modelling/README.md).
- **Medallion Architecture:** Logical Lakehouse design pattern organising data refinement into Bronze (raw), Silver (conformed), and Gold (serving) layers. See [Chapter 12](12-data-lakehouse-architecture/README.md).
- **Memory Overhead:** Executor memory outside the JVM heap, used for example by Python workers, native libraries and network buffers. See [Chapter 10](10-advanced-spark-processing/README.md).
- **MERGE INTO:** SQL statement that inserts, updates and deletes target rows in one atomic operation according to a match condition with a source. The source must not contain several matches for one target row. See [Chapter 13](13-delta-lake/README.md) and [Chapter 20](20-incremental-data-processing/README.md).
- **mergeSchema:** Write option that permits new columns to be added to a Delta table during a write. See [Chapter 13](13-delta-lake/README.md).
- **Metadata:** Data about data, such as schema, owner, origin, creation time or permissions. See [Chapter 14](14-unity-catalog/README.md).
- **Metastore (Unity Catalog):** Top-level regional governance container managing catalogs, permissions, storage credentials, and lineage across attached workspaces. See [Chapter 14](14-unity-catalog/README.md).
- **Metric View:** Unity Catalog object that defines measures and dimensions centrally; measures are queried with the `MEASURE()` function. See [Chapter 31](31-databricks-sql-and-analytics/README.md).
- **Micro-Batch:** Small batch of newly arrived records that Structured Streaming plans and commits as one unit; the default execution model of Spark streaming. See [Chapter 21](21-streaming-data-processing/README.md).
- **MLflow:** Open-source platform integrated into Databricks for experiment tracking, model packaging, Unity Catalog Model Registry, and evaluation. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **MLOps / LLMOps:** Practices for the reproducible development, delivery and monitoring of ML models and LLM applications. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Mock / Stub:** Replacement for a real dependency in a test; a stub returns prepared answers, whereas a mock additionally checks its use. See [Chapter 27](27-data-engineering-testing/README.md).
- **Model Alias (Champion / Challenger):** Changeable name that refers to a model version, so that consumers need not know its version number. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Model Registry:** Central management of model versions, permissions and lineage; in Databricks based on Unity Catalog. See [Chapter 14](14-unity-catalog/README.md) and [Chapter 32](32-machine-learning-and-ai/README.md).
- **Model Serving:** Provision of models through a scalable API endpoint in Databricks. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Monitoring vs Observability:** Monitoring checks known conditions; observability uses logs, metrics and traces to investigate unknown problems as well. See [Chapter 30](30-production-engineering/README.md).
- **Mosaic AI:** Azure Databricks suite for building, serving, governing, and monitoring generative AI and ML systems, including Databricks AI Search (formerly Vector Search) and Model Serving. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **MTTR / MTTD (Mean Time to Recover / Detect):** Average time until a fault is remedied or detected. See [Chapter 30](30-production-engineering/README.md).
- **Mutation Test:** Test of the tests: small faults are deliberately introduced to determine whether the suite detects them. See [Chapter 27](27-data-engineering-testing/README.md).

## N

- **NAT Gateway (Network Address Translation):** Service giving private resources outbound internet access through defined public IP addresses. See [Chapter 02](02-azure-cloud-foundations/README.md).
- **Natural Key / Business Key:** Identifier that originates in the business or source system, such as an article number. See [Chapter 11](11-data-modelling/README.md).
- **NCC (Network Connectivity Configuration):** Databricks account object that manages outbound network connectivity of serverless compute to customer resources. See [Chapter 15](15-cloud-storage-and-connectivity/README.md).
- **Neural Network:** Model of connected layers with learned weights, particularly suitable for images, text and signals. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Normal Distribution:** Symmetrical bell-shaped distribution defined by mean and standard deviation; many real datasets do not follow it. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Normalisation:** Splitting data into related tables to reduce redundancy and update anomalies; typical for OLTP models. Not to be confused with feature normalisation in machine learning. See [Chapter 11](11-data-modelling/README.md).
- **NoSQL:** Collective term for non-relational databases, including document, key-value, wide-column and graph stores. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Notebook:** Document with executable cells, results and explanatory text in Python, SQL, Scala or R. See [Chapter 05](05-notebooks-and-development/README.md).
- **NSG (Network Security Group):** Set of rules that permit or deny inbound and outbound traffic for subnets and network interfaces. See [Chapter 02](02-azure-cloud-foundations/README.md).
- **NULL and Three-Valued Logic:** `NULL` represents an unknown value, so a comparison with it yields `NULL` rather than true or false; use `IS NULL` or `<=>`. See [Chapter 09](09-sql-and-spark-sql/README.md).
- **Null-Safe Equality:** Comparison with `<=>` or `eqNullSafe` in which two `NULL` values count as equal. See [Chapter 08](08-pyspark-dataframe-api/README.md).
- **NumPy:** Python library for efficient numerical arrays, on which much of the scientific Python ecosystem is built. See [Chapter 10](10-advanced-spark-processing/README.md).
- **NVMe / SSD:** Fast local solid-state storage of a virtual machine, used by Spark for shuffle, spill and the disk cache. See [Chapter 04](04-databricks-compute/README.md).

## O

- **OAuth 2.0:** Authorisation standard with which an application receives short-lived access tokens rather than using a password. See [Chapter 15](15-cloud-storage-and-connectivity/README.md).
- **Object Storage:** Storage of files as objects in containers, accessed over HTTP; durable and inexpensive, without in-place modification of parts of an ordinary object. See [Chapter 02](02-azure-cloud-foundations/README.md) and [Chapter 15](15-cloud-storage-and-connectivity/README.md).
- **OBT (One Big Table):** Wide, denormalised table combining facts and dimension attributes to avoid joins, at the cost of redundancy and harder maintenance. See [Chapter 11](11-data-modelling/README.md).
- **OEE (Overall Equipment Effectiveness):** Production metric calculated as availability multiplied by performance and quality. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Off-Heap Memory:** Memory managed outside the garbage-collected JVM heap, which can reduce garbage collection effort. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Offset:** Position of a record within a stream partition, used by a consumer to continue from where it stopped. See [Chapter 21](21-streaming-data-processing/README.md).
- **OIDC (OpenID Connect):** Identity layer on top of OAuth 2.0, used in CI/CD for federated sign-in without stored secrets. See [Chapter 29](29-cicd-and-deployment/README.md).
- **OLAP (Online Analytical Processing):** Workload of comparatively few but large read queries that scan, join and aggregate many rows; typically served by columnar, dimensionally modelled stores. Contrast with OLTP. See [Chapter 01](01-data-engineering-foundations/README.md).
- **OLTP (Online Transaction Processing):** Workload of many short, concurrent reads and writes on individual rows, such as placing an order; typically served by normalised, row-oriented relational databases. Contrast with OLAP. See [Chapter 01](01-data-engineering-foundations/README.md) and [Chapter 16](16-data-ingestion/README.md).
- **On-Call:** Arrangement defining who responds to alerts outside normal working hours. See [Chapter 30](30-production-engineering/README.md).
- **One-Hot Encoding:** Representation of a category as several binary columns. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Online Store vs Offline Store:** The offline store provides historical features for training and batch scoring; the online store provides current values with low latency. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **OOM (Out of Memory):** Failure of a driver or executor because its available memory is exhausted, frequently caused by skew, `collect` or oversized broadcasts. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Open Table Format:** Specification that adds transactions, schema and versions to files in object storage; examples are Delta Lake, Apache Iceberg and Apache Hudi. See [Chapter 13](13-delta-lake/README.md).
- **Optimistic Concurrency Control (OCC):** Delta Lake concurrency mechanism allowing concurrent writers to stage files independently and validating commit conflicts atomically against `_delta_log`. See [Chapter 13](13-delta-lake/README.md).
- **OPTIMIZE:** Delta Lake command that combines small files into larger ones and applies clustering where configured. See [Chapter 13](13-delta-lake/README.md).
- **Optimized Writes:** Delta Lake write behaviour that redistributes data before writing in order to create fewer, larger files. See [Chapter 13](13-delta-lake/README.md).
- **ORC (Optimized Row Columnar):** Columnar file format from the Hive ecosystem, comparable to Parquet in purpose. See [Chapter 13](13-delta-lake/README.md).
- **Orchestration:** Coordination of tasks with dependencies, schedules, retries and notifications. See [Chapter 24](24-lakeflow-jobs-and-orchestration/README.md).
- **Outlier:** Value far from the rest of a distribution; it can be an error or a genuine rare event. Related: [Chapter 22](22-data-quality-and-reliability/README.md).
- **Output Mode:** Structured Streaming setting that determines which result rows are written per trigger: `append` (new final rows), `update` (changed rows) or `complete` (the entire result). See [Chapter 21](21-streaming-data-processing/README.md).
- **Overfitting / Underfitting:** An overfitted model memorises the training data and generalises poorly; an underfitted one does not capture the relevant pattern. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Overwrite / Append (Save Mode):** `append` adds rows to a target; `overwrite` replaces its current contents. See [Chapter 13](13-delta-lake/README.md).

## P

- **Pagination:** Splitting a large API result into pages that the client requests one after another using a page number, offset or cursor. See [Chapter 16](16-data-ingestion/README.md).
- **Pandas:** Python library for tabular data on one machine; the data must generally fit into memory. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Pandas UDF (Vectorised UDF):** Python function that receives batches as pandas objects through Apache Arrow, usually faster than a row-by-row Python UDF. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Parallelism:** Number of tasks that can run at the same time, limited by the available cores and the number of partitions. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **Parquet:** Open columnar file format with compression and embedded statistics; the data file format used by Delta Lake. See [Chapter 13](13-delta-lake/README.md).
- **Partial Aggregation:** Aggregation within each partition before the shuffle, which reduces the amount of transferred data. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Partition Pruning:** Omitting table partitions that a filter excludes. Dynamic partition pruning derives the filter from the other side of a join at runtime. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Partition (Spark):** Portion of a DataFrame that one task processes; the number and size of partitions determine parallelism. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **Partitioned JDBC Read:** Parallel database read in which Spark divides a numeric, date or timestamp column into ranges with `partitionColumn`, `lowerBound`, `upperBound` and `numPartitions`. The bounds set the ranges and do not filter rows. See [Chapter 16](16-data-ingestion/README.md).
- **Partitioning (Table):** Physical division of a table into directories by column value. Suitable mainly for very large tables with low-cardinality filter columns; Databricks recommends liquid clustering for new tables. See [Chapter 13](13-delta-lake/README.md) and [Chapter 25](25-performance-and-optimization/README.md).
- **PAT (Personal Access Token):** Long-lived token of a user for API access; OAuth is preferable for automation. See [Chapter 26](26-governance-and-security/README.md).
- **PCA (Principal Component Analysis):** Reduction of many correlated variables to fewer components that retain as much variance as possible. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Permissive, Dropmalformed and Failfast:** Spark parsing modes: keep corrupt records with `NULL` values, discard them, or stop at the first one. See [Chapter 16](16-data-ingestion/README.md).
- **Photon:** Native C++ vectorised query engine in Databricks Runtime and SQL Warehouses accelerating SQL and DataFrame workloads. See [Chapter 04](04-databricks-compute/README.md) and [Chapter 25](25-performance-and-optimization/README.md).
- **PII (Personally Identifiable Information):** Information that identifies a person directly or in combination with other data; the GDPR uses the broader term personal data. See [Chapter 26](26-governance-and-security/README.md).
- **PIM (Privileged Identity Management):** Entra ID service granting privileged roles for a limited time and with approval where required. See [Chapter 26](26-governance-and-security/README.md).
- **Pipeline Update:** Single run of a declarative pipeline that refreshes its tables; a full refresh recomputes them from the available sources. See [Chapter 23](23-lakeflow-declarative-pipelines/README.md).
- **Pivot / Unpivot:** Pivot turns row values into columns; unpivot turns columns into rows. See [Chapter 08](08-pyspark-dataframe-api/README.md).
- **Plan and Apply:** Terraform steps for previewing changes (`plan`) and executing them (`apply`). See [Chapter 28](28-infrastructure-as-code/README.md).
- **PLC (Programmable Logic Controller):** Industrial controller for machines and production lines and a common source of manufacturing data. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Point-in-Time Join:** Join that uses, for each training example, only the feature values known at that time. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Polars:** DataFrame library with a columnar engine and optional lazy execution for a single machine. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **Power BI:** Microsoft tool for reports and semantic models, which can query a Databricks SQL warehouse using Import or DirectQuery. See [Chapter 31](31-databricks-sql-and-analytics/README.md).
- **PR (Pull Request):** Proposal to merge a branch, with review and automated checks. See [Chapter 29](29-cicd-and-deployment/README.md).
- **Precision / Recall:** Precision is the share of positive predictions that are correct; recall is the share of actual positives that are found. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Predicate:** Condition that evaluates to true, false or unknown, for example in `WHERE` or a join. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Predicate Pushdown:** Moving filters as close as possible to the data source so that less data is read and transferred. See [Chapter 10](10-advanced-spark-processing/README.md) and [Chapter 25](25-performance-and-optimization/README.md).
- **Predictive Optimization:** Serverless managed service automatically scheduling `OPTIMIZE`, `VACUUM`, and `ANALYZE` on Unity Catalog managed tables. See [Chapter 13](13-delta-lake/README.md) and [Chapter 25](25-performance-and-optimization/README.md).
- **Primary Key (PK):** Column or combination of columns that uniquely identifies a row. In Unity Catalog the constraint is informational and not enforced. See [Chapter 11](11-data-modelling/README.md).
- **Principle of Least Privilege:** Granting only the permissions needed for a task and only for as long as they are needed. See [Chapter 14](14-unity-catalog/README.md) and [Chapter 26](26-governance-and-security/README.md).
- **Private Link / Private Endpoint:** Private IP address in a virtual network through which an Azure service can be reached without its public endpoint. See [Chapter 02](02-azure-cloud-foundations/README.md) and [Chapter 15](15-cloud-storage-and-connectivity/README.md).
- **Privilege (`GRANT` / `REVOKE`):** Right to an action on an object; reading a table requires `SELECT` as well as `USE CATALOG` and `USE SCHEMA`. See [Chapter 14](14-unity-catalog/README.md).
- **Prompt Engineering:** Designing instructions and context to obtain reliable model results. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Prompt Injection:** Attack in which text in inputs or documents manipulates the instructions of an LLM application. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Property-Based Test:** Test that checks general rules with many generated inputs, for example that deduplication is repeatable. See [Chapter 27](27-data-engineering-testing/README.md).
- **Pseudonymisation vs Anonymisation:** Pseudonymised data can be linked to a person again with additional information and remains personal data; anonymised data can no longer reasonably be attributed to anyone. See [Chapter 26](26-governance-and-security/README.md).
- **PSI (Population Stability Index):** Metric comparing two distributions, often used to detect data drift. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Pub/Sub (Publish/Subscribe):** Messaging pattern in which producers publish to a topic without knowing the subscribers that receive the messages. See [Chapter 16](16-data-ingestion/README.md) and [Chapter 21](21-streaming-data-processing/README.md).
- **Pure Function:** Function whose result depends only on its arguments and which has no side effects, making it easy to test. See [Chapter 06](06-python-for-data-engineering/README.md).
- **PyPI (Python Package Index):** Public repository from which `pip` installs Python packages. See [Chapter 06](06-python-for-data-engineering/README.md).
- **PySpark:** Python API of Apache Spark. DataFrame operations run in the Spark engine, whereas ordinary Python code runs in the Python process. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **pytest:** Widely used Python testing framework with fixtures and parametrised tests. See [Chapter 27](27-data-engineering-testing/README.md).
- **Python Package / Module:** A module is a Python file; a package groups modules so that code can be imported, tested and versioned. See [Chapter 06](06-python-for-data-engineering/README.md).
- **PyTorch / TensorFlow:** Widely used frameworks for developing and training neural networks. See [Chapter 04](04-databricks-compute/README.md).

## Q

- **QUALIFY:** SQL clause that filters rows by the result of a window function without an additional subquery. See [Chapter 09](09-sql-and-spark-sql/README.md).
- **Quarantine Table:** Governed holding table preserving invalid, corrupt, or conflicting records alongside source metadata and rejection reasons for investigation and replay. See [Chapter 18](18-silver-layer/README.md) and [Chapter 22](22-data-quality-and-reliability/README.md).
- **Query Profile:** Databricks SQL view of the operators, runtimes, rows and bytes of a query, used to diagnose bottlenecks. See [Chapter 31](31-databricks-sql-and-analytics/README.md).
- **Query Result Cache:** Stored result of an earlier identical query, reused whilst the underlying data is unchanged. See [Chapter 31](31-databricks-sql-and-analytics/README.md).
- **Queueing:** Holding runs or queries until capacity is available, rather than rejecting or starting them immediately. See [Chapter 24](24-lakeflow-jobs-and-orchestration/README.md).

## R

- **R² (Coefficient of Determination):** Share of the variance in the target explained by a model, relative to predicting the mean. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **RAG (Retrieval-Augmented Generation):** Architecture grounding LLM responses in dynamically retrieved, permission-filtered enterprise documents from a vector index. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Range Partitioning:** Assigning rows to partitions by ordered value ranges, used for example by global sorts and `repartitionByRange`. Related: [Chapter 10](10-advanced-spark-processing/README.md).
- **Rate Limiting:** Restriction on the number of requests in a period; HTTP APIs usually signal it with status code 429. See [Chapter 16](16-data-ingestion/README.md) and [Chapter 06](06-python-for-data-engineering/README.md).
- **Raw Data:** Data in the form in which the source delivered it, before cleansing or business interpretation. See [Chapter 17](17-bronze-layer/README.md).
- **RBAC (Role-Based Access Control):** Granting permissions through roles rather than individually; Azure RBAC controls Azure resources, whereas Unity Catalog privileges control data objects. See [Chapter 02](02-azure-cloud-foundations/README.md) and [Chapter 26](26-governance-and-security/README.md).
- **RDBMS (Relational Database Management System):** Database system that stores data in related tables and is queried with SQL, such as PostgreSQL or SQL Server. See [Chapter 11](11-data-modelling/README.md).
- **RDD (Resilient Distributed Dataset):** Low-level distributed Spark collection without Catalyst optimisation; DataFrames are preferred for structured data. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **read_files:** Databricks SQL table function that reads files directly from storage and can infer their schema. See [Chapter 16](16-data-ingestion/README.md).
- **Real-Time Processing:** Processing with a latency target low enough for an immediate reaction. The term has no fixed threshold, so state the required latency in seconds or milliseconds. Related: [Chapter 21](21-streaming-data-processing/README.md).
- **Recall@k:** Share of relevant results found among the first k results; a common metric for search and RAG. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Reconciliation:** Comparison of source and target using counts, sums or keys to prove completeness. See [Chapter 22](22-data-quality-and-reliability/README.md).
- **Reference Data:** Shared code lists and classifications, such as country or currency codes. See [Chapter 12](12-data-lakehouse-architecture/README.md).
- **Referential Integrity:** Property that every foreign key value has a matching row in the referenced table; in the lakehouse it must be tested explicitly. See [Chapter 11](11-data-modelling/README.md).
- **Region / Availability Zone:** A region is a geographic area with data centres; availability zones are physically separate locations within a region. See [Chapter 02](02-azure-cloud-foundations/README.md).
- **Regression (Machine Learning):** Prediction of a numeric value, such as demand or remaining useful life. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Regression Test:** Repeated test that ensures a change has not broken existing behaviour. See [Chapter 27](27-data-engineering-testing/README.md).
- **Regularisation:** Limiting model complexity to reduce overfitting, for example with L1 or L2 penalties. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Reinforcement Learning:** Learning through actions and rewards in an environment. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Repair Run:** Lakeflow Jobs recovery action re-executing only failed tasks and their downstream dependents whilst preserving already-succeeded upstream tasks. See [Chapter 24](24-lakeflow-jobs-and-orchestration/README.md).
- **Repartition vs Coalesce:** `repartition` redistributes data with a full shuffle and can increase the partition count; `coalesce` reduces it by combining partitions without a full shuffle. See [Chapter 07](07-apache-spark-fundamentals/README.md) and [Chapter 10](10-advanced-spark-processing/README.md).
- **REPL (Read-Eval-Print Loop):** Interactive environment that executes input immediately and displays the result. See [Chapter 05](05-notebooks-and-development/README.md).
- **replaceWhere:** Delta Lake write option that atomically replaces only the rows matching a condition, for example one day. See [Chapter 13](13-delta-lake/README.md) and [Chapter 20](20-incremental-data-processing/README.md).
- **Replay:** Processing already ingested raw data again to rebuild downstream tables without contacting the source system. See [Chapter 17](17-bronze-layer/README.md) and [Chapter 20](20-incremental-data-processing/README.md).
- **Replication:** Keeping copies of data on several systems for availability, read performance or migration. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Reranking:** Reordering of retrieved results with a more precise model before they are used. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Rescued Data Column:** Column (`_rescued_data` by default) in which Auto Loader keeps values that did not match the expected schema rather than losing them. See [Chapter 16](16-data-ingestion/README.md) and [Chapter 17](17-bronze-layer/README.md).
- **Resource Group (RG):** Logical container for Azure resources that share a lifecycle. See [Chapter 02](02-azure-cloud-foundations/README.md).
- **REST (Representational State Transfer):** Architectural style for web APIs that address resources by URL and use standard HTTP methods. See [Chapter 16](16-data-ingestion/README.md).
- **RESTORE:** Delta Lake command that returns a table to an earlier version by creating a new commit. See [Chapter 13](13-delta-lake/README.md).
- **Retraining:** Training a model again with current data, on a schedule or because of measured deterioration. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Retry:** Automatic repetition after a failure; safe only if the task is idempotent. See [Chapter 24](24-lakeflow-jobs-and-orchestration/README.md).
- **Reverse ETL:** Writing prepared data from the analytical platform back into operational systems, such as a CRM. See [Chapter 01](01-data-engineering-foundations/README.md).
- **RLC (Row-Level Concurrency):** Databricks capability that detects write conflicts by row rather than by file, so concurrent changes to different rows of the same file can succeed under supported conditions. See [Chapter 13](13-delta-lake/README.md).
- **ROC-AUC / PR-AUC:** Areas under the receiver operating characteristic and precision-recall curves; PR-AUC is often more informative for rare positive classes. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **RocksDB:** Embedded key-value store that Spark can use as a streaming state store, holding state outside the JVM heap and thereby reducing garbage collection pressure. See [Chapter 21](21-streaming-data-processing/README.md).
- **Role-Playing Dimension:** One dimension used several times by the same fact with different meanings, such as order date and delivery date. See [Chapter 11](11-data-modelling/README.md).
- **Rollback / Roll-Forward:** A rollback restores the previous version; a roll-forward corrects the fault with a new one. Data changes often need their own recovery plan. See [Chapter 29](29-cicd-and-deployment/README.md).
- **ROLLUP / CUBE / GROUPING SETS:** Extensions of `GROUP BY` that calculate several aggregation levels in one query. See [Chapter 09](09-sql-and-spark-sql/README.md).
- **Rollup Table:** Aggregate table that summarises detailed data at a coarser level, for example per day rather than per event. Related: [Chapter 19](19-gold-layer/README.md).
- **Root Cause Analysis (RCA):** Systematic search for the underlying cause of a fault rather than only its symptom. Related: [Chapter 30](30-production-engineering/README.md).
- **Row Filter:** Unity Catalog SQL UDF restricting which rows of a table are visible to a principal at query execution time. See [Chapter 14](14-unity-catalog/README.md) and [Chapter 26](26-governance-and-security/README.md).
- **Row Group:** Horizontal section of a Parquet file that contains column data and its own statistics. See [Chapter 13](13-delta-lake/README.md).
- **Row-Oriented vs Columnar Storage:** Row orientation stores complete records together and suits OLTP; columnar storage keeps the values of a column together and suits analytical scans and compression. See [Chapter 13](13-delta-lake/README.md).
- **ROW_NUMBER, RANK and DENSE_RANK:** Window functions for ordering rows: `ROW_NUMBER` is unique, `RANK` leaves gaps after ties, and `DENSE_RANK` does not. See [Chapter 09](09-sql-and-spark-sql/README.md).
- **ROWS vs RANGE (Window Frame):** `ROWS` limits a window by the physical number of rows; `RANGE` limits it by the ordering value and includes ties. See [Chapter 09](09-sql-and-spark-sql/README.md).
- **RPC (Remote Procedure Call):** Calling a function in another process or on another machine; gRPC is a widely used implementation. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **RPO / RTO (Recovery Point / Time Objective):** RPO is the maximum tolerable data loss, expressed as time; RTO is the maximum tolerable time until recovery. See [Chapter 30](30-production-engineering/README.md).
- **Run As Identity:** User or service principal whose permissions a job uses during execution. See [Chapter 24](24-lakeflow-jobs-and-orchestration/README.md).
- **Runbook:** Step-by-step instructions for operation, diagnosis and recovery. See [Chapter 30](30-production-engineering/README.md).

## S

- **Salting:** Technique that adds an artificial key component to distribute a heavily skewed key over several partitions. See [Chapter 10](10-advanced-spark-processing/README.md).
- **SAML (Security Assertion Markup Language):** XML-based standard for exchanging authentication information for single sign-on. See [Chapter 03](03-azure-databricks-platform/README.md).
- **Sampling (Random / Stratified):** Selecting part of a dataset; stratified sampling preserves the proportions of important groups. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **SAS (Shared Access Signature):** Signed URL or token granting time-limited rights to Azure Storage; it must be protected like a password. See [Chapter 15](15-cloud-storage-and-connectivity/README.md).
- **Scalability (Vertical / Horizontal):** Vertical scaling uses a larger machine; horizontal scaling distributes work over more machines. See [Chapter 01](01-data-engineering-foundations/README.md).
- **SCD (Slowly Changing Dimension):** Dimensional modelling technique tracking attribute history (Type 1 overwrites; Type 2 maintains versioned rows with `[valid_from, valid_to)` intervals). See [Chapter 11](11-data-modelling/README.md) and [Chapter 20](20-incremental-data-processing/README.md).
- **SCD Type 1 / Type 2:** Type 1 overwrites an attribute and loses its history; Type 2 closes the current row and adds a new version with a validity period. See [Chapter 11](11-data-modelling/README.md) and [Chapter 20](20-incremental-data-processing/README.md).
- **Schema (Database):** Second level of the Unity Catalog namespace containing tables, views, volumes and functions. The word also describes the column structure of a table. See [Chapter 14](14-unity-catalog/README.md).
- **Schema Drift:** Unannounced change in the structure of source data, such as a renamed column or changed type. See [Chapter 16](16-data-ingestion/README.md).
- **Schema Enforcement:** Rejection of writes whose columns or types are incompatible with the target table. See [Chapter 13](13-delta-lake/README.md).
- **Schema Evolution:** Controlled adaptation of a table schema to new or changed columns. See [Chapter 13](13-delta-lake/README.md) and [Chapter 16](16-data-ingestion/README.md).
- **Schema Hints:** Auto Loader setting that defines the types of selected columns whilst the remaining schema is inferred. See [Chapter 23](23-lakeflow-declarative-pipelines/README.md).
- **Schema Inference:** Automatic derivation of a schema from the data; convenient for exploration but potentially expensive and unstable in production. See [Chapter 08](08-pyspark-dataframe-api/README.md).
- **Schema-on-Read vs Schema-on-Write:** Schema-on-read interprets the structure during a query; schema-on-write checks it before data is stored. See [Chapter 01](01-data-engineering-foundations/README.md) and [Chapter 13](13-delta-lake/README.md).
- **scikit-learn:** Python library for classical machine learning with a uniform interface for models and preprocessing. See [Chapter 04](04-databricks-compute/README.md).
- **SCIM (System for Cross-domain Identity Management):** Standard for synchronising users and groups from an identity provider to Databricks. See [Chapter 03](03-azure-databricks-platform/README.md).
- **SDK (Software Development Kit):** Libraries and tools for using a platform from a programming language, such as the Databricks SDK for Python. See [Chapter 05](05-notebooks-and-development/README.md).
- **Secret Scope:** Named collection of secrets in Databricks, stored by Databricks or backed by Azure Key Vault. See [Chapter 26](26-governance-and-security/README.md).
- **Securable Object:** Object on which Unity Catalog privileges can be granted, such as a catalog, schema, table, volume or external location. See [Chapter 14](14-unity-catalog/README.md).
- **Semantic Layer:** Central business definitions of measures, dimensions and relationships that several tools share, so a metric is calculated the same way everywhere. See [Chapter 31](31-databricks-sql-and-analytics/README.md).
- **Semi Join / Anti Join:** A left semi join returns left rows with a match; a left anti join returns left rows without one. Neither adds columns or duplicates rows. See [Chapter 09](09-sql-and-spark-sql/README.md).
- **SemVer (Semantic Versioning):** Version scheme `MAJOR.MINOR.PATCH` for incompatible changes, compatible additions and corrections. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Separation of Storage and Compute:** Architecture in which data is stored independently of processing clusters, so both can be scaled and paid for separately. See [Chapter 12](12-data-lakehouse-architecture/README.md).
- **Sequence Column:** Column that defines the correct order of changes to the same key, for example a log sequence number. See [Chapter 23](23-lakeflow-declarative-pipelines/README.md).
- **Serialisation:** Converting objects into bytes for transfer or storage; frequent conversion between the JVM and Python is a common cost of ordinary Python UDFs. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Serverless Compute:** Databricks-managed compute pools with rapid startup, automatic scaling, and execution-only DBU billing for jobs, notebooks, pipelines, and SQL warehouses. See [Chapter 04](04-databricks-compute/README.md).
- **Service Endpoint:** Route from a subnet to an Azure service over the Azure backbone, where the service keeps its public address. See [Chapter 15](15-cloud-storage-and-connectivity/README.md).
- **Service Principal (SP):** Non-human identity for applications, jobs and automation. See [Chapter 02](02-azure-cloud-foundations/README.md) and [Chapter 26](26-governance-and-security/README.md).
- **Session Window:** Time window of variable length that stays open whilst events keep arriving and closes after a defined period of inactivity. See [Chapter 21](21-streaming-data-processing/README.md).
- **Set Operations:** `UNION`, `INTERSECT` and `EXCEPT`, which combine the results of queries with compatible columns. `UNION` removes duplicates, whereas `UNION ALL` keeps them. See [Chapter 09](09-sql-and-spark-sql/README.md).
- **SFTP (SSH File Transfer Protocol):** Encrypted protocol for transferring files, still common for partner and legacy system deliveries. See [Chapter 02](02-azure-cloud-foundations/README.md).
- **Shallow Clone / Deep Clone:** A shallow clone copies only the metadata and refers to the source files; a deep clone also copies the data. See [Chapter 13](13-delta-lake/README.md).
- **Sharding:** Distributing the data of a database over several independent servers by a key. Related: [Chapter 01](01-data-engineering-foundations/README.md).
- **Shared Responsibility Model:** Division of security duties between cloud provider and customer, which depends on the service model. Related: [Chapter 02](02-azure-cloud-foundations/README.md).
- **SHIR (Self-Hosted Integration Runtime):** Data Factory component installed in a private network to reach sources that are not accessible from Azure directly. See [Chapter 02](02-azure-cloud-foundations/README.md).
- **SHJ (Shuffled Hash Join):** Join strategy that shuffles both sides and builds a hash table from the smaller side of each partition. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Shuffle:** Expensive cross-executor network redistribution of data required by wide transformations (`groupBy`, `join`, `repartition`, `orderBy`). See [Chapter 07](07-apache-spark-fundamentals/README.md) and [Chapter 10](10-advanced-spark-processing/README.md).
- **Shuffle Partitions:** Number of partitions after a shuffle, set by `spark.sql.shuffle.partitions` (200 by default in open-source Spark) and adjusted at runtime by AQE. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Shuffle Read / Shuffle Write:** Data that tasks write for other tasks during a shuffle, and data that the following stage reads; both are shown per stage in the Spark UI. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Silver Layer:** Conformed Medallion layer holding cleansed, standardised, deduplicated, validated, and joined domain entities. See [Chapter 18](18-silver-layer/README.md).
- **SIMD (Single Instruction, Multiple Data):** Processor technique that applies one instruction to several values at once, used by vectorised engines such as Photon. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Simpson's Paradox:** Effect in which a relationship within groups disappears or reverses when the groups are combined. See [Chapter 31](31-databricks-sql-and-analytics/README.md).
- **Single-Node Compute:** Compute with a driver but no workers, suitable for small datasets and single-machine libraries. See [Chapter 04](04-databricks-compute/README.md).
- **Skew Join Optimisation:** AQE feature that splits oversized partitions of a join into smaller parts and processes them in parallel. See [Chapter 10](10-advanced-spark-processing/README.md).
- **SKU (Stock Keeping Unit):** Selected variant or price tier of an Azure service. See [Chapter 02](02-azure-cloud-foundations/README.md).
- **SLA / SLO / SLI:** Service Level Agreement (external commitment), Service Level Objective (internal reliability target), and Service Level Indicator (measured metric). See [Chapter 30](30-production-engineering/README.md).
- **Sliding Window:** Fixed-length time window that advances by a smaller step than its length, so one event can belong to several windows. See [Chapter 21](21-streaming-data-processing/README.md).
- **Small-File Problem:** Performance loss caused by many small files, since listing, opening and planning take longer than reading the data. See [Chapter 13](13-delta-lake/README.md) and [Chapter 25](25-performance-and-optimization/README.md).
- **SMJ (Sort-Merge Join):** Join strategy that shuffles and sorts both sides by key before merging them; robust for two large inputs. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Snapshot Isolation:** Property that a reader sees one consistent table version, even whilst other transactions write. See [Chapter 13](13-delta-lake/README.md).
- **Snowflake Schema:** Dimensional model whose dimensions are normalised into several related tables. Unrelated to the Snowflake product. See [Chapter 11](11-data-modelling/README.md).
- **Soft Delete vs Hard Delete:** A soft delete marks a row as deleted and keeps it; a hard delete removes the row. Snapshot comparison or CDC is needed to detect hard deletes in a source. See [Chapter 20](20-incremental-data-processing/README.md).
- **Source System:** Operational system in which data originates and which remains the reference for its original value, for example an ERP system. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Spark Connect:** Decoupled client-server gRPC protocol enabling remote DataFrame execution without direct access to the driver JVM or RDDs. See [Chapter 05](05-notebooks-and-development/README.md) and [Chapter 10](10-advanced-spark-processing/README.md).
- **Spark MLlib:** Spark library for distributed machine learning on DataFrames. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **Spark Session:** Entry point for DataFrames, SQL and configuration; available as `spark` in Databricks notebooks. See [Chapter 07](07-apache-spark-fundamentals/README.md) and [Chapter 05](05-notebooks-and-development/README.md).
- **Spark UI:** Web interface showing jobs, stages, tasks, SQL plans, storage and executors of a Spark application. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **Speculative Execution:** Starting a second copy of an unusually slow task and using whichever result finishes first. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **Spill:** Writing intermediate data to disk when it does not fit into execution memory, which slows down a stage. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Spot VM:** Discounted Azure capacity that can be withdrawn at short notice; suitable for repeatable work on workers but risky for the driver. See [Chapter 04](04-databricks-compute/README.md).
- **SQL Alert:** Databricks SQL object that runs a query on a schedule, compares the result with a condition and sends a notification. See [Chapter 31](31-databricks-sql-and-analytics/README.md).
- **SQL (Structured Query Language):** Declarative language for defining, querying and changing relational data. See [Chapter 09](09-sql-and-spark-sql/README.md).
- **SQL Warehouse:** Dedicated SQL compute endpoint (Serverless, Pro, or Classic) powering Databricks SQL Editor, AI/BI Dashboards, Genie, and external BI tools. See [Chapter 04](04-databricks-compute/README.md) and [Chapter 31](31-databricks-sql-and-analytics/README.md).
- **SSO / MFA (Single Sign-On / Multi-Factor Authentication):** SSO allows one sign-in for several applications; MFA requires an additional proof of identity. See [Chapter 26](26-governance-and-security/README.md).
- **Standard Deviation / Variance:** Measures of the spread of values around their mean; the standard deviation is the square root of the variance. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Standardisation (Data):** Converting names, formats, units and codes into one agreed representation. See [Chapter 18](18-silver-layer/README.md).
- **Star Schema:** Dimensional model with a central fact table directly connected to denormalised dimension tables. See [Chapter 11](11-data-modelling/README.md).
- **State Store:** Versioned storage in which stateful streaming operators, such as aggregations, joins and deduplication, keep intermediate results between micro-batches. See [Chapter 21](21-streaming-data-processing/README.md).
- **Stateful vs Stateless Processing:** Stateless operations, such as filters, handle each record independently; stateful operations, such as windowed aggregations, need information retained from earlier records. See [Chapter 21](21-streaming-data-processing/README.md).
- **Static Type Checking:** Checking type hints before execution with a tool such as mypy. See [Chapter 06](06-python-for-data-engineering/README.md).
- **Storage Credential:** Unity Catalog object that encapsulates an Azure identity for accessing cloud storage. See [Chapter 14](14-unity-catalog/README.md).
- **Storage Level:** Setting for `persist` that determines whether data is kept in memory, on disk, serialised or replicated. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Storage Tier (Hot, Cool, Cold, Archive):** Storage class that balances storage price against access price; archived blobs must be rehydrated before reading. See [Chapter 02](02-azure-cloud-foundations/README.md).
- **Stored Procedure:** Named program stored in the catalogue that executes a sequence of SQL statements. Related: [Chapter 09](09-sql-and-spark-sql/README.md).
- **Straggler:** Task that takes much longer than the others in its stage and thereby delays the stage. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **Stream Processing (Streaming):** Continuous or near-continuous processing of an unbounded sequence of events as they arrive, which requires explicit handling of state, ordering and late data. See [Chapter 01](01-data-engineering-foundations/README.md) and [Chapter 21](21-streaming-data-processing/README.md).
- **Stream-Static Join:** Join between a stream and a table that is not itself read as a stream, commonly used for enrichment. See [Chapter 21](21-streaming-data-processing/README.md).
- **Stream-Stream Join:** Join between two streams that retains events from both sides as state; watermarks and time conditions limit its size. See [Chapter 21](21-streaming-data-processing/README.md).
- **Streaming Table:** Unity Catalog table to which a pipeline adds new data incrementally. See [Chapter 23](23-lakeflow-declarative-pipelines/README.md).
- **Struct, Array and Map:** Complex data types for grouped fields, ordered lists and key-value pairs. See [Chapter 08](08-pyspark-dataframe-api/README.md).
- **StructType / Schema Definition:** Explicit declaration of column names, types and nullability in PySpark, which avoids unreliable schema inference. See [Chapter 08](08-pyspark-dataframe-api/README.md).
- **Structured Logging:** Log output with named fields, for example as JSON, that can be searched and evaluated automatically. See [Chapter 06](06-python-for-data-engineering/README.md).
- **Structured, Semi-Structured and Unstructured Data:** Structured data follows a fixed tabular schema; semi-structured data, such as JSON, carries a flexible structure; unstructured data, such as images or free text, has no tabular schema. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Structured Streaming:** Spark's stream processing engine, which treats a stream as an incrementally growing table and uses the DataFrame API. See [Chapter 21](21-streaming-data-processing/README.md).
- **Subquery (Correlated):** Query inside another query; a correlated subquery refers to columns of the outer query. See [Chapter 09](09-sql-and-spark-sql/README.md).
- **Supervised Learning:** Learning from examples with known target values, for regression or classification. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **Surrogate Key:** Artificial key without business meaning, generated by the platform; needed, for example, to distinguish SCD Type 2 versions. See [Chapter 11](11-data-modelling/README.md).
- **Synthetic Data:** Artificially generated data with realistic structure, used for tests without real personal data. See [Chapter 01](01-data-engineering-foundations/README.md).
- **System of Record:** Authoritative system for a particular piece of data; conflicting copies are resolved in its favour. See [Chapter 17](17-bronze-layer/README.md).
- **System Tables (`system` catalog):** Account-level analytical tables exposing billing (`system.billing.usage`), audit logs (`system.access.audit`), lineage (`system.access.table_lineage`), query history (`system.query.history`), and Lakeflow operational metrics (`system.lakeflow.*`). See [Chapter 30](30-production-engineering/README.md).

## T

- **Table Protocol / Table Features:** Declaration of the capabilities a Delta client must support in order to read or write a table. See [Chapter 13](13-delta-lake/README.md).
- **Table Statistics:** Information such as row counts and minimum and maximum values, used for data skipping and planning. See [Chapter 13](13-delta-lake/README.md).
- **Task Slot (Core):** Unit of executor capacity that runs one task at a time by default; the total number of slots limits parallelism. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **Task Values:** Small values passed from one task to downstream tasks in Lakeflow Jobs. See [Chapter 24](24-lakeflow-jobs-and-orchestration/README.md).
- **TCO (Total Cost of Ownership):** All costs of a solution over its lifetime, including operation and personnel as well as usage charges. See [Chapter 04](04-databricks-compute/README.md).
- **Technical Debt:** Future additional effort caused by simplified or outdated technical decisions. Related: [Chapter 30](30-production-engineering/README.md).
- **Telemetry:** Automatically collected measurements from devices, vehicles, applications or pipelines. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Terraform:** Declarative IaC tool that compares the desired configuration with the recorded and actual state and creates a plan of changes. See [Chapter 28](28-infrastructure-as-code/README.md).
- **Terraform Module:** Reusable group of Terraform resources with inputs and outputs. See [Chapter 28](28-infrastructure-as-code/README.md).
- **Terraform Provider:** Plugin through which Terraform manages a platform such as Azure or Databricks. See [Chapter 28](28-infrastructure-as-code/README.md).
- **Terraform State:** Persistent JSON mapping between declarative Terraform configuration and real cloud/Databricks resources, requiring remote encrypted storage and state locking. See [Chapter 28](28-infrastructure-as-code/README.md).
- **Test Coverage:** Share of code executed by tests; it does not show whether the results are checked meaningfully. See [Chapter 27](27-data-engineering-testing/README.md).
- **Test Fixture:** Prepared and reproducible initial state for a test, such as a Spark session or a small DataFrame. See [Chapter 27](27-data-engineering-testing/README.md).
- **Test Pyramid:** Guideline favouring many fast unit tests, fewer integration tests and very few end-to-end tests. See [Chapter 27](27-data-engineering-testing/README.md).
- **Time Series:** Sequence of measurements ordered by time, usually identified by an entity, a signal and a timestamp. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Time Travel:** Querying or restoring historical Delta Lake snapshots using `VERSION AS OF` or `TIMESTAMP AS OF` within retention bounds. See [Chapter 13](13-delta-lake/README.md).
- **Timeout:** Maximum duration after which a task or request is cancelled. See [Chapter 24](24-lakeflow-jobs-and-orchestration/README.md).
- **TLS (Transport Layer Security):** Protocol for encrypted and authenticated network connections, used for example by HTTPS. See [Chapter 26](26-governance-and-security/README.md).
- **Token:** Unit of text processed by a language model, often part of a word; it determines context usage and cost. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Tombstone:** Marker that records the deletion of a key or file, allowing the deletion to be propagated before the data is physically removed. See [Chapter 20](20-incremental-data-processing/README.md).
- **Topic:** Named stream of events in a broker such as Kafka, divided into partitions; the counterpart in Azure Event Hubs is an event hub. See [Chapter 21](21-streaming-data-processing/README.md).
- **Training-Serving Skew:** Difference between the data or logic used in training and in production. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Training, Validation and Test Set:** Separate data for learning, selecting and finally evaluating a model; the test set must not influence decisions. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Transformation (Narrow / Wide):** Lazy operation that produces a new DataFrame. Narrow transformations work within a partition; wide transformations require a shuffle. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **Transformer:** Neural network architecture based on attention mechanisms and the foundation of modern language models. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **transformWithState:** Structured Streaming operator for custom stateful logic with typed state, timers and expiry. See [Chapter 21](21-streaming-data-processing/README.md).
- **Trigger (Job):** Condition that starts a job, such as a schedule, newly arrived files, a table update or continuous execution. See [Chapter 24](24-lakeflow-jobs-and-orchestration/README.md).
- **Trigger (Structured Streaming):** Setting that controls when a streaming query starts a micro-batch, for example a fixed interval (`processingTime`) or `availableNow`. See [Chapter 21](21-streaming-data-processing/README.md).
- **Trunk-Based Development:** Working method with short-lived branches that are merged frequently into one main branch. See [Chapter 29](29-cicd-and-deployment/README.md).
- **TTL (Time to Live):** Period after which stored data or state expires and may be removed automatically. See [Chapter 21](21-streaming-data-processing/README.md).
- **Tumbling Window:** Fixed-length, non-overlapping time window; every event belongs to exactly one window. See [Chapter 21](21-streaming-data-processing/README.md).
- **Tungsten:** Spark physical execution engine providing off-heap compact binary memory management, cache-aware computation, and whole-stage code generation. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Type Hint:** Annotation of expected types in Python, checked by external tools but not enforced at runtime. See [Chapter 06](06-python-for-data-engineering/README.md).
- **Type Widening:** Changing a column to a larger compatible type, such as `INT` to `BIGINT`, without rewriting existing files. See [Chapter 13](13-delta-lake/README.md).

## U

- **UDF (User-Defined Function):** Function written by a user and called in SQL or DataFrames. Python UDFs are opaque to the optimiser and usually slower than built-in functions. See [Chapter 09](09-sql-and-spark-sql/README.md).
- **Unified Memory Management:** Spark model in which execution and storage share one memory region and can borrow unused space from each other. See [Chapter 10](10-advanced-spark-processing/README.md).
- **UniForm (Universal Format):** Delta Lake capability that generates Iceberg metadata so that Iceberg clients can read the same data files. See [Chapter 13](13-delta-lake/README.md).
- **Union / unionByName:** `union` appends rows by column position; `unionByName` matches columns by name and is safer when their order can differ. See [Chapter 08](08-pyspark-dataframe-api/README.md).
- **Unit Test:** Automated test of a small unit, such as one transformation, with controlled input data. See [Chapter 27](27-data-engineering-testing/README.md).
- **Unity Catalog:** Centralised fine-grained governance layer for data and AI assets across Azure Databricks workspaces using a 3-level namespace (`catalog.schema.object`). See [Chapter 14](14-unity-catalog/README.md).
- **Unsupervised Learning:** Learning without target values, for example to find clusters or reduce dimensions. Related: [Chapter 32](32-machine-learning-and-ai/README.md).
- **UPN (User Principal Name):** Sign-in name of a user in Entra ID, usually in the form of an email address. See [Chapter 02](02-azure-cloud-foundations/README.md).
- **Upsert:** Operation that updates a row when its key exists and inserts it otherwise; implemented in Delta Lake with `MERGE INTO`. See [Chapter 20](20-incremental-data-processing/README.md).
- **UTC (Coordinated Universal Time):** Global time reference without daylight saving time; recommended for stored timestamps. See [Chapter 06](06-python-for-data-engineering/README.md).
- **UUID / GUID:** 128-bit identifier that can be generated without central coordination and is practically unique. See [Chapter 06](06-python-for-data-engineering/README.md).

## V

- **VACUUM:** Delta Lake maintenance command permanently deleting unreferenced Parquet files older than the configured retention threshold (default 7 days). See [Chapter 13](13-delta-lake/README.md).
- **VARIANT:** Data type for semi-structured data that stores values such as JSON in a binary encoding and permits querying by path. See [Chapter 08](08-pyspark-dataframe-api/README.md) and [Chapter 17](17-bronze-layer/README.md).
- **Vector Search:** Search for the most similar embeddings, often combined with keyword search as hybrid search. See [Chapter 32](32-machine-learning-and-ai/README.md).
- **Vectorised Execution:** Processing data in columnar batches rather than one row at a time, which uses the processor more efficiently. See [Chapter 10](10-advanced-spark-processing/README.md).
- **View / Temporary View:** A view stores a query, not data; a temporary view exists only in the current Spark session. See [Chapter 09](09-sql-and-spark-sql/README.md).
- **VIN (Vehicle Identification Number):** Unique 17-character identifier of a vehicle; it can constitute personal data if it can be linked to a person. See [Chapter 01](01-data-engineering-foundations/README.md).
- **Virtual Environment:** Isolated Python installation for the dependencies of one project. See [Chapter 06](06-python-for-data-engineering/README.md).
- **VNet Injection:** Deployment of classic Databricks compute into a customer-managed virtual network. See [Chapter 03](03-azure-databricks-platform/README.md).
- **VNet (Virtual Network):** Private Azure network with an address range and subnets in which resources communicate. See [Chapter 02](02-azure-cloud-foundations/README.md) and [Chapter 26](26-governance-and-security/README.md).
- **Volume (Unity Catalog):** Governed logical container in Unity Catalog providing access control and lineage over non-tabular files via `/Volumes/<catalog>/<schema>/<volume>/`. See [Chapter 14](14-unity-catalog/README.md).

## W

- **WAL (Write-Ahead Log):** Log to which a change is written before it takes effect, so that the state can be recovered after a failure. See [Chapter 13](13-delta-lake/README.md).
- **Warehouse Sizing vs Scaling:** A larger SQL warehouse size gives individual queries more resources; more clusters allow more queries to run concurrently. See [Chapter 31](31-databricks-sql-and-analytics/README.md).
- **Watermark (Structured Streaming):** Event-time threshold (`max_event_time - delay_threshold`) bounding how long stateful streaming operators retain state before dropping excessively late records. See [Chapter 21](21-streaming-data-processing/README.md).
- **Webhook:** HTTP callback with which a source system notifies a receiver when an event occurs, rather than waiting to be polled. See [Chapter 16](16-data-ingestion/README.md).
- **Wheel (`.whl`):** Built Python package format for installing versioned code on clusters and in jobs. See [Chapter 06](06-python-for-data-engineering/README.md).
- **Whole-Stage Code Generation:** Spark technique that compiles several operators of a stage into one Java function to reduce call overhead. See [Chapter 10](10-advanced-spark-processing/README.md).
- **Widget:** Input parameter of a notebook that jobs and users can set. See [Chapter 05](05-notebooks-and-development/README.md).
- **Window Function:** Function that calculates a value over related rows without collapsing them, for example `ROW_NUMBER()` or a running total. See [Chapter 09](09-sql-and-spark-sql/README.md).
- **Window (Streaming):** Grouping of events by time interval. Tumbling windows do not overlap, sliding windows overlap, and session windows close after a gap in activity. See [Chapter 21](21-streaming-data-processing/README.md).
- **Worker Node:** Machine in a cluster that provides CPU, memory and local storage for executors. See [Chapter 07](07-apache-spark-fundamentals/README.md).
- **Workload Identity Federation:** Exchange of a token from a trusted external issuer, such as GitHub Actions, for access without a long-lived secret. See [Chapter 29](29-cicd-and-deployment/README.md).
- **Workspace-Catalog Binding:** Unity Catalog setting that restricts from which workspaces a catalog can be used. See [Chapter 14](14-unity-catalog/README.md).
- **WORM (Write Once, Read Many):** Storage mode in which data cannot be changed or deleted during its retention period. See [Chapter 15](15-cloud-storage-and-connectivity/README.md).
- **Write-Audit-Publish (WAP):** Pattern that writes data to a non-public area, checks it and only then makes it visible to consumers. See [Chapter 22](22-data-quality-and-reliability/README.md).
- **Write Conflict:** Situation in which concurrent transactions change or read overlapping data, so that one commit fails and must be repeated. See [Chapter 13](13-delta-lake/README.md).

## X

- **XML (Extensible Markup Language):** Tag-based text format for hierarchical data, often found in enterprise and industrial interfaces. See [Chapter 16](16-data-ingestion/README.md).

## Z

- **Z-Ordering:** Co-locating related column values in the same files to improve data skipping; for new tables liquid clustering is generally recommended. See [Chapter 13](13-delta-lake/README.md) and [Chapter 25](25-performance-and-optimization/README.md).
