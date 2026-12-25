"""Synthetic batch contract; no actual bank data or payment execution."""
from decimal import Decimal
from pyspark.sql import functions as F, Window

SCHEMA = "payment_id string, revision int, amount decimal(18,2), currency string, business_date string"
PAYMENTS = [
    ("P1", 1, "100", "EUR", "2026-01-01"),
    ("P1", 1, "100", "EUR", "2026-01-01"),  # identical replay
    ("P2", 1, "200", "EUR", "2026-01-01"),
    ("P2", 2, "210", "EUR", "2026-01-01"),  # correction
    ("P3", 1, "50", "USD", "2026-01-01"),
    ("P4", 1, "30", "EUR", "2026-01-01"),
    ("P5", 1, "40", "EUR", "2026-01-01"),
    ("P6", 1, "10", "EUR", "2026-01-01"),
    ("P6", 1, "11", "EUR", "2026-01-01"),  # conflicting revision
    ("P7", 1, "-5", "EUR", "2026-01-01"),  # invalid under demo contract
    (None, 1, "10", "EUR", "2026-01-01"),
]
SETTLEMENTS = [
    ("P1", 1, "100", "EUR", "2026-01-01"),
    ("P2", 1, "200", "EUR", "2026-01-01"),
    ("P3", 1, "50", "EUR", "2026-01-01"),
    ("P5", 1, "40", "EUR", "2026-01-01"),
    ("P9", 1, "70", "USD", "2026-01-01"),
]
def records(spark, rows):
    return spark.createDataFrame([(k,r,Decimal(a),c,d) for k,r,a,c,d in rows], SCHEMA)

def fixture(spark):
    return records(spark, PAYMENTS), records(spark, SETTLEMENTS)

def canonicalize(raw):
    """Block every known key with any invalid or conflicting revision (conservative demo policy)."""
    valid = F.coalesce(
        F.col("payment_id").isNotNull() & (F.length(F.trim("payment_id")) > 0) &
        (F.col("revision") > 0) & (F.col("amount") > 0) &
        F.col("currency").isin("EUR", "USD") &
        F.expr("try_cast(business_date AS DATE)").isNotNull(), F.lit(False)
    )
    invalid = raw.filter(~valid).withColumn("reason", F.lit("INVALID_CONTRACT"))
    distinct = raw.filter(valid).dropDuplicates()
    conflicts = (distinct.groupBy("payment_id", "revision").count()
                 .filter("count > 1").select("payment_id", "revision"))
    blocked = (invalid.select("payment_id").filter("payment_id IS NOT NULL")
               .union(conflicts.select("payment_id")).distinct())
    blocked_valid = (raw.filter(valid).join(blocked, "payment_id")
                     .withColumn("reason", F.lit("BLOCKED_KEY")))
    quarantine = invalid.unionByName(blocked_valid)
    ranked = distinct.join(blocked, "payment_id", "left_anti").withColumn(
        "rn", F.row_number().over(Window.partitionBy("payment_id").orderBy(F.desc("revision"))))
    return ranked.filter("rn = 1").drop("rn"), quarantine, blocked

def reconcile(payments, settlements):
    p, s = payments.alias("p"), settlements.alias("s")
    return p.join(s, F.col("p.payment_id") == F.col("s.payment_id"), "full").select(
        F.coalesce("p.payment_id", "s.payment_id").alias("payment_id"),
        F.col("p.amount").alias("payment_amount"),
        F.col("s.amount").alias("settlement_amount"),
        F.col("p.currency").alias("payment_currency"),
        F.col("s.currency").alias("settlement_currency"),
        F.col("p.business_date").alias("payment_date"),
        F.col("s.business_date").alias("settlement_date"),
        F.when(F.col("p.payment_id").isNull(), "ORPHAN_SETTLEMENT")
         .when(F.col("s.payment_id").isNull(), "MISSING_SETTLEMENT")
         .when(F.col("p.currency") != F.col("s.currency"), "CURRENCY_MISMATCH")
         .when(F.col("p.amount") != F.col("s.amount"), "AMOUNT_MISMATCH")
         .otherwise("MATCHED").alias("status"),
        F.when(F.col("p.currency") == F.col("s.currency"), F.col("p.amount") - F.col("s.amount"))
         .alias("same_currency_difference")
    )

def register(spark):
    raw_p, raw_s = fixture(spark)
    p, pq, pb = canonicalize(raw_p)
    s, sq, sb = canonicalize(raw_s)
    # Never label a blocked counterpart as simply missing/orphan.
    blocked = pb.union(sb).distinct()
    p = p.join(blocked, "payment_id", "left_anti")
    s = s.join(blocked, "payment_id", "left_anti")
    r = reconcile(p,s)
    for name, df in {"raw_payments":raw_p,"raw_settlements":raw_s,"payments":p,
                     "settlements":s,"payment_quarantine":pq,"settlement_quarantine":sq,
                     "blocked_keys":blocked,"reconciliation":r}.items():
        df.createOrReplaceTempView(name)
    return r
