"""Configuration driven entry point for the local SQL practice fixture."""
from __future__ import annotations

import argparse
import json
import sys
from contextlib import contextmanager
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import yaml
from rich.console import Console
from rich.table import Table

from practice.lab.engines.base import QueryResult
from practice.lab.sql_solutions import CASES

BASE = Path(__file__).resolve().parent


def load_config(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as source:
        config = yaml.safe_load(source)
    if not isinstance(config, dict):
        raise ValueError(f"Expected a YAML mapping in {path}")
    return config


def query_directory(config: dict[str, Any], config_path: Path) -> Path:
    location = Path(config.get("paths", {}).get("queries", "queries"))
    return location if location.is_absolute() else config_path.parent / location


def resolve_query(name: str, directory: Path) -> Path:
    requested = Path(name)
    candidates = [requested] if requested.is_absolute() else [Path.cwd() / requested, directory / requested]
    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()
    raise FileNotFoundError(f"SQL file not found: {name}")


def compatibility(path: Path, engine: str, config: dict[str, Any]) -> None:
    rule = config.get("queries", {}).get(path.name)
    if rule is not None and engine not in rule.get("engines", []):
        raise ValueError(f"{path.name} is unsupported on {engine}: {rule.get('reason', 'dialect mismatch')}")


@contextmanager
def open_engine(name: str, config: dict[str, Any]):
    settings = config.get("engines", {}).get(name, {})
    if name == "duckdb":
        from practice.lab.engines.duckdb_engine import DuckDBEngine
        engine = DuckDBEngine(**settings)
    elif name == "spark":
        from practice.lab.engines.spark_engine import SparkEngine
        engine = SparkEngine(**settings)
    else:
        raise ValueError(f"Unknown SQL engine: {name}")
    try:
        yield engine
    finally:
        engine.close()


def normalized(rows: tuple[tuple[Any, ...], ...]) -> tuple[tuple[str | None, ...], ...]:
    """Normalize type wrappers, preserving SQL's result order."""
    return tuple(tuple(None if value is None else str(value) for value in row) for row in rows)


def render(result: QueryResult, *, title: str, settings: dict[str, Any], console: Console,
           plan: str | None = None) -> None:
    if settings.get("format", "table") == "json":
        payload = {"query": title, "columns": result.columns,
                   "schema": result.schema, "rows": result.rows,
                   "elapsed_seconds": result.elapsed_seconds, "plan": plan}
        console.print(json.dumps(payload, ensure_ascii=True, default=str),
                      markup=False, highlight=False, soft_wrap=True)
        return
    table = Table(title=title)
    for column in result.columns:
        table.add_column(column)
    limit = int(settings.get("max_rows", 100))
    for row in result.rows[:limit]:
        table.add_row(*(str(value) if value is not None else "NULL" for value in row))
    console.print(table)
    if len(result.rows) > limit:
        console.print(f"Showing {limit}/{len(result.rows)} rows")
    if settings.get("show_schema", True):
        console.print("Schema: " + ", ".join(f"{n}: {t}" for n, t in zip(result.columns, result.schema)))
    if settings.get("show_execution_time", True):
        console.print(f"Execution: {result.elapsed_seconds:.3f}s")
    if plan:
        encoding = console.encoding or "utf-8"
        console.print(plan.encode(encoding, errors="replace").decode(encoding))


def run_one(sql: str, *, label: str, engine_name: str, config: dict[str, Any],
            settings: dict[str, Any], console: Console, explain: bool, compare: bool) -> QueryResult:
    with open_engine(engine_name, config) as engine:
        result = engine.execute(sql)
        plan = engine.explain(sql) if explain else None
    render(result, title=label, settings=settings, console=console, plan=plan)
    if compare:
        other = "spark" if engine_name == "duckdb" else "duckdb"
        with open_engine(other, config) as engine:
            second = engine.execute(sql)
        if normalized(result.rows) != normalized(second.rows):
            raise ValueError(f"Result mismatch between {engine_name} and {other} for {label}")
        console.print(f"MATCH: {engine_name} and {other} ({len(result.rows)} rows)")
    return result


def interactive(engine_name: str, config: dict[str, Any], settings: dict[str, Any],
                console: Console, explain: bool) -> None:
    console.print("SQL console. End a statement with ; or type exit.")
    with open_engine(engine_name, config) as engine:
        lines: list[str] = []
        while True:
            try:
                line = input("sql> " if not lines else "...> ")
            except EOFError:
                break
            if line.strip().lower() in ("exit", "quit"):
                break
            lines.append(line)
            if line.rstrip().endswith(";"):
                sql = "\n".join(lines).strip()
                lines.clear()
                try:
                    result = engine.execute(sql)
                    render(result, title="interactive", settings=settings, console=console,
                           plan=engine.explain(sql) if explain else None)
                except Exception as exc:
                    console.print(f"Error: {exc}", style="red")


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__)
    actions = p.add_mutually_exclusive_group(required=True)
    actions.add_argument("--query", help="SQL file relative to cwd or configured queries directory")
    actions.add_argument("--sql", help="Inline SQL statement")
    actions.add_argument("--interactive", action="store_true")
    actions.add_argument("--list", action="store_true")
    actions.add_argument("--all", action="store_true")
    p.add_argument("--config", type=Path, default=BASE / "config.yaml")
    p.add_argument("--engine", choices=("duckdb", "spark"))
    p.add_argument("--explain", action="store_true")
    p.add_argument("--compare", action="store_true")
    p.add_argument("--format", choices=("table", "json"))
    p.add_argument("--max-rows", type=int)
    return p


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    console = Console()
    try:
        config_path = args.config.resolve()
        config = load_config(config_path)
        directory = query_directory(config, config_path)
        engine_name = args.engine or config.get("default_engine", "duckdb")
        settings = dict(config.get("output", {}))
        if args.format:
            settings["format"] = args.format
        if args.max_rows is not None:
            if args.max_rows < 0:
                raise ValueError("--max-rows must be non-negative")
            settings["max_rows"] = args.max_rows
        explain = args.explain or bool(settings.get("show_execution_plan", False))
        if args.compare and (args.interactive or args.list):
            raise ValueError("--compare requires --query, --sql or --all")
        if args.list:
            for path in sorted(directory.glob("*.sql")):
                rule = config.get("queries", {}).get(path.name)
                suffix = f" [{','.join(rule.get('engines', [])) or 'unsupported'}]" if rule else ""
                console.print(path.name + suffix)
            for code, name, *_ in CASES:
                console.print(f"{code}: {name}")
            return 0
        if args.interactive:
            interactive(engine_name, config, settings, console, explain)
            return 0
        if args.all:
            passed = skipped = failed = 0
            for code, name, sql, expected in CASES:
                try:
                    actual = run_one(sql, label=f"{code}: {name}", engine_name=engine_name,
                                     config=config, settings=settings, console=console,
                                     explain=explain, compare=args.compare)
                    if normalized(actual.rows) != normalized(tuple(map(tuple, expected))):
                        raise ValueError(f"Unexpected result for {code}: {actual.rows!r}")
                    passed += 1
                except Exception as exc:
                    failed += 1
                    console.print(f"FAIL {code}: {exc}", style="red")
            for path in sorted(directory.glob("*.sql")):
                try:
                    compatibility(path, engine_name, config)
                    if args.compare:
                        compatibility(path, "spark" if engine_name == "duckdb" else "duckdb", config)
                except ValueError as exc:
                    skipped += 1
                    console.print(f"SKIP {path.name}: {exc}")
                    continue
                try:
                    run_one(path.read_text(encoding="utf-8"), label=path.name,
                            engine_name=engine_name, config=config, settings=settings,
                            console=console, explain=explain, compare=args.compare)
                    passed += 1
                except Exception as exc:
                    failed += 1
                    console.print(f"FAIL {path.name}: {exc}", style="red")
            console.print(f"{passed} passed, {skipped} skipped, {failed} failed")
            return 1 if failed else 0
        if args.query:
            path = resolve_query(args.query, directory)
            compatibility(path, engine_name, config)
            if args.compare:
                compatibility(path, "spark" if engine_name == "duckdb" else "duckdb", config)
            sql = path.read_text(encoding="utf-8")
            label = path.name
        else:
            sql, label = args.sql, "inline SQL"
        run_one(sql, label=label, engine_name=engine_name, config=config,
                settings=settings, console=console, explain=explain, compare=args.compare)
        return 0
    except Exception as exc:
        console.print(f"Error: {exc}", style="red")
        return 1


if __name__ == "__main__":
    sys.exit(main())
