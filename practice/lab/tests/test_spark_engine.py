import importlib.util
import unittest

from practice.lab.engines.spark_engine import SparkEngine


@unittest.skipUnless(importlib.util.find_spec("pyspark"), "optional PySpark is not installed")
class SparkEngineTests(unittest.TestCase):
    def test_fixture(self):
        engine = SparkEngine()
        try:
            self.assertEqual(engine.execute("SELECT COUNT(*) FROM payments").rows, ((8,),))
            self.assertTrue(engine.explain("SELECT * FROM payments"))
        finally:
            engine.close()
