import unittest

from practice.lab.engines.duckdb_engine import DuckDBEngine


class DuckDBEngineTests(unittest.TestCase):
    def test_fixture_and_plan(self):
        db = DuckDBEngine()
        try:
            self.assertEqual(db.execute("SELECT COUNT(*), COUNT(amount_cents) FROM payments").rows, ((8, 7),))
            self.assertIn("SCAN", db.explain("SELECT * FROM payments").upper())
        finally:
            db.close()

    def test_independent_connections(self):
        first = DuckDBEngine()
        try:
            first.execute("CREATE TABLE private_data AS SELECT 1 AS secret")
        finally:
            first.close()
        second = DuckDBEngine()
        try:
            with self.assertRaises(Exception):
                second.execute("SELECT * FROM private_data")
            self.assertEqual(second.execute("SELECT COUNT(*) FROM payments").rows, ((8,),))
        finally:
            second.close()

    def test_invalid_sql(self):
        db = DuckDBEngine()
        try:
            with self.assertRaises(Exception):
                db.execute("SELECT FROM absent")
        finally:
            db.close()
