# Official Technical References Index

Central index of primary official documentation verified for this knowledge base (**Verification Date: 2026-12-24**). Each chapter maintains a dedicated `REFERENCES.md` recording exact deep links, applicable runtime versions, and feature lifecycle status.

## Primary Official Documentation Portals

| Technology                    | Official Portal                                                             | Primary Chapters        |
| ----------------------------- | --------------------------------------------------------------------------- | ----------------------- |
| Azure Databricks              | <https://learn.microsoft.com/en-us/azure/databricks/>                       | 01, 03–05, 12–26, 29–32 |
| Microsoft Azure               | <https://learn.microsoft.com/en-us/azure/>                                  | 02, 15, 26, 28          |
| Apache Spark                  | <https://spark.apache.org/docs/latest/>                                     | 07–10, 16, 21, 25       |
| PySpark API Reference         | <https://spark.apache.org/docs/latest/api/python/>                          | 08, 10, 16–21, 27       |
| Delta Lake                    | <https://docs.delta.io/latest/index.html>                                   | 13, 17–20, 25           |
| HashiCorp Terraform           | <https://developer.hashicorp.com/terraform/docs>                            | 28, 29                  |
| Databricks Terraform Provider | <https://registry.terraform.io/providers/databricks/databricks/latest/docs> | 28, 29                  |
| AzureRM Terraform Provider    | <https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs>     | 02, 15, 28              |
| MLflow                        | <https://mlflow.org/docs/latest/index.html>                                 | 32                      |
| Python 3 Documentation        | <https://docs.python.org/3/>                                                | 05, 06, 27              |
| Power BI Documentation        | <https://learn.microsoft.com/en-us/power-bi/>                               | 31                      |

## Verified Terminology and Version Baseline (2026-12-24)

| Area                           | Verified Current State                                                                                                                                        | Lifecycle Status                                              |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------- |
| Databricks Runtime LTS         | 15.4 LTS (Spark 3.5.0), 16.4 LTS (Spark 3.5.2), 17.3 LTS (Spark 4.0.0, Scala 2.13 only)                                                                       | Generally Available (LTS)                                     |
| Compute Access Modes           | Standard (formerly Shared), Dedicated (formerly Single User / Group), Serverless                                                                              | Generally Available                                           |
| Lakeflow Declarative Pipelines | `from pyspark import pipelines as dp`, `@dp.table`, `@dp.materialized_view`, `dp.create_auto_cdc_flow()` (supersedes legacy `import dlt` / Delta Live Tables) | Generally Available (Legacy `dlt` retained for compatibility) |
| Lakeflow Jobs                  | Orchestration service (formerly Databricks Workflows)                                                                                                         | Generally Available                                           |
| Lakeflow Connect               | Native managed ingestion connectors (databases, SaaS, cloud files, streaming)                                                                                 | Generally Available (connector-specific GA/Preview)           |
| Declarative Automation Bundles | Renamed from Databricks Asset Bundles (DABs); `databricks.yml` and `databricks bundle` CLI unchanged                                                          | Generally Available                                           |
| Unity Catalog Governance       | 3-level namespace, Volumes, Row Filters, Column Masks, ABAC with governed tags, Delta Sharing                                                                 | Generally Available (check workspace/region for ABAC updates) |
| Delta Lake Storage Features    | Liquid Clustering, Deletion Vectors, Change Data Feed, Predictive Optimization                                                                                | Generally Available                                           |
| System Tables                  | `system.billing.usage`, `system.access.audit`, `system.access.table_lineage`, `system.query.history`, `system.lakeflow.*`, `*_by_principal` views             | Generally Available                                           |
| Analytics and AI               | AI/BI Dashboards, AI/BI Genie, Mosaic AI Vector Search, Mosaic AI Model Serving, Feature Engineering in UC                                                    | Generally Available                                           |
| Terraform Providers            | Terraform CLI `1.17.x`, `databricks/databricks` `~> 1.146`, `hashicorp/azurerm` `~> 5.16`                                                                     | Generally Available                                           |

## Chapter Reference Indexes

- Phase I: [Ch 01](01-data-engineering-foundations/REFERENCES.md) | [Ch 02](02-azure-cloud-foundations/REFERENCES.md) | [Ch 03](03-azure-databricks-platform/REFERENCES.md) | [Ch 04](04-databricks-compute/REFERENCES.md) | [Ch 05](05-notebooks-and-development/REFERENCES.md) | [Ch 06](06-python-for-data-engineering/REFERENCES.md)
- Phase II: [Ch 07](07-apache-spark-fundamentals/REFERENCES.md) | [Ch 08](08-pyspark-dataframe-api/REFERENCES.md) | [Ch 09](09-sql-and-spark-sql/REFERENCES.md) | [Ch 10](10-advanced-spark-processing/REFERENCES.md)
- Phase III: [Ch 11](11-data-modelling/REFERENCES.md) | [Ch 12](12-data-lakehouse-architecture/REFERENCES.md) | [Ch 13](13-delta-lake/REFERENCES.md) | [Ch 14](14-unity-catalog/REFERENCES.md) | [Ch 15](15-cloud-storage-and-connectivity/REFERENCES.md)
- Phase IV: [Ch 16](16-data-ingestion/REFERENCES.md) | [Ch 17](17-bronze-layer/REFERENCES.md) | [Ch 18](18-silver-layer/REFERENCES.md) | [Ch 19](19-gold-layer/REFERENCES.md) | [Ch 20](20-incremental-data-processing/REFERENCES.md) | [Ch 21](21-streaming-data-processing/REFERENCES.md)
- Phase V: [Ch 22](22-data-quality-and-reliability/REFERENCES.md) | [Ch 23](23-lakeflow-declarative-pipelines/REFERENCES.md) | [Ch 24](24-lakeflow-jobs-and-orchestration/REFERENCES.md) | [Ch 25](25-performance-and-optimization/REFERENCES.md)
- Phase VI: [Ch 26](26-governance-and-security/REFERENCES.md) | [Ch 27](27-data-engineering-testing/REFERENCES.md) | [Ch 28](28-infrastructure-as-code/REFERENCES.md) | [Ch 29](29-cicd-and-deployment/REFERENCES.md) | [Ch 30](30-production-engineering/REFERENCES.md)
- Phase VII: [Ch 31](31-databricks-sql-and-analytics/REFERENCES.md) | [Ch 32](32-machine-learning-and-ai/REFERENCES.md)
