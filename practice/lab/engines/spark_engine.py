"""Optional Spark SQL adapter using local temporary views."""
from __future__ import annotations

from contextlib import redirect_stdout
from io import StringIO
from time import perf_counter

from practice.lab.fixture import (
    ACCOUNTS, ACCOUNT_SCHEMA, CUSTOMER_HISTORY, LEDGER, PAYMENTS, PAYMENT_SCHEMA,
)
from practice.lab.engines.base import QueryResult


class SparkEngine:
    def __init__(self, *, master: str = "local[2]", app_name: str = "SQL Practice Lab",
                 log_level: str = "ERROR", shuffle_partitions: int = 4):
        try:
            from pyspark.sql import SparkSession
        except ImportError as exc:
            raise RuntimeError("Spark is unavailable; run `uv sync --extra spark` for practice/lab and configure Java") from exc
        self.spark = (SparkSession.builder.master(master).appName(app_name)
                      .config("spark.ui.enabled", "false")
                      .config("spark.sql.shuffle.partitions", str(int(shuffle_partitions)))
                      .getOrCreate())
        self.spark.sparkContext.setLogLevel(log_level)
        self.load_fixture()

    def load_fixture(self) -> None:
        for rows, schema, name in (
            (PAYMENTS, PAYMENT_SCHEMA, "payments"),
            (ACCOUNTS, ACCOUNT_SCHEMA, "accounts"),
            (CUSTOMER_HISTORY, "customer_id STRING, segment STRING, valid_from STRING, valid_to STRING", "customer_history"),
            (LEDGER, "currency STRING, net_cents LONG", "ledger"),
        ):
            self.spark.createDataFrame(rows, schema).createOrReplaceTempView(name)
        self.spark.sql("""
            CREATE OR REPLACE TEMP VIEW classified AS
            WITH v AS (
              SELECT p.*, CASE WHEN p.amount_cents IS NULL THEN 'AMOUNT'
                               WHEN a.account_id IS NULL THEN 'UNKNOWN_ACCOUNT' END AS err
              FROM payments p LEFT JOIN accounts a ON p.account_id=a.account_id
            ), ranked AS (
              SELECT v.*, ROW_NUMBER() OVER(PARTITION BY tx_id ORDER BY
                     CASE WHEN err IS NULL THEN 0 ELSE 1 END,row_id) rn FROM v
            )
            SELECT *, CASE WHEN err IS NOT NULL THEN err WHEN rn>1 THEN 'DUPLICATE'
                           ELSE 'ACCEPTED' END disposition FROM ranked
        """)
        self.spark.sql("CREATE OR REPLACE TEMP VIEW accepted AS SELECT * FROM classified WHERE disposition='ACCEPTED'")

    def execute(self, sql: str) -> QueryResult:
        start = perf_counter()
        frame = self.spark.sql(sql)
        rows = tuple(tuple(row) for row in frame.collect())
        return QueryResult(
            columns=tuple(frame.columns), rows=rows,
            schema=tuple(f.dataType.simpleString() for f in frame.schema.fields),
            elapsed_seconds=perf_counter() - start,
        )

    def explain(self, sql: str) -> str:
        output = StringIO()
        with redirect_stdout(output):
            self.spark.sql(sql).explain("formatted")
        return output.getvalue().strip()

    def close(self) -> None:
        self.spark.stop()
