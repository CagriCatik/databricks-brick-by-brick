"""Small deterministic fixture. One row per physical delivery, integer minor units."""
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
ACCOUNTS = [("A", "C01", "Retail"), ("B", "C02", "Corporate"),
            ("D", "C03", "Retail"), ("E", "C04", "Corporate")]
CUSTOMER_HISTORY = [("C01", "Retail", "2026-01-01", "2026-12-02"),
                    ("C01", "Premium", "2026-12-02", "9999-12-31")]
LEDGER = [("CHF", -20), ("EUR", 360), ("USD", 201), ("GBP", 10)]
PAYMENT_SCHEMA = "row_id LONG, tx_id STRING, account_id STRING, currency STRING, amount_cents LONG, booking_date STRING"
ACCOUNT_SCHEMA = "account_id STRING, customer_id STRING, segment STRING"

def sqlite_fixture():
    import sqlite3
    conn = sqlite3.connect(":memory:")
    conn.executescript("""
    CREATE TABLE payments(row_id INTEGER, tx_id TEXT, account_id TEXT, currency TEXT, amount_cents INTEGER, booking_date TEXT);
    CREATE TABLE accounts(account_id TEXT, customer_id TEXT, segment TEXT);
    CREATE TABLE customer_history(customer_id TEXT, segment TEXT, valid_from TEXT, valid_to TEXT);
    CREATE TABLE ledger(currency TEXT, net_cents INTEGER);
    """)
    conn.executemany("INSERT INTO payments VALUES (?,?,?,?,?,?)", PAYMENTS)
    conn.executemany("INSERT INTO accounts VALUES (?,?,?)", ACCOUNTS)
    conn.executemany("INSERT INTO customer_history VALUES (?,?,?,?)", CUSTOMER_HISTORY)
    conn.executemany("INSERT INTO ledger VALUES (?,?)", LEDGER)
    conn.executescript("""
    CREATE VIEW classified AS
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
                  ELSE 'ACCEPTED' END disposition FROM ranked;
    CREATE VIEW accepted AS SELECT * FROM classified WHERE disposition='ACCEPTED';
    """)
    return conn
