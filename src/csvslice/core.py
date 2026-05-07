"""Filtering and column projection for CSV rows."""

from __future__ import annotations

import csv
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Iterator, Sequence


class SliceError(ValueError):
    """Raised when a predicate or column selection cannot be used."""


@dataclass(frozen=True)
class Predicate:
    """A single equality check against one column."""

    column: str
    value: str

    def matches(self, row: dict[str, str]) -> bool:
        return row.get(self.column, "") == self.value


def parse_where(expression: str) -> Predicate:
    """Turn ``status=active`` into a :class:`Predicate`."""
    if "=" not in expression:
        raise SliceError(f"predicate must look like column=value: {expression!r}")
    column, _, value = expression.partition("=")
    column = column.strip()
    if not column:
        raise SliceError("predicate column is empty")
    return Predicate(column=column, value=value.strip())


def parse_columns(spec: str | None, fieldnames: Sequence[str]) -> list[str]:
    """Resolve a comma separated column list against the CSV header."""
    if spec is None or not spec.strip():
        return list(fieldnames)
    requested = [part.strip() for part in spec.split(",") if part.strip()]
    if not requested:
        raise SliceError("column list is empty")
    unknown = [name for name in requested if name not in fieldnames]
    if unknown:
        raise SliceError("unknown columns: " + ", ".join(unknown))
    return requested


def slice_rows(
    rows: Iterable[dict[str, str]],
    predicate: Predicate | None = None,
    columns: Sequence[str] | None = None,
) -> Iterator[dict[str, str]]:
    """Yield rows that match ``predicate``, limited to ``columns``."""
    for row in rows:
        if predicate is not None and not predicate.matches(row):
            continue
        if columns is None:
            yield dict(row)
        else:
            yield {name: row.get(name, "") for name in columns}


def load_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    """Read a CSV file and return its header plus all data rows."""
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        fieldnames = list(reader.fieldnames or [])
        if not fieldnames:
            raise SliceError(f"missing header row in {path}")
        rows = [dict(row) for row in reader]
    return fieldnames, rows


def write_rows(
    path: Path | None,
    fieldnames: Sequence[str],
    rows: Iterable[dict[str, str]],
) -> int:
    """Write rows to ``path`` (or stdout) and return the row count."""
    written = 0
    if path is None:
        writer = csv.DictWriter(sys.stdout, fieldnames=list(fieldnames), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
            written += 1
        return written
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(fieldnames), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
            written += 1
    return written
