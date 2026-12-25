# Databricks notebook source
# MAGIC %md
# MAGIC # 03 — Understand the Data (Databricks Notebook)
# MAGIC
# MAGIC **Goal:** Predict the outcome of every payment before you query it.
# MAGIC **Environment:** `DATABRICKS_WORKSPACE` (Serverless, Classic compute, or Databricks Free Edition)
# MAGIC
# MAGIC The data describes a small payment system. All values are synthetic and deterministic. Amounts are whole cents
# MAGIC (`LONG`), so floating-point rounding errors cannot occur.

# COMMAND ----------

from pyspark.sql import SparkSession

if "spark" not in globals():
    spark = SparkSession.builder.master("local[2]").appName("Understand the Data").getOrCreate()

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

print("Practice views loaded: payments, accounts, customer_history, ledger, classified, accepted")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 1: Read the payments
# MAGIC
# MAGIC `row_id` identifies a **delivered row**. `tx_id` identifies the **business transaction**. Upstream systems can
# MAGIC deliver the same transaction twice, which is why both columns exist.
# MAGIC
# MAGIC Run the query below and look for **three problems** before moving to Step 2.

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM payments ORDER BY row_id;

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 2: Read the accounts

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM accounts ORDER BY account_id;

# COMMAND ----------

# MAGIC %md
# MAGIC ### The three problems, plus one special case
# MAGIC
# MAGIC | Row | Problem |
# MAGIC | --- | --- |
# MAGIC | 4 | `T4` has no amount (`NULL`) |
# MAGIC | 5 | `T5` refers to account `C`, which does not exist in `accounts` |
# MAGIC | 6 | `T1` was delivered a second time |
# MAGIC
# MAGIC **Special case:** Account `E` exists in `accounts` with zero payments. That is not an error, but an `INNER JOIN`
# MAGIC drops `E` silently.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 3: Classify each row
# MAGIC
# MAGIC The `classified` view assigns every payment row one deterministic disposition in priority order:
# MAGIC
# MAGIC 1. `amount_cents IS NULL` → `AMOUNT`
# MAGIC 1. `account_id` missing in `accounts` → `UNKNOWN_ACCOUNT`
# MAGIC 1. Valid row, `rn > 1` for the same `tx_id` (ordered by valid-first, then lowest `row_id`) → `DUPLICATE`
# MAGIC 1. Otherwise → `ACCEPTED`
# MAGIC
# MAGIC Write down your predicted disposition for rows 1–8, then run the cell below to verify:

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT row_id, tx_id, disposition
# MAGIC FROM classified
# MAGIC ORDER BY row_id;

# COMMAND ----------

# MAGIC %md
# MAGIC The `accepted` view filters `classified` down to the five `ACCEPTED` rows used by most downstream exercises:

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT row_id, tx_id, account_id, currency, amount_cents, booking_date
# MAGIC FROM accepted
# MAGIC ORDER BY row_id;

# COMMAND ----------

# MAGIC %md
# MAGIC ## Step 4: Look at the other tables
# MAGIC
# MAGIC ### `customer_history` (SCD Type 2)
# MAGIC
# MAGIC Customer `C01` changed from `Retail` to `Premium` on `2026-12-02`. Note that `valid_to` is **exclusive**
# MAGIC (`valid_from <= booking_date AND booking_date < valid_to`), so on 2 December `C01` is already `Premium`.

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM customer_history ORDER BY valid_from;

# COMMAND ----------

# MAGIC %md
# MAGIC ### `ledger` (Independent settlement totals)
# MAGIC
# MAGIC The ledger comes from an independent system and contains two deliberate discrepancies against `accepted` that you
# MAGIC will reconcile in Tutorial 02:

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM ledger ORDER BY currency;

# COMMAND ----------

# MAGIC %md
# MAGIC ## Common Mistake: Never Sum Across Currencies
# MAGIC
# MAGIC `SUM(amount_cents)` across all rows mixes `EUR`, `USD`, and `CHF` into a meaningless number. Always group by
# MAGIC `currency` (or filter to a single currency first):

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT currency, SUM(amount_cents) AS accepted_net_cents
# MAGIC FROM accepted
# MAGIC GROUP BY currency
# MAGIC ORDER BY currency;

# COMMAND ----------

# MAGIC %md
# MAGIC ## Check Yourself
# MAGIC
# MAGIC 1. Why does `row_id` exist although there is already a `tx_id`?
# MAGIC 1. Why is row 6 marked `DUPLICATE` rather than row 1?
# MAGIC 1. Which currency exists in `ledger` that has zero rows in `payments`?
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **Answers:**
# MAGIC
# MAGIC 1. `tx_id` can arrive multiple times; only `row_id` uniquely identifies each physical delivery.
# MAGIC 1. The window rule orders valid deliveries by `row_id ASC` and keeps `rn = 1` (`row_id = 1`), making deduplication
# MAGIC    deterministic on every run.
# MAGIC 1. `GBP` (`10` cents in `ledger`, absent from `payments`).
