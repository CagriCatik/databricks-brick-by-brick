import unittest
from pathlib import Path

from practice.lab.engines.duckdb_engine import DuckDBEngine
from practice.lab.sql_runner import normalized
from practice.lab.sql_solutions import CASES


class QueryResultTests(unittest.TestCase):
    def test_all_solutions(self):
        for code, _name, sql, expected in CASES:
            with self.subTest(case=code):
                db = DuckDBEngine()
                try:
                    self.assertEqual(normalized(db.execute(sql).rows), normalized(tuple(map(tuple, expected))))
                finally:
                    db.close()

    def test_query_files(self):
        root = Path(__file__).resolve().parents[2] / "02-sql" / "examples"
        expected = {
            "q105.sql": (("U003", "2026-01-01", "1200.00", "1"),
                         ("U001", "2026-01-01", "800.00", "2"),
                         ("U002", "2026-01-01", "800.00", "3")),
            "q106.sql": (("102", "Engineering", "90000"), ("104", "Finance", "80000")),
            "rank.sql": (("A", "100", "1", "1", "1"),
                         ("B", "100", "2", "1", "1"),
                         ("C", "80", "3", "3", "2")),
            "scd2.sql": (("P1", "V1", "Retail"), ("P2", "V2", "Corporate")),
        }
        for filename, rows in expected.items():
            with self.subTest(query=filename):
                db = DuckDBEngine()
                try:
                    self.assertEqual(normalized(db.execute((root / filename).read_text(encoding="utf-8")).rows), rows)
                finally:
                    db.close()
