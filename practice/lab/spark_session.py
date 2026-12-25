"""Interactive Spark session with the practice data.

Start from the repository root: python -i -m practice.lab.spark_session
"""
from pyspark.sql import Window, functions as F

from practice.lab.engines.spark_engine import SparkEngine

engine = SparkEngine(app_name="Practice lab")
spark = engine.spark
payments = spark.table("payments")
accounts = spark.table("accounts")
customer_history = spark.table("customer_history")
ledger = spark.table("ledger")
classified = spark.table("classified")
accepted = spark.table("accepted")

if __name__ == "__main__":
    print("Ready: spark, payments, accounts, customer_history, ledger, classified, accepted, F, Window")
