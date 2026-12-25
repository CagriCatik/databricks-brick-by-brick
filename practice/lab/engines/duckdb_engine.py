"""Private DuckDB connection and deterministic teaching fixture."""
from __future__ import annotations

from time import perf_counter

from practice.lab.fixture import ACCOUNTS, CUSTOMER_HISTORY, LEDGER, PAYMENTS
from practice.lab.engines.base import QueryResult


class DuckDBEngine:
    def __init__(self, *, database: str = ":memory:", threads: int = 4):
        try:
            import duckdb
        except ImportError as exc:
            raise RuntimeError("DuckDB is unavailable; run `uv sync` for practice/lab") from exc
        self.connection = duckdb.connect(database=database)
        self.connection.execute(f"SET threads = {int(threads)}")
        self.load_fixture()

    def load_fixture(self) -> None:
        con = self.connection
        con.execute("CREATE TABLE payments(row_id INTEGER, tx_id VARCHAR, account_id VARCHAR, currency VARCHAR, amount_cents BIGINT, booking_date VARCHAR)")
        con.execute("CREATE TABLE accounts(account_id VARCHAR, customer_id VARCHAR, segment VARCHAR)")
        con.execute("CREATE TABLE customer_history(customer_id VARCHAR, segment VARCHAR, valid_from VARCHAR, valid_to VARCHAR)")
        con.execute("CREATE TABLE ledger(currency VARCHAR, net_cents BIGINT)")
        con.executemany("INSERT INTO payments VALUES (?,?,?,?,?,?)", PAYMENTS)
        con.executemany("INSERT INTO accounts VALUES (?,?,?)", ACCOUNTS)
        con.executemany("INSERT INTO customer_history VALUES (?,?,?,?)", CUSTOMER_HISTORY)
        con.executemany("INSERT INTO ledger VALUES (?,?)", LEDGER)
        con.execute("""
            CREATE VIEW classified AS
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
        con.execute("CREATE VIEW accepted AS SELECT * FROM classified WHERE disposition='ACCEPTED'")

    def execute(self, sql: str) -> QueryResult:
        start = perf_counter()
        cursor = self.connection.execute(sql)
        description = cursor.description or ()
        rows = tuple(tuple(row) for row in cursor.fetchall()) if description else ()
        elapsed = perf_counter() - start
        return QueryResult(
            columns=tuple(column[0] for column in description),
            rows=rows,
            schema=tuple(str(column[1]) for column in description),
            elapsed_seconds=elapsed,
        )

    def explain(self, sql: str) -> str:
        rows = self.connection.execute("EXPLAIN " + sql).fetchall()
        return "\n".join(str(row[-1]) for row in rows)

    def close(self) -> None:
        self.connection.close()
