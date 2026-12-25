# Databricks Notebooks — Tutorial 01: Getting Started

These notebooks let you complete **Tutorial 01** directly in **Azure Databricks** or **Databricks Free Edition**
(Serverless or Classic compute) without installing DuckDB, WSL, Java, or `uv` locally.

Every notebook is **self-contained**: it builds the deterministic practice data in memory and registers session-scoped
temporary views (`CREATE OR REPLACE TEMP VIEW`). You do not need Unity Catalog schema permissions, cloud storage, or a
`sys.path` package setup.

## Files

| Notebook | Matches Lesson | Purpose |
| --- | --- | --- |
| [`00_setup_practice_data.py`](00_setup_practice_data.py) | Shared helper | Reusable bootstrap (`%run ./00_setup_practice_data`) for your own scratch notebooks |
| [`01_set_up_sql.py`](01_set_up_sql.py) | [01 — Set Up SQL](../01-set-up-sql.md) | Run `%sql` queries and `EXPLAIN FORMATTED` against the practice views |
| [`02_set_up_spark.py`](02_set_up_spark.py) | [02 — Set Up Spark](../02-set-up-spark.md) | Query the preloaded PySpark DataFrames (`payments`, `accounts`, `classified`, `accepted`) |
| [`03_understand_the_data.py`](03_understand_the_data.py) | [03 — Understand the Data](../03-understand-the-data.md) | Interactive walkthrough of all four tables, the three data errors, and classification rules |

## How to Open in Databricks

Choose whichever workflow fits your workspace (see
[Local-to-Databricks Development & Sync Best Practices](../../../learning/LOCAL-VS-DATABRICKS-WORKFLOW.md) for the full
engineering comparison):

1. **Live VS Code Sync via Declarative Automation Bundles (best for active editing):**
   Run `databricks bundle sync --watch --target dev` from the repository root (or use the VS Code Databricks extension).
   Changes saved locally mirror automatically to `/Workspace/Users/<you>/.bundle/brick-by-brick/dev/files/...` without
   requiring Git commits.
1. **Databricks Git Folders (best for clean milestone checkouts):**
   In your workspace sidebar, select **Workspace** → **Users** → your user → **Create** → **Git folder**, paste your
   repository URL, and open `practice/01-getting-started/notebooks/`.
1. **Direct file import (works even for a single notebook in Free Edition):**
   In **Workspace**, click **Import**, select **File**, and upload any `.py` file from this folder. Databricks
   recognises `# Databricks notebook source` automatically and renders Markdown, Python, and `%sql` cells.

## Compute Notes

- **Serverless Notebook compute** works out of the box for all three notebooks here and for almost all SQL and DataFrame
  exercises in Tutorials 02 and 03.
- Later deep-dive Spark lessons (Tutorial 04) that inspect RDD partitions, low-level Spark settings, or the classic
  Spark UI require a **Classic** cluster instead of Serverless compute.
- Temporary views live only inside the active notebook session. Re-run the top setup cell whenever you reconnect or want
  a fresh copy of the data.
