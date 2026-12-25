"""DataFrame API solutions, local Python 3.11/3.12 + Java 17+, Spark 4.0.1."""
from practice.lab.fixture import PAYMENTS, ACCOUNTS, PAYMENT_SCHEMA, ACCOUNT_SCHEMA
from pyspark.sql import SparkSession, Window, functions as F

def cases(spark):
    p = spark.createDataFrame(PAYMENTS, PAYMENT_SCHEMA)
    a = spark.createDataFrame(ACCOUNTS, ACCOUNT_SCHEMA)
    # First classify amount and referential error; then deterministic identical dedup.
    # This fixture has no conflicting payloads; a production version must detect them.
    v = p.join(a.select("account_id").withColumn("known", F.lit(True)), "account_id", "left").withColumn(
        "error", F.when(F.col("amount_cents").isNull(), "AMOUNT").when(F.col("known").isNull(), "UNKNOWN_ACCOUNT"))
    w = Window.partitionBy("tx_id").orderBy(F.col("error").isNotNull().cast("int"), "row_id")
    c = v.withColumn("rn", F.row_number().over(w)).withColumn("disposition",
        F.when(F.col("error").isNotNull(), F.col("error")).when(F.col("rn") > 1, "DUPLICATE").otherwise("ACCEPTED"))
    good = c.where("disposition = 'ACCEPTED'")
    daily = good.where("currency = 'EUR'").groupBy("booking_date").agg(F.sum("amount_cents").alias("n"))
    agg = good.groupBy("currency").agg(F.sum("amount_cents").alias("net"), F.sum(F.abs("amount_cents")).alias("gross"))
    # results are ordered explicitly to make assertions deterministic
    return [
        ("P01", "Project business keys of first three rows", p.where("row_id <= 3").select("tx_id").orderBy("tx_id"), [("T1",),("T2",),("T3",)]),
        ("P02", "Filter negative monetary movements", p.where(F.col("amount_cents") < 0).select("tx_id").orderBy("tx_id"), [("T2",),("T7",)]),
        ("P03", "Count missing amount separately", p.agg(F.count("*"),F.count("amount_cents"),F.sum(F.col("amount_cents").isNull().cast("int"))), [(8,7,1)]),
        ("P04", "Find duplicate business key counts", p.groupBy("tx_id").count().where("count>1").orderBy("tx_id"), [("T1",2)]),
        ("P05", "Find orphan account via anti join", p.join(a,"account_id","left_anti").select("row_id").orderBy("row_id"), [(5,)]),
        ("P06", "Find accounts with no source payment", a.join(p,"account_id","left_anti").select("account_id").orderBy("account_id"), [("E",)]),
        ("P07", "Select deterministic survivor among exact duplicates", p.withColumn("rn",F.row_number().over(Window.partitionBy("tx_id").orderBy("row_id"))).where("tx_id='T1' AND rn=1").select("row_id"), [(1,)]),
        ("P08", "Classify rows with explicit disposition", c.groupBy("disposition").count().orderBy("disposition"), [("ACCEPTED",5),("AMOUNT",1),("DUPLICATE",1),("UNKNOWN_ACCOUNT",1)]),
        ("P09", "Aggregate signed and gross amounts by currency", agg.orderBy("currency"), [("CHF",-20,20),("EUR",360,440),("USD",200,200)]),
        ("P10", "Cumulative EUR daily net using a window", daily.withColumn("cumulative",F.sum("n").over(Window.orderBy("booking_date").rowsBetween(Window.unboundedPreceding,Window.currentRow))).select("booking_date","cumulative").orderBy("booking_date"), [("2026-12-01",60),("2026-12-03",360)]),
        ("P11", "Broadcast small dimension and retain matching grain", good.join(F.broadcast(a),"account_id").groupBy("segment").count().orderBy("segment"), [("Corporate",1),("Retail",4)]),
        ("P12", "Test repartition preserves counts by currency", good.repartition(3,"currency").groupBy("currency").count().orderBy("currency"), [("CHF",1),("EUR",3),("USD",1)]),
        ("P13", "Test exact physical identity conservation with union", p.select("row_id").withColumn("raw_n",F.lit(1)).withColumn("out_n",F.lit(0)).unionByName(c.select("row_id").withColumn("raw_n",F.lit(0)).withColumn("out_n",F.lit(1))).groupBy("row_id").agg(F.sum("raw_n").alias("r"),F.sum("out_n").alias("o")).where("r<>1 OR o<>1").select("row_id"), []),
        ("P14", "Prove accepted business key is unique", good.groupBy("tx_id").count().where("count<>1").select("tx_id"), []),
        ("P15", "Detect multiplicity independent of signed sums after a simulated missing/duplicate output", p.select("row_id").withColumn("raw_n",F.lit(1)).withColumn("out_n",F.lit(0)).unionByName(c.where("row_id<>2").select("row_id").unionByName(c.where("row_id=1").select("row_id")).withColumn("raw_n",F.lit(0)).withColumn("out_n",F.lit(1))).groupBy("row_id").agg(F.sum("raw_n").alias("r"),F.sum("out_n").alias("o")).where("r<>1 OR o<>1").orderBy("row_id"), [(1,1,2),(2,1,0)]),
    ]
def main():
    spark = (SparkSession.builder.master("local[2]").appName("PySpark practice labs")
             .config("spark.ui.enabled","false").config("spark.sql.shuffle.partitions","4")
             .config("spark.driver.bindAddress","127.0.0.1").getOrCreate())
    spark.sparkContext.setLogLevel("ERROR")
    try:
        for i, name, df, expected in cases(spark):
            actual = [tuple(x) for x in df.collect()]
            assert actual == expected, (i,actual,expected)
            print(f"PASS {i}: {name} -> {actual}")
            if i in ("P11","P12"):
                df.explain("formatted")
        print("15/15 PySpark labs passed")
    finally:
        spark.stop()
if __name__ == "__main__":
    main()
