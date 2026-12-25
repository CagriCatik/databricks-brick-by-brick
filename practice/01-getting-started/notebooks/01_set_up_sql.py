# Databricks notebook source
# MAGIC %md
# MAGIC # 01 — Set Up SQL (Databricks Notebook)
# MAGIC
# MAGIC **Goal:** Run your first SQL queries against the practice data in a Databricks notebook.
# MAGIC **Environment:** `DATABRICKS_WORKSPACE` (Serverless, Classic compute, or Databricks Free Edition)
# MAGIC
# MAGIC Locally, Lesson 01 uses DuckDB. In Databricks, `%sql` cells execute Spark SQL directly against temporary views in
# MAGIC your notebook session — no database installation, Unity Catalog permissions, or storage mounts are needed.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1: Load the practice views
# MAGIC
# MAGIC Run the setup cell below. Every run recreates fresh session-scoped temporary views (`payments`, `accounts`,
# MAGIC `customer_history`, `ledger`, `classified`, and `accepted`), so you cannot break anything.

# COMMAND ----------

from pyspark.sql import SparkSession

if "spark" not in globals():
    spark = SparkSession.builder.master("local[2]").appName("Practice SQL").getOrCreate()

_PAYMENTS = [
    (1, "T1", "A", "EUR", 100, "2026-12-01"),
    (2, "T2", "A", "EUR", -40, "2026-12-01"),
    (3, "T3", "B", "USD", 200, "2026-12-02"),
    (4, "T4", "B", "USD", None, "2026-12-02"),
    (5, "T5", "C", "EUR", 70, "2026-12-02"),
    (6, "T1", "A", "EUR", 100, "2026-12-01"),
    (7, "T6", "A", "EUR", 300, "2026-12-03"),
    (8, "T7", "D", "CHF", -20, "2026-12-03"),
]
_ACCOUNTS = [
    ("A", "C01", "Retail"),
    ("B", "C02", "Corporate"),
    ("D", "C03", "Retail"),
    ("E", "C04", "Corporate"),
]
_CUSTOMER_HISTORY = [
    ("C01", "Retail", "2026-01-01", "2026-12-02"),
    ("C01", "Premium", "2026-12-02", "9999-12-31"),
]
_LEDGER = [("CHF", -20), ("EUR", 360), ("USD", 201), ("GBP", 10)]

spark.createDataFrame(
    _PAYMENTS,
    "row_id LONG, tx_id STRING, account_id STRING, currency STRING, amount_cents LONG, booking_date STRING",
).createOrReplaceTempView("payments")
spark.createDataFrame(
    _ACCOUNTS, "account_id STRING, customer_id STRING, segment STRING"
).createOrReplaceTempView("accounts")
spark.createDataFrame(
    _CUSTOMER_HISTORY,
    "customer_id STRING, segment STRING, valid_from STRING, valid_to STRING",
).createOrReplaceTempView("customer_history")
spark.createDataFrame(_LEDGER, "currency STRING, net_cents LONG").createOrReplaceTempView("ledger")

spark.sql("""
    CREATE OR REPLACE TEMP VIEW classified AS
    WITH v AS (
        SELECT
            p.*,
            CASE
                WHEN p.amount_cents IS NULL THEN 'AMOUNT'
                WHEN a.account_id IS NULL THEN 'UNKNOWN_ACCOUNT'
            END AS err
        FROM payments p
        LEFT JOIN accounts a ON p.account_id = a.account_id
    ),
    ranked AS (
        SELECT
            v.*,
            ROW_NUMBER() OVER (
                PARTITION BY tx_id
                ORDER BY CASE WHEN err IS NULL THEN 0 ELSE 1 END, row_id
            ) AS rn
        FROM v
    )
    SELECT
        *,
        CASE
            WHEN err IS NOT NULL THEN err
            WHEN rn > 1 THEN 'DUPLICATE'
            ELSE 'ACCEPTED'
        END AS disposition
    FROM ranked
""")
spark.sql("CREATE OR REPLACE TEMP VIEW accepted AS SELECT * FROM classified WHERE disposition = 'ACCEPTED'")

print("Temporary SQL views ready: payments, accounts, customer_history, ledger, classified, accepted")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2: Run one query
# MAGIC
# MAGIC The expected count is `8`.

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT COUNT(*) AS n FROM payments;

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3: Filter and sort rows
# MAGIC
# MAGIC `%sql` cells render an interactive Databricks results table. Expected rows for `account_id = 'A'`:
# MAGIC
# MAGIC | tx_id | currency | amount_cents |
# MAGIC | --- | --- | --- |
# MAGIC | T1 | EUR | 100 |
# MAGIC | T2 | EUR | -40 |
# MAGIC | T1 | EUR | 100 |
# MAGIC | T6 | EUR | 300 |

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT tx_id, currency, amount_cents
# MAGIC FROM payments
# MAGIC WHERE account_id = 'A'
# MAGIC ORDER BY row_id;

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 4: Useful notebook equivalents to `sql_runner` options
# MAGIC
# MAGIC | Local `sql_runner` option | Databricks notebook equivalent |
# MAGIC | --- | --- |
# MAGIC | `--interactive` | Add a new `%sql` cell and press **Shift+Enter** |
# MAGIC | `--explain` | Prefix your query with `EXPLAIN FORMATTED` |
# MAGIC | `--max-rows 20` | Add `LIMIT 20` (or use `spark.sql("...").show(20)`) |
# MAGIC | `--format json` | Run `print(spark.sql("...").toJSON().collect())` in a Python cell |

# COMMAND ----------

# MAGIC %sql
# MAGIC EXPLAIN FORMATTED
# MAGIC SELECT tx_id, currency, amount_cents
# MAGIC FROM payments
# MAGIC WHERE account_id = 'A'
# MAGIC ORDER BY row_id;

# COMMAND ----------

# MAGIC %md
# MAGIC You can also run SQL from a Python cell whenever you want plain-text console output matching the Markdown tutorials:

# COMMAND ----------

spark.sql("""
    SELECT tx_id, currency, amount_cents
    FROM payments
    WHERE account_id = 'A'
    ORDER BY row_id
""").show()

# COMMAND ----------

# MAGIC %md
# MAGIC Next: open `02_set_up_spark` or jump directly to `03_understand_the_data`.
