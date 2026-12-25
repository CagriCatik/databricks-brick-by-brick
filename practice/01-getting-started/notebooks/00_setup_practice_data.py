# Databricks notebook source
# MAGIC %md
# MAGIC # 00 — Setup Practice Data (Reusable Bootstrap)
# MAGIC
# MAGIC This helper notebook loads the deterministic payment fixture into your current Databricks session:
# MAGIC
# MAGIC - **Temporary SQL views:** `payments`, `accounts`, `customer_history`, `ledger`, `classified`, `accepted`
# MAGIC - **PySpark DataFrames:** `payments`, `accounts`, `customer_history`, `ledger`, `classified`, `accepted`
# MAGIC - **PySpark imports:** `F` (`pyspark.sql.functions`) and `Window` (`pyspark.sql.Window`)
# MAGIC
# MAGIC Run it directly to verify your workspace, or call it at the top of any scratch notebook in the same folder:
# MAGIC
# MAGIC ```
# MAGIC %run ./00_setup_practice_data
# MAGIC ```

# COMMAND ----------

from pathlib import Path
import sys
from pyspark.sql import SparkSession, Window, functions as F

if "spark" not in globals():
    spark = SparkSession.builder.master("local[2]").appName("Practice lab").getOrCreate()

# Resolve repository root automatically when synced via Databricks Asset Bundles,
# Databricks Git Folders, Databricks Connect, or local checkout.
for _candidate in (Path.cwd(), *Path.cwd().parents):
    if (_candidate / "practice" / "lab" / "fixture.py").exists():
        if str(_candidate) not in sys.path:
            sys.path.insert(0, str(_candidate))
        break

try:
    from practice.lab.fixture import (
        ACCOUNT_SCHEMA,
        ACCOUNTS,
        CUSTOMER_HISTORY,
        LEDGER,
        PAYMENT_SCHEMA,
        PAYMENTS,
    )
    _fixture_source = "practice.lab.fixture (Single Source of Truth)"
except ImportError:
    # Standalone fallback when this single .py file is uploaded without the repo tree
    PAYMENTS = [
        (1, "T1", "A", "EUR", 100, "2026-12-01"),
        (2, "T2", "A", "EUR", -40, "2026-12-01"),
        (3, "T3", "B", "USD", 200, "2026-12-02"),
        (4, "T4", "B", "USD", None, "2026-12-02"),
        (5, "T5", "C", "EUR", 70, "2026-12-02"),
        (6, "T1", "A", "EUR", 100, "2026-12-01"),
        (7, "T6", "A", "EUR", 300, "2026-12-03"),
        (8, "T7", "D", "CHF", -20, "2026-12-03"),
    ]
    ACCOUNTS = [
        ("A", "C01", "Retail"),
        ("B", "C02", "Corporate"),
        ("D", "C03", "Retail"),
        ("E", "C04", "Corporate"),
    ]
    CUSTOMER_HISTORY = [
        ("C01", "Retail", "2026-01-01", "2026-12-02"),
        ("C01", "Premium", "2026-12-02", "9999-12-31"),
    ]
    LEDGER = [("CHF", -20), ("EUR", 360), ("USD", 201), ("GBP", 10)]
    PAYMENT_SCHEMA = (
        "row_id LONG, tx_id STRING, account_id STRING, "
        "currency STRING, amount_cents LONG, booking_date STRING"
    )
    ACCOUNT_SCHEMA = "account_id STRING, customer_id STRING, segment STRING"
    _fixture_source = "embedded standalone fallback"

CUSTOMER_HISTORY_SCHEMA = (
    "customer_id STRING, segment STRING, valid_from STRING, valid_to STRING"
)
LEDGER_SCHEMA = "currency STRING, net_cents LONG"

for _rows, _schema, _name in (
    (PAYMENTS, PAYMENT_SCHEMA, "payments"),
    (ACCOUNTS, ACCOUNT_SCHEMA, "accounts"),
    (CUSTOMER_HISTORY, CUSTOMER_HISTORY_SCHEMA, "customer_history"),
    (LEDGER, LEDGER_SCHEMA, "ledger"),
):
    spark.createDataFrame(_rows, _schema).createOrReplaceTempView(_name)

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

spark.sql("""
    CREATE OR REPLACE TEMP VIEW accepted AS
    SELECT * FROM classified WHERE disposition = 'ACCEPTED'
""")

payments = spark.table("payments")
accounts = spark.table("accounts")
customer_history = spark.table("customer_history")
ledger = spark.table("ledger")
classified = spark.table("classified")
accepted = spark.table("accepted")

print(f"Fixture source: {_fixture_source}")
print(
    "Ready: spark, payments, accounts, customer_history, ledger, "
    "classified, accepted, F, Window"
)
