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
