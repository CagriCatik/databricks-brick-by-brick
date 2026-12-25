# Lab Tools

This folder contains the code behind the tutorials: the practice data, the SQL runner, the Spark session, the solutions and the
tests. You do not need to read it to follow the lessons.

| File | Purpose |
| --- | --- |
| [`fixture.py`](fixture.py) | Practice data |
| [`sql_runner.py`](sql_runner.py) | SQL console and checks |
| [`spark_session.py`](spark_session.py) | Interactive Spark session |
| [`sql_solutions.py`](sql_solutions.py), [`dataframe_solutions.py`](dataframe_solutions.py) | Solutions with expected results |
| `spark_labs/` | Labs `L01`–`L15` for Tutorial 04 |
| `engines/`, `tests/` | Database connections and tests |

## SQL Runner

The runner executes SQL against the practice data, with DuckDB by default and optionally with Spark. To learn SQL, use the
[SQL tutorial](../02-sql/README.md). This section only describes the tool.

Run all commands in the repository root.

### Commands

| Goal | Command after `uv run --project practice/lab python -m practice.lab.sql_runner` |
| --- | --- |
| Open a console | `--interactive` |
| Run one statement | `--sql "SELECT * FROM payments"` |
| Run a file from `practice/02-sql/examples/` | `--query rank.sql` |
| List files and exercises | `--list` |
| Check all solutions | `--all` |

### Options

| Option | Effect |
| --- | --- |
| `--explain` | Also show the execution plan |
| `--format json` | Print JSON instead of a table |
| `--max-rows 20` | Limit the displayed rows |
| `--engine spark` | Use Spark instead of DuckDB |
| `--compare` | Run with both engines and compare the rows |
| `--config FILE` | Use other settings than [`config.yaml`](config.yaml) |

`--engine spark` and `--compare` need the environment from
[Set up Spark](../01-getting-started/02-set-up-spark.md). `--compare` also compares the order, so use `ORDER BY`.

### Data

Every start loads a fresh copy of [`fixture.py`](fixture.py): `payments`, `accounts`, `customer_history` and
`ledger`, plus the views `classified` and `accepted`.

Two files are skipped with DuckDB: `q107.sql` uses the date syntax of Spark, and `controls.sql` needs a view that only the Spark
labs create.

### Tests

```bash
uv run --project practice/lab python -m pytest practice/lab/tests
```

### Limits

DuckDB and local Spark do not provide Delta Lake or Unity Catalog, and their plans say nothing about the speed of a cluster.
