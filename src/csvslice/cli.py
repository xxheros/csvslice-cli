"""Command line entry point for csvslice."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from csvslice.core import (
    SliceError,
    load_rows,
    parse_columns,
    parse_where,
    slice_rows,
    write_rows,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="csvslice",
        description="Filter CSV rows with one equality predicate and project columns.",
    )
    parser.add_argument("path", help="CSV file to read")
    parser.add_argument("--where", metavar="COLUMN=VALUE", help="keep rows where COLUMN equals VALUE")
    parser.add_argument("--columns", metavar="A,B", help="columns to keep, in output order")
    parser.add_argument("--out", metavar="FILE", help="write the result to FILE instead of stdout")
    parser.add_argument("--count", action="store_true", help="print only the number of matching rows")
    return parser


def run(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        fieldnames, rows = load_rows(Path(args.path))
        predicate = parse_where(args.where) if args.where else None
        if predicate is not None and predicate.column not in fieldnames:
            raise SliceError(f"unknown predicate column: {predicate.column}")
        columns = parse_columns(args.columns, fieldnames)
        result = list(slice_rows(rows, predicate, columns))
        if args.count:
            print(len(result))
            return 0
        write_rows(Path(args.out) if args.out else None, columns, result)
    except SliceError as exc:
        print(f"csvslice: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"csvslice: {exc}", file=sys.stderr)
        return 1
    return 0


def main() -> int:
    return run(sys.argv[1:])


if __name__ == "__main__":
    raise SystemExit(main())
