# 03 — Understand the Data

**Goal:** Predict the outcome of every payment before you query it.
**Environment:** `LOCAL_SQL`, `LOCAL_SPARK` or `DATABRICKS_WORKSPACE`

The data describes a small payment system. All values are synthetic and stored in [`fixture.py`](../lab/fixture.py).
Amounts are whole cents, so there are no rounding errors. Run the queries below in the local SQL console, in local Spark,
or interactively in Databricks with [`notebooks/03_understand_the_data.py`](notebooks/03_understand_the_data.py).

## Step 1: Read the payments

```sql
SELECT * FROM payments ORDER BY row_id;
```

Output:

```text
row_id | tx_id | account_id | currency | amount_cents | booking_date
-------+-------+------------+----------+--------------+-------------
1      | T1    | A          | EUR      | 100          | 2026-12-01
2      | T2    | A          | EUR      | -40          | 2026-12-01
3      | T3    | B          | USD      | 200          | 2026-12-02
4      | T4    | B          | USD      | NULL         | 2026-12-02
5      | T5    | C          | EUR      | 70           | 2026-12-02
6      | T1    | A          | EUR      | 100          | 2026-12-01
7      | T6    | A          | EUR      | 300          | 2026-12-03
8      | T7    | D          | CHF      | -20          | 2026-12-03
```

`row_id` identifies a **delivered row**. `tx_id` identifies the **business transaction**. A system can deliver the same
transaction twice, which is why both columns exist.

Look for three problems before you read on.

## Step 2: Read the accounts

```sql
SELECT * FROM accounts ORDER BY account_id;
```

Output:

```text
account_id | customer_id | segment
-----------+-------------+----------
A          | C01         | Retail
B          | C02         | Corporate
D          | C03         | Retail
E          | C04         | Corporate
```

<details>
<summary>The three problems, plus one special case</summary>

| Row | Problem |
| --- | --- |
| 4 | `T4` has no amount |
| 5 | `T5` refers to account `C`, which does not exist |
| 6 | `T1` was delivered a second time |

Special case: account `E` exists but has no payments. That is not an error, but some joins lose it.

</details>

## Step 3: Classify each row

The view `classified` gives every payment exactly one outcome:

```mermaid
flowchart TD
    A["Payment row"] --> B{"Amount present?"}
    B -->|No| C["AMOUNT"]
    B -->|Yes| D{"Account known?"}
    D -->|No| E["UNKNOWN_ACCOUNT"]
    D -->|Yes| F{"First valid row of this tx_id?"}
    F -->|No| G["DUPLICATE"]
    F -->|Yes| H["ACCEPTED"]
```

Write down the outcome of all eight rows. Then compare:

```sql
SELECT row_id, tx_id, disposition
FROM classified
ORDER BY row_id;
```

Output:

```text
row_id | tx_id | disposition
-------+-------+----------------
1      | T1    | ACCEPTED
2      | T2    | ACCEPTED
3      | T3    | ACCEPTED
4      | T4    | AMOUNT
5      | T5    | UNKNOWN_ACCOUNT
6      | T1    | DUPLICATE
7      | T6    | ACCEPTED
8      | T7    | ACCEPTED
```

The view `accepted` contains only the five accepted rows. Most later exercises use it.

## Step 4: Look at the other tables

```sql
SELECT * FROM customer_history ORDER BY valid_from;
```

Output:

```text
customer_id | segment | valid_from | valid_to
------------+---------+------------+-----------
C01         | Retail  | 2026-01-01 | 2026-12-02
C01         | Premium | 2026-12-02 | 9999-12-31
```

Customer `C01` changed from `Retail` to `Premium` on 2 December. `valid_to` is **exclusive**: on 2 December the customer is
already `Premium`.

```sql
SELECT * FROM ledger ORDER BY currency;
```

Output:

```text
currency | net_cents
---------+----------
CHF      | -20
EUR      | 360
GBP      | 10
USD      | 201
```

The ledger is an independent total from another system. It contains two deliberate differences that you will find in the
SQL tutorial.

## Common Mistake

Do not add amounts of different currencies. `SUM(amount_cents)` over all payments returns a number, but the number has
no meaning. Always group by `currency` or filter to one currency.

## Check Yourself

1. Why does `row_id` exist although there is already a `tx_id`?
1. Why is row 6 a duplicate and not row 1?
1. Which currencies does the ledger contain that the payments do not?

<details>
<summary>Answers</summary>

1. `tx_id` can occur twice. Only `row_id` shows whether each delivered row was processed exactly once.
1. The rule keeps the valid row with the lowest `row_id`. A fixed rule gives the same result on each run.
1. `GBP`.

</details>

Next: [Tutorial 02: SQL](../02-sql/README.md)
