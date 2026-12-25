# Tutorial 01: Getting Started

## Overview

This tutorial prepares your computer and introduces the data that all local tutorials use. At the end you can run a SQL
query and a Spark query, and you know every row of the practice data by heart. That matters: when you know the correct
answer, you notice immediately when a query is wrong.

## Learning Objectives

1. Start the local SQL console and the local Spark session.
1. Explain the four source tables and the errors that were placed in them on purpose.
1. Explain why some rows are accepted and others are not.

## Prerequisites

Choose **one** of two ways to run this tutorial (or set up both):

- **Local setup:**
  - A clone of this repository. All commands start in the **repository root** unless a step says otherwise.
  - [uv](https://docs.astral.sh/uv/), which installs Python packages for the tutorials.
  - For Spark: Linux, macOS or WSL with Java 17 or 21.
- **Databricks Notebook setup (Azure Databricks or Databricks Free Edition):**
  - Import [`notebooks/`](notebooks/README.md) via `databricks bundle sync --watch`, a Databricks Git folder, or upload
    the `.py` notebooks directly. Every notebook registers temporary views (`CREATE OR REPLACE TEMP VIEW`), so no Unity
    Catalog permissions or local tools are required.
  - Working locally **and** on Databricks? Read
    [Local-to-Databricks Development & Sync Best Practices](../../learning/LOCAL-VS-DATABRICKS-WORKFLOW.md) to avoid
    manual uploads and Git commit ping-pong.

## Contents

| Step | Document | Databricks Notebook | Result |
| --- | --- | --- | --- |
| 00 | [Notebook guide](notebooks/README.md) | [`00_setup_practice_data.py`](notebooks/00_setup_practice_data.py) | Reusable `%run` bootstrap for Databricks scratch notebooks |
| 01 | [Set up SQL](01-set-up-sql.md) | [`01_set_up_sql.py`](notebooks/01_set_up_sql.py) | A working SQL environment (local DuckDB or Databricks `%sql`) |
| 02 | [Set up Spark](02-set-up-spark.md) | [`02_set_up_spark.py`](notebooks/02_set_up_spark.py) | A working Spark session with all six practice DataFrames |
| 03 | [Understand the data](03-understand-the-data.md) | [`03_understand_the_data.py`](notebooks/03_understand_the_data.py) | You can explain the outcome of all eight payments |

## Related Chapters

- [Chapter 05: Notebooks and Development](../../learning/05-notebooks-and-development/README.md)
- [Chapter 07: Apache Spark Fundamentals](../../learning/07-apache-spark-fundamentals/README.md)

Next: [Tutorial 02: SQL](../02-sql/README.md)
