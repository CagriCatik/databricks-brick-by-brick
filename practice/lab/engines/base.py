"""Small result contract shared by the SQL practice engines."""
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class QueryResult:
    columns: tuple[str, ...]
    rows: tuple[tuple[Any, ...], ...]
    schema: tuple[str, ...]
    elapsed_seconds: float
