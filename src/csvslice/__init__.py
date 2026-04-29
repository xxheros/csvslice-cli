"""Small CSV filtering and projection helpers."""

from csvslice.core import Predicate, SliceError, parse_columns, parse_where, slice_rows

__all__ = ["Predicate", "SliceError", "parse_columns", "parse_where", "slice_rows"]
__version__ = "0.1.0"
