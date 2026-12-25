import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from practice.lab.sql_runner import compatibility, load_config, main, query_directory, resolve_query


class RunnerTests(unittest.TestCase):
    def test_configuration_relative_path_and_cli_override(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder / "custom").mkdir()
            (folder / "custom" / "sample.sql").write_text("SELECT 1", encoding="utf-8")
            config_path = folder / "config.yaml"
            config_path.write_text("default_engine: spark\npaths:\n  queries: custom\n", encoding="utf-8")
            config = load_config(config_path)
            self.assertEqual(resolve_query("sample.sql", query_directory(config, config_path)),
                             (folder / "custom" / "sample.sql").resolve())
            self.assertEqual(main(["--config", str(config_path), "--engine", "duckdb", "--query", "sample.sql"]), 0)

    def test_missing_and_unsupported(self):
        from practice.lab.sql_runner import BASE
        config = load_config(BASE / "config.yaml")
        with self.assertRaises(FileNotFoundError):
            resolve_query("does-not-exist.sql", BASE.parent / "02-sql" / "examples")
        with self.assertRaises(ValueError):
            compatibility(BASE.parent / "02-sql" / "examples" / "q107.sql", "duckdb", config)
        self.assertEqual(main(["--query", "does-not-exist.sql"]), 1)
        self.assertEqual(main(["--query", str(BASE.parent / "02-sql" / "examples" / "q107.sql")]), 1)

    def test_inline_invalid_sql_and_unavailable_engine(self):
        self.assertEqual(main(["--sql", "SELECT FROM no_table"]), 1)
        with patch("practice.lab.engines.spark_engine.SparkEngine", side_effect=RuntimeError("Spark unavailable")):
            self.assertEqual(main(["--engine", "spark", "--sql", "SELECT 1"]), 1)


if __name__ == "__main__":
    unittest.main()
