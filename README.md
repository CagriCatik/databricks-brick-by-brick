<h1 align="center">Azure Databricks for Data Engineers</h1>

<p align="center">
  <a href="https://mccatik.github.io/Azure-Databricks-Spark-Data-Engineering/">
    <img src="https://img.shields.io/badge/docs-GitHub%20Pages-222?logo=github" alt="GitHub Pages">
  </a>
  <a href="https://www.python.org">
    <img src="https://img.shields.io/badge/python-3.x-3776AB?logo=python&logoColor=white" alt="Python">
  </a>
  <a href="https://azure.microsoft.com/products/databricks">
    <img src="https://img.shields.io/badge/platform-Azure%20Databricks-FF3621?logo=databricks&logoColor=white" alt="Platform: Azure Databricks">
  </a>
</p>

---

## Overview

A structured, hands-on curriculum for building and operating a **data lakehouse** on Azure Databricks. It covers
Apache Spark, Delta Lake, Unity Catalog, Lakeflow, streaming, testing, infrastructure as code and production
operations, up to analytics and machine learning. A continuous **Formula 1** project applies the
**Medallion Architecture** (Landing → Bronze → Silver → Gold).

It is written for software and data engineers who want to learn the platform systematically or refresh specific topics.

## Start here

| Goal | Document |
| --- | --- |
| Understand the structure and find a chapter | [Knowledge base](learning/README.md) |
| Choose a learning path and follow the schedule | [Roadmap](learning/ROADMAP.md) |
| Check topics and prerequisites per chapter | [Curriculum](learning/CURRICULUM.md) |
| Look up a term (more than 650 entries) | [Glossary](learning/GLOSSARY.md) |
| Look up a Databricks CLI command | [CLI cheat sheet](learning/CLI-CHEATSHEET.md) |
| Track your own progress | [Progress](learning/PROGRESS.md) |
| Practise SQL, PySpark and Terraform | [Practice exercises](practice/EXERCISES.md) |
| Follow the Formula 1 course step by step | [Formula 1 course](projects/formula1-lakehouse/docs/index.md) |

## Learning plan

The intensive plan covers all chapters in **17 days, from 25 December 2026 to 10 January 2027**, at 8 to 10 hours per
day. It includes the core examples, selected exercises, a compact capstone and a final review. The
[roadmap](learning/ROADMAP.md#study-schedule) contains the daily plan and the priorities if time runs short.

```mermaid
gantt
    title Intensive plan by phase
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    tickInterval 2day
    todayMarker off
    section Phase I
    Foundations (Ch 01-06) :p1, 2026-12-25, 72h
    section Phase II
    Spark and SQL (Ch 07-10) :p7, after p1, 48h
    section Phase III
    Architecture and Storage (Ch 11-15) :p11, after p7, 72h
    section Phase IV
    Pipelines and Processing (Ch 16-21) :p16, after p11, 72h
    section Phase V
    Production Pipelines (Ch 22-25) :p22, after p16, 32h
    section Phase VI
    Enterprise Engineering (Ch 26-30) :p26, after p22, 40h
    section Phase VII
    Analytics ML and AI (Ch 31-32) :p31, after p26, 12h
    section Completion
    Formula 1 capstone :active, cap, after p31, 36h
    Final review :active, fin, after cap, 24h
```

## Curriculum

Each of the 32 chapters contains explanations, examples, exercises with solutions, and a knowledge check.

| Days | Phase | Chapters |
| --- | --- | --- |
| 1–3 | **I: Foundations** | [01 Data Engineering Foundations](learning/01-data-engineering-foundations/README.md) · [02 Azure Cloud Foundations](learning/02-azure-cloud-foundations/README.md) · [03 Azure Databricks Platform](learning/03-azure-databricks-platform/README.md) · [04 Databricks Compute](learning/04-databricks-compute/README.md) · [05 Notebooks and Development](learning/05-notebooks-and-development/README.md) · [06 Python for Data Engineering](learning/06-python-for-data-engineering/README.md) |
| 4–5 | **II: Spark and SQL** | [07 Apache Spark Fundamentals](learning/07-apache-spark-fundamentals/README.md) · [08 PySpark DataFrame API](learning/08-pyspark-dataframe-api/README.md) · [09 SQL and Spark SQL](learning/09-sql-and-spark-sql/README.md) · [10 Advanced Spark Processing](learning/10-advanced-spark-processing/README.md) |
| 6–8 | **III: Architecture and Storage** | [11 Data Modelling](learning/11-data-modelling/README.md) · [12 Data Lakehouse Architecture](learning/12-data-lakehouse-architecture/README.md) · [13 Delta Lake](learning/13-delta-lake/README.md) · [14 Unity Catalog](learning/14-unity-catalog/README.md) · [15 Cloud Storage and Connectivity](learning/15-cloud-storage-and-connectivity/README.md) |
| 9–11 | **IV: Pipelines and Processing** | [16 Data Ingestion](learning/16-data-ingestion/README.md) · [17 Bronze Layer](learning/17-bronze-layer/README.md) · [18 Silver Layer](learning/18-silver-layer/README.md) · [19 Gold Layer](learning/19-gold-layer/README.md) · [20 Incremental Data Processing](learning/20-incremental-data-processing/README.md) · [21 Streaming Data Processing](learning/21-streaming-data-processing/README.md) |
| 12–13 | **V: Production Pipelines** | [22 Data Quality and Reliability](learning/22-data-quality-and-reliability/README.md) · [23 Lakeflow Declarative Pipelines](learning/23-lakeflow-declarative-pipelines/README.md) · [24 Lakeflow Jobs and Orchestration](learning/24-lakeflow-jobs-and-orchestration/README.md) · [25 Performance and Optimization](learning/25-performance-and-optimization/README.md) |
| 13–14 | **VI: Enterprise Engineering** | [26 Governance and Security](learning/26-governance-and-security/README.md) · [27 Data Engineering Testing](learning/27-data-engineering-testing/README.md) · [28 Infrastructure as Code](learning/28-infrastructure-as-code/README.md) · [29 CI/CD and Deployment](learning/29-cicd-and-deployment/README.md) · [30 Production Engineering](learning/30-production-engineering/README.md) |
| 15 | **VII: Analytics, ML and AI** | [31 Databricks SQL and Analytics](learning/31-databricks-sql-and-analytics/README.md) · [32 Machine Learning and AI](learning/32-machine-learning-and-ai/README.md) |

## Repository structure

| Path | Content |
| --- | --- |
| [`learning/`](learning/README.md) | Curriculum with 32 chapters, roadmap and glossary |
| [`practice/`](practice/EXERCISES.md) | Exercises for SQL, PySpark, Databricks and Terraform |
| [`project/`](project/) | Course notebooks, from the introduction to the incremental Formula 1 load |
| [`projects/formula1-lakehouse/`](projects/formula1-lakehouse/README.md) | Formula 1 project with source code, tests, resources and course documentation |
| [`databricks.yml`](databricks.yml) | Declarative Automation Bundle definition |
| [`zensical.toml`](zensical.toml) | Configuration of the documentation site |

## Getting started

Many Python, SQL and Terraform examples run locally without a cloud account. Examples for Databricks and Azure need a
workspace or subscription and can incur costs. Much of the practice also works with
[Databricks Free Edition](learning/ROADMAP.md#using-databricks-free-edition). Each example states its
[execution environment](learning/README.md#execution-environments).

### Local setup

```bash
# 1. Clone the repository
git clone https://github.com/CagriCatik/Azure-Databricks-Spark-Data-Engineering.git
cd Azure-Databricks-Spark-Data-Engineering

# 2. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate         # Windows
# source .venv/bin/activate    # macOS / Linux

# 3. Install the documentation tool
pip install -r requirements.txt
```

### Preview and build the documentation

```bash
zensical serve          # live preview at http://localhost:8000
zensical build --clean  # build the static site into ./site
```

### Check the Markdown files

```bash
npx markdownlint-cli2
python learning/migration/validate_learning.py all
```


## Learning planning and progress

- [Learning Roadmap project](https://github.com/users/CagriCatik/projects/4) — 32 chapter issues on the board.
- [Milestones](https://github.com/CagriCatik/databricks-brick-by-brick/milestones) — eight learning phases.
- [Chapter-based tags and GitHub synchronization](README.tag-strategy.md) — workflow, configuration, commands, and tests.
- [Curriculum](curriculum.json) — canonical chapter definitions; [GitHub mapping](github-learning.json) — actual issue and milestone numbers.

Never close a chapter issue or move it to Done as a substitute for its verified completion tag.
