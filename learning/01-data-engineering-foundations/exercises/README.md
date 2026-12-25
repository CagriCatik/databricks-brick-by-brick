# Exercises — Chapter 01: Data Engineering Foundations

These nine progressive exercises test your ability to apply foundational data engineering principles — architecture selection, Medallion grain design, Data Contracts, Lineage analysis, Batch versus Streaming trade-offs, Data Mesh governance, and evidence hygiene — including realistic failure-oriented scenarios.

Complete each exercise independently before consulting the matching solution file in `../solutions/`.

## Exercise Sets

| Level            | Exercise File                                                | Solution File                                                             | Themes Covered                                                                                                                                             |
| ---------------- | ------------------------------------------------------------ | ------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Basic**        | [01-basic-exercises.md](01-basic-exercises.md)               | [01-basic-solutions.md](../solutions/01-basic-solutions.md)               | Medallion grain & key specification, OLTP vs OLAP & format selection, 3-tier evidence taxonomy audit                                                       |
| **Intermediate** | [02-intermediate-exercises.md](02-intermediate-exercises.md) | [02-intermediate-solutions.md](../solutions/02-intermediate-solutions.md) | Failure-oriented schema/semantic contract break & fail-closed gate, ETL vs ELT replayability, lineage gap & impact analysis                                |
| **Advanced**     | [03-advanced-exercises.md](03-advanced-exercises.md)         | [03-advanced-solutions.md](../solutions/03-advanced-solutions.md)         | Failure-oriented batch vs streaming watermark reconciliation gap, multi-domain Data Mesh on Unity Catalog, single-server vs Databricks architecture review |

## Suggested Approach

1. Run the chapter's four examples in [../examples/README.md](../examples/README.md) first so you can inspect working implementations of each pattern.
1. For coding or specification tasks, write and test your changes locally using Python 3.12 (`LOCAL_PYTHON`).
1. For architecture and troubleshooting exercises, produce explicit diagrams, grains, tables, and decision rationales before comparing against `../solutions/`.
