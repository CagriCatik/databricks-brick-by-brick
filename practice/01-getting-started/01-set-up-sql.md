# 01 — Set Up SQL

**Goal:** Run your first query against the practice data. **Environment:** `LOCAL_SQL` or `DATABRICKS_WORKSPACE`

DuckDB is a small analytical database that runs inside a Python process. You need no server and no account.

## Step 1: Install the environment

In the repository root:

```bash
uv sync --project practice/lab
```

`uv` reads [`pyproject.toml`](../lab/pyproject.toml) and creates a virtual environment in `practice/lab/.venv`. Git
ignores this folder.

## Step 2: Run one query

```bash
uv run --project practice/lab python -m practice.lab.sql_runner --sql "SELECT COUNT(*) AS n FROM payments"
```

The result is `8`. Every start loads a fresh copy of the data, so you cannot break anything.

## Step 3: Open the console

```bash
uv run --project practice/lab python -m practice.lab.sql_runner --interactive
```

Type a query and finish it with a semicolon. `exit` closes the console.

```sql
SELECT tx_id, currency, amount_cents
FROM payments
WHERE account_id = 'A'
ORDER BY row_id;
```

Output:

```text
tx_id | currency | amount_cents
------+----------+-------------
T1    | EUR      | 100
T2    | EUR      | -40
T1    | EUR      | 100
T6    | EUR      | 300
```

The console draws the table with borders. The tutorials show the same rows as plain text.

## Step 4: Know the useful options

| Option | Purpose |
| --- | --- |
| `--list` | Show all prepared queries and exercises |
| `--query rank.sql` | Run a file from `practice/02-sql/examples/` |
| `--explain` | Also show the execution plan |
| `--all` | Run all solutions and compare them with the expected results |

`--all` reveals the solutions. Use it as a final check, not at the start.

## Alternative: Databricks Notebook

If you prefer working directly in **Azure Databricks** or **Databricks Free Edition** (Serverless or Classic compute),
open [`notebooks/01_set_up_sql.py`](notebooks/01_set_up_sql.py) (see [`notebooks/README.md`](notebooks/README.md) for
Git folder vs single-file import):

1. Run the first Python setup cell once. It builds `payments`, `accounts`, `customer_history`, `ledger`, `classified`,
   and `accepted` in memory as session-scoped temporary views (`CREATE OR REPLACE TEMP VIEW`) — no catalog permissions
   or external files are required.
1. Run any SQL statement in a `%sql` cell (for example `SELECT COUNT(*) AS n FROM payments;`).
1. Use `EXPLAIN FORMATTED SELECT ...` in a `%sql` cell whenever a tutorial asks for `--explain`.
1. For your own scratch notebooks in the same folder, run `%run ./00_setup_practice_data` in Cell 1 to preload all
   practice views.

## If Something Goes Wrong

| Message | Cause | Fix |
| --- | --- | --- |
| `No module named 'practice'` | You are not in the repository root | Change to the root and repeat the command |
| `DuckDB is unavailable` | The environment is not active | Start the command with `uv run --project practice/lab` |
| Nothing happens after Enter | The statement is not finished | Type `;` and press Enter |

Next: [Set up Spark](02-set-up-spark.md)
