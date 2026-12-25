"""Runnable local Spark labs. Execute as practice.lab.spark_labs.run."""
import argparse
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from pyspark.sql import SparkSession, functions as F, Window
from practice.lab.spark_labs.model import fixture, canonicalize, register
from practice.lab.spark_labs.algorithms import two_sum_sorted

ROOT = Path(__file__).resolve().parents[3]
def session():
    os.environ.setdefault("SPARK_LOCAL_IP", "127.0.0.1")
    return (SparkSession.builder.master("local[2]").appName("Spark labs")
            .config("spark.sql.shuffle.partitions","4")
            .config("spark.sql.session.timeZone","UTC")
            .config("spark.ui.enabled","false").config("spark.sql.ansi.enabled","true")
            .getOrCreate())

def l01(s):
    register(s).orderBy("payment_id").show(truncate=False)
    s.table("blocked_keys").show()
def l02(s):
    p, _ = fixture(s)
    canonical, quarantine, blocked = canonicalize(p)
    canonical.orderBy("payment_id").show()
    quarantine.orderBy("payment_id").show()
    blocked.show()
def l03(s):
    p,_ = fixture(s)
    p.filter("amount > 0").select("currency","amount").groupBy("currency").sum("amount").explain("extended")
def l04(s):
    df = s.range(100).withColumn("key", F.col("id") % 3)
    df.repartition(4,"key").groupBy("key").count().explain("formatted")
    df.repartition(4,"key").groupBy(F.spark_partition_id().alias("partition")).count().show()
def l05(s):
    p,_ = fixture(s)
    cached=p.filter("amount > 0").persist()
    try:
        print("count:",cached.count())
        cached.groupBy("currency").count().explain()
    finally:
        cached.unpersist()
def l06(s):
    p,_=fixture(s)
    p.groupBy("currency").agg(F.count("*").alias("raw_count"),F.sum("amount").alias("raw_total")).show()
def l07(s):
    p,_=fixture(s)
    dim=s.createDataFrame([("EUR","Europe"),("USD","US")], "currency string, region string")
    p.join(F.broadcast(dim),"currency","left").explain()
    register(s).groupBy("status").count().show()
def l08(s):
    raw,_=fixture(s)
    a,_,_=canonicalize(raw)
    b,_,_=canonicalize(raw.unionByName(raw))
    print("differences after exact replay:",a.exceptAll(b).count(),b.exceptAll(a).count())
def l09(s):
    df=s.range(1000).withColumn("key",F.when(F.col("id")<900,0).otherwise(F.col("id")))
    df.groupBy("key").count().orderBy(F.desc("count")).show(5)
    df.repartition(4,"key").groupBy(F.spark_partition_id().alias("partition")).count().show()
def l10(s):
    a=s.createDataFrame([(None,),("P1",)],"key string").alias("a")
    b=s.createDataFrame([(None,),("P1",)],"key string").alias("b")
    print("ordinary:",a.join(b,F.col("a.key")==F.col("b.key")).count(),
          "null-safe:",a.join(b,F.col("a.key").eqNullSafe(F.col("b.key"))).count())
def l11(s):
    p,_=fixture(s)
    with TemporaryDirectory() as tmp:
        path=str(Path(tmp)/"data")
        p.write.partitionBy("business_date").parquet(path)
        s.read.parquet(path).filter("business_date = '2026-01-01' AND amount > 0").select("amount").explain("formatted")
def l12(s):
    """Bounded file source with durable checkpoint; not Kafka or Delta."""
    with TemporaryDirectory() as tmp:
        base=Path(tmp); source=base/"source"; source.mkdir()
        (source/"a.json").write_text('{"payment_id":"P1","event_time":"2026-01-01T10:00:00"}\n')
        def run():
            stream=s.readStream.schema("payment_id string, event_time timestamp").json(str(source))
            # watermark-based dedup exercises bounded state; persistent business keys still required.
            query=(stream.withWatermark("event_time","1 day").dropDuplicates(["payment_id","event_time"])
                   .writeStream.format("parquet").option("path",str(base/"output"))
                   .option("checkpointLocation",str(base/"checkpoint")).trigger(availableNow=True).start())
            query.awaitTermination()
        run()
        (source/"b.json").write_text('{"payment_id":"P2","event_time":"2026-01-01T11:00:00"}\n')
        run()
        print("committed records:",s.read.parquet(str(base/"output")).count())
def sql_lab(s, name):
    s.sql((ROOT/"practice"/"02-sql"/"examples"/f"{name}.sql").read_text()).show()
def l13(s): sql_lab(s,"rank")
def l14(s): sql_lab(s,"q107")
def l15(s): sql_lab(s,"scd2")
def top_three_daily(s):
    from decimal import Decimal
    inputs=s.createDataFrame([
        ("U001",Decimal("500"),"2026-01-01"),("U002",Decimal("800"),"2026-01-01"),
        ("U001",Decimal("300"),"2026-01-01"),("U003",Decimal("1200"),"2026-01-01"),
        ("U004",Decimal("200"),"2026-01-01")
    ],"user_id string, transaction_amount decimal(18,2), transaction_date string")
    totals=inputs.groupBy("user_id","transaction_date").agg(F.sum("transaction_amount").alias("total"))
    return totals.withColumn("rn",F.row_number().over(Window.partitionBy("transaction_date").orderBy(F.desc("total"),"user_id"))).filter("rn<=3").orderBy("transaction_date","rn")
def q105(s):
    top_three_daily(s).show()
    sql_lab(s,"q105")
def q106(s): sql_lab(s,"q106")
def q107(s): sql_lab(s,"q107")
def q108(s): print(two_sum_sorted([1,2,3,4,6],6))
LABS={f"L{i:02}":fn for i,fn in enumerate([l01,l02,l03,l04,l05,l06,l07,l08,l09,l10,l11,l12,l13,l14,l15],1)}
LABS.update(Q105=q105,Q106=q106,Q107=q107,Q108=q108)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("lab",choices=[*LABS,"all"])
    args=parser.parse_args()
    s=session()
    try:
        for name in LABS if args.lab=="all" else [args.lab]:
            print(f"=== {name} ===",flush=True)
            LABS[name](s)
    finally:
        s.stop()
if __name__=="__main__": main()
