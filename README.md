<h1 align="center">Databricks — Brick by Brick</h1>

<p align="center">
  <strong>Hands-on data lakehouse engineering on Azure Databricks — built, validated, and tagged chapter by chapter from foundations to production.</strong>
</p>

<p align="center">
  <a href="https://github.com/CagriCatik/databricks-brick-by-brick">
    <img src="https://img.shields.io/badge/GitHub-databricks--brick--by--brick-181717?logo=github" alt="GitHub Repository">
  </a>
  <a href="https://cagricatik.github.io/databricks-brick-by-brick/">
    <img src="https://img.shields.io/badge/docs-Zensical-222222" alt="Docs: Zensical">
  </a>
  <a href="https://azure.microsoft.com/products/databricks">
    <img src="https://img.shields.io/badge/platform-Azure%20Databricks-FF3621?logo=databricks&logoColor=white" alt="Platform: Azure Databricks">
  </a>
  <a href="https://spark.apache.org/">
    <img src="https://img.shields.io/badge/Apache%20Spark-4.x-E25A1C?logo=apachespark&logoColor=white" alt="Apache Spark 4.x">
  </a>
  <a href="https://www.python.org">
    <img src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white" alt="Python 3.11+">
  </a>
  <a href="learning/CURRICULUM.md">
    <img src="https://img.shields.io/badge/curriculum-32%20chapters%20%C2%B7%207%20phases-0A7E8C" alt="32 Chapters across 7 Phases">
  </a>
</p>

---

## Overview

**Databricks — Brick by Brick** is a structured engineering curriculum and practical lab repository for designing,
building, and operating a **Data Lakehouse** on **Azure Databricks**. Across **32 chapters in 7 phases**, it progresses
from platform foundations, Apache Spark, and SQL to Delta Lake, Unity Catalog, Medallion pipelines (Landing → Bronze →
Silver → Gold), Structured Streaming, Lakeflow orchestration, data quality, Terraform, CI/CD, production operations,
Databricks SQL, and ML/AI engineering.

Unlike a static dump of notes, this repository is engineered around three principles:

1. **Incremental mastery ("brick by brick"):** All 32 chapters are declared in [`curriculum.json`](curriculum.json),
   while directories under [`learning/`](learning/README.md) are added as each chapter is actively studied, validated,
   and sealed with an immutable annotated Git tag (`chapter/<NN-slug>`).
1. **Local-first, cloud-ready execution:** Deterministic Python, DuckDB SQL, and WSL2 PySpark labs run offline in
   milliseconds, paired with `# Databricks notebook source` (`.py`) notebooks and live VS Code bundle sync for Azure
   Databricks and Databricks Free Edition.
1. **Docs-as-Code consistency:** Every chapter follows a uniform 10-part technical structure (fundamentals,
   architecture, core concepts, implementation, advanced internals, best practices, troubleshooting, production
   scenarios, interview check, and summary) plus executable examples, exercises, and solutions, rendered via **Zensical**.

---

## Start Here

| Goal | Document |
| --- | --- |
| Explore the knowledge base structure and environment tags | [Knowledge Base Overview](learning/README.md) |
| Check topics, prerequisites, and outcomes for all 32 chapters | [Curriculum Matrix](learning/CURRICULUM.md) |
| Pick a role-based study track or the intensive 17-day schedule | [Learning Roadmap](learning/ROADMAP.md) |
| Run your first SQL and PySpark queries (locally or in Databricks) | [Tutorial 01: Getting Started](practice/01-getting-started/README.md) |
| Open self-contained practice notebooks in Databricks | [Databricks Practice Notebooks](practice/01-getting-started/notebooks/README.md) |
| Set up VS Code live sync & Databricks Connect without manual uploads | [Local & Databricks Workflow](learning/LOCAL-VS-DATABRICKS-WORKFLOW.md) |
| Look up daily Databricks CLI & bundle commands | [Databricks CLI Cheat Sheet](learning/CLI-CHEATSHEET.md) |
| Look up over 650 platform, Spark, and lakehouse terms | [Technical Glossary](learning/GLOSSARY.md) |
| Understand the Git milestone and chapter-tagging workflow | [Chapter Tagging Strategy](README.tag-strategy.md) |
| Track personal study progress and evidence | [Study Progress Tracker](learning/PROGRESS.md) |

---

## Curriculum Architecture (32 Chapters · 7 Phases)

```mermaid
flowchart LR
    P1["Phase I\nFoundations\n(Ch 01–06)"] --> P2["Phase II\nSpark & SQL\n(Ch 07–10)"]
    P2 --> P3["Phase III\nArchitecture & Storage\n(Ch 11–15)"]
    P3 --> P4["Phase IV\nPipelines & Streaming\n(Ch 16–21)"]
    P4 --> P5["Phase V\nProduction Lakeflow\n(Ch 22–25)"]
    P5 --> P6["Phase VI\nEnterprise & DevOps\n(Ch 26–30)"]
    P6 --> P7["Phase VII\nAnalytics, ML & AI\n(Ch 31–32)"]
```

Chapters are added under `learning/` as they move from **Planned** → **In progress** → **Completed** (tagged). See
[CURRICULUM.md](learning/CURRICULUM.md) for the full syllabus and [ROADMAP.md](learning/ROADMAP.md#study-schedule) for
the intensive day-by-day study plan.

| Phase | Focus | Chapters |
| --- | --- | --- |
| **I — Foundations** | Data lifecycle, Azure cloud, Databricks architecture, compute, notebooks, Python | [01 Data Engineering Foundations](learning/01-data-engineering-foundations/README.md) · `02` Azure Cloud Foundations · `03` Azure Databricks Platform · `04` Databricks Compute · `05` Notebooks and Development · `06` Python for Data Engineering |
| **II — Spark and SQL** | Distributed execution, DataFrames, Spark SQL, Catalyst, Tungsten, AQE, skew | `07` Apache Spark Fundamentals · `08` PySpark DataFrame API · `09` SQL and Spark SQL · `10` Advanced Spark Processing |
| **III — Architecture and Storage** | Dimensional modelling, Medallion lakehouse, Delta Lake internals, Unity Catalog, ADLS Gen2 | `11` Data Modelling · `12` Data Lakehouse Architecture · `13` Delta Lake · `14` Unity Catalog · `15` Cloud Storage and Connectivity |
| **IV — Pipelines and Processing** | Auto Loader, Bronze/Silver/Gold contracts, CDC/`MERGE`, Structured Streaming | `16` Data Ingestion · `17` Bronze Layer · `18` Silver Layer · `19` Gold Layer · `20` Incremental Data Processing · `21` Streaming Data Processing |
| **V — Production Pipelines** | Data contracts & quarantine gates, Lakeflow Declarative Pipelines & Jobs, tuning | `22` Data Quality and Reliability · `23` Lakeflow Declarative Pipelines · `24` Lakeflow Jobs and Orchestration · `25` Performance and Optimization |
| **VI — Enterprise Engineering** | RBAC/ABAC governance, PySpark testing, Terraform IaC, bundles CI/CD, observability | `26` Governance and Security · `27` Data Engineering Testing · `28` Infrastructure as Code · `29` CI/CD and Deployment · `30` Production Engineering |
| **VII — Analytics, ML and AI** | SQL Warehouses, AI/BI Dashboards, Genie, Feature Engineering, MLflow, Mosaic AI / RAG | `31` Databricks SQL and Analytics · `32` Machine Learning and AI |

---

## Repository Structure

| Path | Purpose |
| --- | --- |
| [`learning/`](learning/README.md) | Core knowledge base: root reference guides (`CURRICULUM.md`, `ROADMAP.md`, `GLOSSARY.md`, `CLI-CHEATSHEET.md`, `LOCAL-VS-DATABRICKS-WORKFLOW.md`) and active chapter folders |
| [`practice/01-getting-started/`](practice/01-getting-started/README.md) | Step-by-step onboarding tutorials for local SQL (DuckDB), local PySpark (WSL2), and self-contained [Databricks notebooks](practice/01-getting-started/notebooks/README.md) |
| [`practice/lab/`](practice/lab/README.md) | Shared deterministic payment fixture (`fixture.py`), DuckDB/Spark SQL runner, solutions, and `pytest` test suite |
| [`curriculum.json`](curriculum.json) | Canonical manifest of the 32 ordered chapter slugs validated by the progress and tagging scripts |
| [`scripts/`](scripts/) & [`tests/`](tests/) | PowerShell automation (`Get-LearningProgress.ps1`, `Complete-Chapter.ps1`) and integration tests for chapter milestone tags |
| [`databricks.yml`](databricks.yml) | Declarative Automation Bundle configuration for VS Code live sync and workspace deployment |
| [`zensical.toml`](zensical.toml) | Configuration for the local and static **Brick by Brick** documentation site |
| [`README.tag-strategy.md`](README.tag-strategy.md) | Specification of the Git branching, progress-reporting, and immutable chapter-tagging workflow |

---

## Getting Started

### 1. Browse the Documentation Locally (Zensical)

```powershell
# Clone the repository
git clone https://github.com/CagriCatik/databricks-brick-by-brick.git
cd databricks-brick-by-brick

# Create a virtual environment and install Zensical
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # Windows PowerShell (use `source .venv/bin/activate` on Linux/macOS)
pip install -r requirements.txt

# Launch the live documentation server at http://localhost:8000
zensical serve
```

To build a clean static site into `./site`:

```bash
zensical build --clean
```

### 2. Run the Practice Labs (Local or Databricks)

Every practical exercise states its [execution environment](learning/README.md#execution-environments) (`LOCAL_PYTHON`,
`LOCAL_SQL`, `LOCAL_SPARK`, or `DATABRICKS_WORKSPACE`):

- **Local SQL (DuckDB — Windows, macOS, or Linux):**

  ```bash
  uv sync --project practice/lab
  uv run --project practice/lab python -m practice.lab.sql_runner --interactive
  ```

- **Local PySpark 4.x (Linux, macOS, or WSL2 on Windows):**

  ```bash
  wsl   # on Windows, switch from PowerShell into Ubuntu WSL2 first
  export UV_PROJECT_ENVIRONMENT="$HOME/.venvs/practice"
  export SPARK_LOCAL_IP=127.0.0.1
  uv sync --project practice/lab --extra spark
  uv run --no-sync --project practice/lab python -i -m practice.lab.spark_session
  ```

- **Azure Databricks or Databricks Free Edition:**
  Sync live from VS Code with `databricks bundle sync --watch --target dev` (see
  [Local & Databricks Workflow](learning/LOCAL-VS-DATABRICKS-WORKFLOW.md)) or import the self-contained notebooks from
  [`practice/01-getting-started/notebooks/`](practice/01-getting-started/notebooks/README.md).

### 3. Check Curriculum Progress and Seal Completed Chapters

Requires Git and PowerShell 7+ (`pwsh`):

```powershell
# View live chapter status (Planned / In progress / Completed)
pwsh -NoProfile -ExecutionPolicy Bypass -File ./scripts/Get-LearningProgress.ps1

# Run the tag-workflow integration tests (uses a temporary repo; never touches origin)
pwsh -NoProfile -ExecutionPolicy Bypass -File ./tests/Test-LearningTags.ps1

# Seal a finished, pushed chapter on main with an annotated milestone tag
pwsh -NoProfile -ExecutionPolicy Bypass -File ./scripts/Complete-Chapter.ps1 -Chapter 1 -WhatIf
```


## Learning planning and progress

- [Learning Roadmap project](https://github.com/users/CagriCatik/projects/4) — 32 chapter issues on the board.
- [Milestones](https://github.com/CagriCatik/databricks-brick-by-brick/milestones) — eight learning phases.
- [Chapter-based tags and GitHub synchronization](README.tag-strategy.md) — workflow, configuration, commands, and tests.
- [Curriculum](curriculum.json) — canonical chapter definitions; [GitHub mapping](github-learning.json) — actual issue and milestone numbers.

Never close a chapter issue or move it to Done as a substitute for its verified completion tag.
