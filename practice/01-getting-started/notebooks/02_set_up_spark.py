# Databricks notebook source
# MAGIC %md
# MAGIC # 02 — Set Up Spark (Databricks Notebook)
# MAGIC
# MAGIC **Goal:** Use the preconfigured Databricks `SparkSession` with all practice DataFrames and SQL views ready.
# MAGIC **Environment:** `DATABRICKS_WORKSPACE` (Serverless, Classic compute, or Databricks Free Edition)
# MAGIC
# MAGIC In Databricks, Java and PySpark are already preinstalled and an active `SparkSession` is injected automatically as
# MAGIC `spark` — never call `spark.stop()` inside a Databricks notebook.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1: Load the practice DataFrames and views
# MAGIC
# MAGIC Run the cell below to create the exact same objects that `python -i -m practice.lab.spark_session` provides locally:
# MAGIC
# MAGIC | Name | Content |
# MAGIC | --- | --- |
# MAGIC | `spark` | The active Databricks `SparkSession` |
# MAGIC | `payments`, `accounts`, `customer_history`, `ledger` | Source tables as DataFrames (and temp views) |
# MAGIC | `classified`, `accepted` | Checked payments as DataFrames (and temp views) |
# MAGIC | `F`, `Window` | `pyspark.sql.functions` and `pyspark.sql.Window` |

# COMMAND ----------

from pyspark.sql import SparkSession, Window, functions as F

if "spark" not in globals():
    spark = SparkSession.builder.master("local[2]").appName("Practice Spark").getOrCreate()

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

payments = spark.table("payments")
accounts = spark.table("accounts")
customer_history = spark.table("customer_history")
ledger = spark.table("ledger")
classified = spark.table("classified")
accepted = spark.table("accepted")

print(f"Spark version: {spark.version}")
print("Ready: spark, payments, accounts, customer_history, ledger, classified, accepted, F, Window")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2: Test the DataFrame API
# MAGIC
# MAGIC `.show()` prints the ASCII table shown in the Markdown tutorials:

# COMMAND ----------

result_df = (
    payments
    .select("tx_id", "currency", "amount_cents")
    .where(F.col("account_id") == "A")
    .orderBy("row_id")
)
result_df.show()

# COMMAND ----------

# MAGIC %md
# MAGIC In Databricks notebooks, you can also pass any DataFrame to `display(...)` for sorting, filtering, and charts:

# COMMAND ----------

if "display" in globals():
    display(result_df)
else:
    result_df.show()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3: Combine PySpark and Spark SQL
# MAGIC
# MAGIC Because all DataFrames are also registered as temporary views, you can query them seamlessly via `spark.sql(...)` or
# MAGIC `%sql` cells:

# COMMAND ----------

spark.sql("SELECT disposition, COUNT(*) AS row_count FROM classified GROUP BY disposition ORDER BY disposition").show()

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT COUNT(*) AS total_payments FROM payments;

# COMMAND ----------

# MAGIC %md
# MAGIC ## Serverless vs Classic Compute Differences
# MAGIC
# MAGIC - **DataFrame API and Spark SQL** (Tutorials 01–03) behave identically on Serverless and Classic compute.
# MAGIC - **Low-level RDD methods (`df.rdd`)**, certain mutable Spark settings, and the classic Spark UI are restricted on
# MAGIC   Serverless compute (Spark Connect). Use a Classic single-node cluster if a Tutorial 04 lab specifically asks for
# MAGIC   RDDs or stage/partition internals.
# MAGIC - **Tip for new notebooks:** If you stored this folder in Databricks, run `%run ./00_setup_practice_data` in Cell 1
# MAGIC   of any new scratch notebook to preload all six DataFrames and views.
# MAGIC
# MAGIC Next: open `03_understand_the_data`.
