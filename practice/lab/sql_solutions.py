"""Run 15 SQL exercises with exact expected results; no third-party deps."""
from practice.lab.fixture import sqlite_fixture

CASES = [
("S01", "Count source rows and missing amounts", """
SELECT COUNT(*), COUNT(amount_cents), COUNT(*)-COUNT(amount_cents) FROM payments
""", [(8,7,1)]),
("S02", "Find duplicate business IDs", """
SELECT tx_id, COUNT(*) n FROM payments GROUP BY tx_id HAVING COUNT(*)>1 ORDER BY tx_id
""", [("T1",2)]),
("S03", "Find unmatched accounts without NOT IN", """
SELECT p.row_id FROM payments p WHERE NOT EXISTS
(SELECT 1 FROM accounts a WHERE a.account_id=p.account_id) ORDER BY row_id
""", [(5,)]),
("S04", "Find accounts without payments", """
SELECT a.account_id FROM accounts a WHERE NOT EXISTS
(SELECT 1 FROM payments p WHERE p.account_id=a.account_id) ORDER BY a.account_id
""", [("E",)]),
("S05", "Deterministically pick earliest physical T1 row", """
WITH r AS (SELECT row_id,tx_id,ROW_NUMBER() OVER(PARTITION BY tx_id ORDER BY row_id) rn FROM payments)
SELECT row_id FROM r WHERE tx_id='T1' AND rn=1
""", [(1,)]),
("S06", "Count accepted, duplicate and validation dispositions", """
SELECT disposition,COUNT(*) FROM classified GROUP BY disposition ORDER BY disposition
""", [("ACCEPTED",5),("AMOUNT",1),("DUPLICATE",1),("UNKNOWN_ACCOUNT",1)]),
("S07", "Calculate accepted net and gross per currency", """
SELECT currency,SUM(amount_cents),SUM(ABS(amount_cents)) FROM accepted GROUP BY currency ORDER BY currency
""", [("CHF",-20,20),("EUR",360,440),("USD",200,200)]),
("S08", "Return EUR days with net amount over 50 cents", """
SELECT booking_date,SUM(amount_cents) n FROM accepted WHERE currency='EUR'
GROUP BY booking_date HAVING SUM(amount_cents)>50 ORDER BY booking_date
""", [("2026-12-01",60),("2026-12-03",300)]),
("S09", "Compute cumulative daily EUR net", """
WITH d AS (SELECT booking_date,SUM(amount_cents) n FROM accepted WHERE currency='EUR' GROUP BY booking_date)
SELECT booking_date,SUM(n) OVER(ORDER BY booking_date ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
FROM d ORDER BY booking_date
""", [("2026-12-01",60),("2026-12-03",360)]),
("S10", "Count accepted payments per segment without orphan fan-out", """
SELECT a.segment,COUNT(*) FROM accepted p JOIN accounts a ON a.account_id=p.account_id
GROUP BY a.segment ORDER BY a.segment
""", [("Corporate",1),("Retail",4)]),
("S11", "Rank accepted EUR payments by signed amount", """
SELECT tx_id,DENSE_RANK() OVER(ORDER BY amount_cents DESC) AS r
FROM accepted WHERE currency='EUR' ORDER BY r,tx_id
""", [("T6",1),("T1",2),("T2",3)]),
("S12", "As-of dimension join using half-open validity intervals", """
SELECT p.tx_id,h.segment FROM accepted p JOIN accounts a ON p.account_id=a.account_id
JOIN customer_history h ON h.customer_id=a.customer_id AND
p.booking_date>=h.valid_from AND p.booking_date<h.valid_to ORDER BY p.tx_id
""", [("T1","Retail"),("T2","Retail"),("T6","Premium")]),
("S13", "Reconcile source counts and amount totals per currency", """
SELECT currency, COUNT(*), SUM(CASE WHEN disposition='ACCEPTED' THEN 1 ELSE 0 END),
SUM(CASE WHEN disposition<>'ACCEPTED' THEN 1 ELSE 0 END),
SUM(COALESCE(amount_cents,0)) -
SUM(CASE WHEN disposition='ACCEPTED' THEN COALESCE(amount_cents,0) ELSE 0 END) -
SUM(CASE WHEN disposition<>'ACCEPTED' THEN COALESCE(amount_cents,0) ELSE 0 END)
FROM classified GROUP BY currency ORDER BY currency
""", [("CHF",1,1,0,0),("EUR",5,3,2,0),("USD",2,1,1,0)]),
("S14", "Find independent ledger differences including missing keys", """
WITH a AS (SELECT currency,SUM(amount_cents) n FROM accepted GROUP BY currency),
keys AS (SELECT currency FROM a UNION SELECT currency FROM ledger)
SELECT k.currency,a.n,l.net_cents FROM keys k LEFT JOIN a ON k.currency=a.currency
LEFT JOIN ledger l ON k.currency=l.currency
WHERE a.n IS NULL OR l.net_cents IS NULL OR a.n<>l.net_cents ORDER BY k.currency
""", [("GBP",None,10),("USD",200,201)]),
("S15", "Check physical source identity conservation (should return zero rows)", """
WITH movements AS (SELECT row_id,1 raw_n,0 out_n FROM payments
 UNION ALL SELECT row_id,0,1 FROM classified)
SELECT row_id FROM movements GROUP BY row_id HAVING SUM(raw_n)<>1 OR SUM(out_n)<>1
ORDER BY row_id
""", []),
]
def main():
    with sqlite_fixture() as db:
        for i, name, query, expected in CASES:
            actual = db.execute(query).fetchall()
            assert actual == expected, (i, actual, expected)
            print(f"PASS {i}: {name} -> {actual}")
    print(f"{len(CASES)}/15 SQL labs passed")
if __name__ == "__main__":
    main()
