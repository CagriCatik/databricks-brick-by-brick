"""Re-run the same 15 SQL lab solutions on Spark SQL using temporary views."""
from pyspark.sql import SparkSession
from practice.lab.fixture import PAYMENTS,ACCOUNTS,CUSTOMER_HISTORY,LEDGER,PAYMENT_SCHEMA,ACCOUNT_SCHEMA
from practice.lab.sql_solutions import CASES

def main():
    spark=(SparkSession.builder.master("local[2]").appName("Spark SQL practice labs")
           .config("spark.ui.enabled","false").config("spark.sql.shuffle.partitions","4")
           .config("spark.driver.bindAddress","127.0.0.1").getOrCreate())
    spark.sparkContext.setLogLevel("ERROR")
    try:
        for rows,schema,name in [
            (PAYMENTS,PAYMENT_SCHEMA,"payments"),
            (ACCOUNTS,ACCOUNT_SCHEMA,"accounts"),
            (CUSTOMER_HISTORY,"customer_id STRING, segment STRING, valid_from STRING, valid_to STRING","customer_history"),
            (LEDGER,"currency STRING, net_cents LONG","ledger"),
        ]:
            spark.createDataFrame(rows,schema).createOrReplaceTempView(name)
        spark.sql("""
        CREATE OR REPLACE TEMP VIEW classified AS
        WITH v AS (
          SELECT p.*, CASE WHEN p.amount_cents IS NULL THEN 'AMOUNT'
                          WHEN a.account_id IS NULL THEN 'UNKNOWN_ACCOUNT' END AS err
          FROM payments p LEFT JOIN accounts a ON p.account_id=a.account_id
        ), ranked AS (
          SELECT v.*, ROW_NUMBER() OVER(PARTITION BY tx_id ORDER BY
                      CASE WHEN err IS NULL THEN 0 ELSE 1 END,row_id) rn
          FROM v
        )
        SELECT *, CASE WHEN err IS NOT NULL THEN err WHEN rn>1 THEN 'DUPLICATE'
                       ELSE 'ACCEPTED' END disposition FROM ranked
        """)
        spark.sql("CREATE OR REPLACE TEMP VIEW accepted AS SELECT * FROM classified WHERE disposition='ACCEPTED'")
        for i,name,query,expected in CASES:
            actual=[tuple(row) for row in spark.sql(query).collect()]
            assert actual==expected,(i,actual,expected)
            print(f"PASS {i}: {name} -> {actual}",flush=True)
        print("15/15 Spark SQL labs passed")
    finally:
        spark.stop()
if __name__=="__main__":
    main()
