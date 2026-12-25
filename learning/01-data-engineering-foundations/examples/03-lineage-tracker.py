#!/usr/bin/env python3
"""Example 03: Table- and Column-Level Data Lineage Tracker.

Environment Tag: LOCAL_PYTHON (Python 3.12 stdlib only, deterministic synthetic graph).

Models a Medallion Lakehouse lineage DAG across Bronze, Silver, Gold, and Serving
layers (Formula 1 + Automotive Telemetry examples) and performs:
  1. Downstream impact analysis before a breaking source column change.
  2. Upstream root-cause tracing when a Gold dashboard metric fails reconciliation.
"""

from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass


@dataclass(frozen=True)
class ColumnEdge:
    """Directed lineage edge from a source table.column to a target table.column."""

    source: str
    target: str
    transformation: str


class LineageRegistry:
    """In-memory table- and column-level lineage DAG."""

    def __init__(self) -> None:
        self._col_downstream: dict[str, list[ColumnEdge]] = defaultdict(list)
        self._col_upstream: dict[str, list[ColumnEdge]] = defaultdict(list)
        self._table_downstream: dict[str, set[str]] = defaultdict(set)
        self._table_upstream: dict[str, set[str]] = defaultdict(set)

    @staticmethod
    def _table_of(column_fqn: str) -> str:
        return column_fqn.rsplit(".", 1)[0]

    def register_edge(self, source_col: str, target_col: str, transformation: str) -> None:
        edge = ColumnEdge(source=source_col, target=target_col, transformation=transformation)
        self._col_downstream[source_col].append(edge)
        self._col_upstream[target_col].append(edge)

        src_tbl = self._table_of(source_col)
        tgt_tbl = self._table_of(target_col)
        if src_tbl != tgt_tbl:
            self._table_downstream[src_tbl].add(tgt_tbl)
            self._table_upstream[tgt_tbl].add(src_tbl)

    def impact_analysis_column(self, source_col: str) -> list[tuple[str, str]]:
        """BFS downstream traversal: find every column impacted if source_col changes."""
        visited: set[str] = {source_col}
        impacted: list[tuple[str, str]] = []
        queue: deque[str] = deque([source_col])

        while queue:
            current = queue.popleft()
            for edge in sorted(self._col_downstream.get(current, []), key=lambda e: e.target):
                if edge.target not in visited:
                    visited.add(edge.target)
                    impacted.append((edge.target, edge.transformation))
                    queue.append(edge.target)
        return impacted

    def root_cause_column(self, target_col: str) -> list[tuple[str, str]]:
        """BFS upstream traversal: trace every upstream column feeding target_col."""
        visited: set[str] = {target_col}
        ancestors: list[tuple[str, str]] = []
        queue: deque[str] = deque([target_col])

        while queue:
            current = queue.popleft()
            for edge in sorted(self._col_upstream.get(current, []), key=lambda e: e.source):
                if edge.source not in visited:
                    visited.add(edge.source)
                    ancestors.append((edge.source, edge.transformation))
                    queue.append(edge.source)
        return ancestors

    def downstream_tables(self, source_table: str) -> list[str]:
        """Find all downstream tables/dashboards dependent on source_table."""
        visited: set[str] = {source_table}
        result: list[str] = []
        queue: deque[str] = deque([source_table])
        while queue:
            current = queue.popleft()
            for nxt in sorted(self._table_downstream.get(current, set())):
                if nxt not in visited:
                    visited.add(nxt)
                    result.append(nxt)
                    queue.append(nxt)
        return result


def build_f1_lineage_registry() -> LineageRegistry:
    reg = LineageRegistry()

    # Bronze -> Silver (Formula 1)
    reg.register_edge("f1_prod.bronze.results.points", "f1_prod.silver.race_results.points_awarded", "CAST AS DOUBLE")
    reg.register_edge("f1_prod.bronze.results.driver_id", "f1_prod.silver.race_results.driver_id", "CAST AS INT")
    reg.register_edge("f1_prod.bronze.results.constructor_id", "f1_prod.silver.race_results.constructor_id", "CAST AS INT")
    reg.register_edge("f1_prod.bronze.races.year", "f1_prod.silver.races.season_year", "CAST AS INT")
    reg.register_edge("f1_prod.bronze.lap_times.milliseconds", "f1_prod.silver.lap_times.lap_duration_ms", "VALIDATE > 0")

    # Silver -> Gold
    reg.register_edge("f1_prod.silver.race_results.points_awarded", "f1_prod.gold.constructor_standings.total_points", "SUM(points_awarded)")
    reg.register_edge("f1_prod.silver.races.season_year", "f1_prod.gold.constructor_standings.season_year", "JOIN ON race_id")
    reg.register_edge("f1_prod.silver.race_results.points_awarded", "f1_prod.gold.driver_dominance.normalised_era_points", "ERA_NORMALISE(points_awarded)")
    reg.register_edge("f1_prod.silver.lap_times.lap_duration_ms", "f1_prod.gold.driver_pace_kpis.avg_lap_sec", "AVG(lap_duration_ms) / 1000.0")

    # Gold -> Serving (AI/BI Dashboard & ML Feature Table)
    reg.register_edge("f1_prod.gold.constructor_standings.total_points", "f1_prod.serving.dashboard_championship.kpi_team_points", "DIRECT_QUERY")
    reg.register_edge("f1_prod.gold.driver_dominance.normalised_era_points", "f1_prod.serving.genie_f1_analytics.era_dominance_score", "SEMANTIC_VIEW")
    reg.register_edge("f1_prod.gold.driver_pace_kpis.avg_lap_sec", "f1_prod.ml.race_strategy_features.driver_rolling_pace_sec", "WINDOW_AVG_5_RACES")

    return reg


def main() -> None:
    print("=== Chapter 01 Example 03: Table- and Column-Level Data Lineage ===")
    registry = build_f1_lineage_registry()

    # 1. Downstream Impact Analysis prior to breaking change
    proposed_change_col = "f1_prod.bronze.results.points"
    impacted_cols = registry.impact_analysis_column(proposed_change_col)
    impacted_tables = registry.downstream_tables("f1_prod.bronze.results")

    assert len(impacted_cols) == 5
    assert "f1_prod.serving.dashboard_championship" in impacted_tables
    assert "f1_prod.serving.genie_f1_analytics" in impacted_tables

    print(f"\n[Impact Analysis] Proposed breaking rename on: {proposed_change_col}")
    print(f"  Impacted downstream assets ({len(impacted_tables)}):")
    for tbl in impacted_tables:
        print(f"    - {tbl}")
    print(f"  Impacted downstream columns ({len(impacted_cols)}):")
    for col, expr in impacted_cols:
        print(f"    -> {col}  [{expr}]")

    # 2. Upstream Root-Cause Tracing during Dashboard Incident
    broken_metric = "f1_prod.serving.dashboard_championship.kpi_team_points"
    ancestors = registry.root_cause_column(broken_metric)

    assert ancestors[-1][0] == "f1_prod.bronze.results.points"
    print(f"\n[Root-Cause Trace] Incident reported on: {broken_metric}")
    print(f"  Upstream column chain ({len(ancestors)} hops):")
    for col, expr in ancestors:
        print(f"    <- {col}  (via {expr})")


if __name__ == "__main__":
    main()
