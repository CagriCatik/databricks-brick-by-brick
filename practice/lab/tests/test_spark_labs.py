import importlib.util
import unittest
from decimal import Decimal
from pathlib import Path
if importlib.util.find_spec("pyspark") is None:
    raise unittest.SkipTest("optional PySpark is not installed")

from practice.lab.spark_labs.algorithms import two_sum_sorted
from practice.lab.spark_labs.run import session, top_three_daily
from practice.lab.spark_labs.model import fixture, canonicalize, register, records
ROOT=Path(__file__).resolve().parents[3]
class Algorithms(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(two_sum_sorted([1,2,3,4,6],6),(2,4))
        self.assertIsNone(two_sum_sorted([3],6))
        self.assertIsNone(two_sum_sorted([],6))
        self.assertEqual(two_sum_sorted([3,3],6),(3,3))
class SparkExamples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spark=session()
    @classmethod
    def tearDownClass(cls):
        cls.spark.stop()
    def sql(self,name):
        return self.spark.sql((ROOT/"practice"/"02-sql"/"examples"/f"{name}.sql").read_text()).collect()
    def test_contract(self):
        p,_=fixture(self.spark)
        canonical,quarantine,blocked=canonicalize(p)
        rows={r.payment_id:(r.revision,r.amount) for r in canonical.collect()}
        self.assertEqual(rows["P1"],(1,Decimal("100")))
        self.assertEqual(rows["P2"],(2,Decimal("210")))
        self.assertEqual(set(rows),{"P1","P2","P3","P4","P5"})
        self.assertEqual({r.payment_id for r in blocked.collect()},{"P6","P7"})
        self.assertEqual(quarantine.count(),4)
    def test_invalid_date_and_conflict(self):
        p=records(self.spark,[("A",1,"10","EUR","2026-01-01"),("A",2,"20","EUR","not-a-date"),
                              ("B",1,"20","EUR","2026-01-01"),("B",1,"21","EUR","2026-01-01"),
                              ("B",2,"30","EUR","2026-01-01")])
        clean, quarantine, blocked=canonicalize(p)
        self.assertEqual(clean.count(),0)
        self.assertEqual(quarantine.count(),5)
        self.assertEqual({r.payment_id for r in blocked.collect()},{"A","B"})
    def test_replay(self):
        p,_=fixture(self.spark)
        a,_,_=canonicalize(p)
        b,_,_=canonicalize(p.unionByName(p))
        self.assertEqual(set(a.collect()),set(b.collect()))
    def test_reconciliation(self):
        r={row.payment_id:row for row in register(self.spark).collect()}
        self.assertEqual({k:v.status for k,v in r.items()},{
            "P1":"MATCHED","P2":"AMOUNT_MISMATCH","P3":"CURRENCY_MISMATCH",
            "P4":"MISSING_SETTLEMENT","P5":"MATCHED","P9":"ORPHAN_SETTLEMENT"})
        self.assertEqual(r["P2"].same_currency_difference,Decimal("10"))
        self.assertIsNone(r["P3"].same_currency_difference)
        self.assertEqual(len(self.sql("controls")),5)
    def test_sql(self):
        self.assertEqual([r.user_id for r in self.sql("q105")],["U003","U001","U002"])
        self.assertEqual([r.user_id for r in top_three_daily(self.spark).collect()],["U003","U001","U002"])
        self.assertEqual([r.emp_id for r in self.sql("q106")],[102,104])
        self.assertEqual([(r.user_id,r.days) for r in self.sql("q107")],[(1,3)])
        self.assertEqual([r.rank_with_gap for r in self.sql("rank")],[1,1,3])
        self.assertEqual([r.version_key for r in self.sql("scd2")],["V1","V2"])
if __name__=="__main__": unittest.main()
