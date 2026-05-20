import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from csvslice.core import (
    Predicate,
    SliceError,
    parse_columns,
    parse_where,
    slice_rows,
)

ROWS = [
    {"id": "7", "name": "rpc-eu-west", "status": "active"},
    {"id": "8", "name": "rpc-eu-north", "status": "paused"},
    {"id": "9", "name": "rpc-us-east", "status": "active"},
]


class ParseWhereTest(unittest.TestCase):
    def test_splits_column_and_value(self):
        self.assertEqual(parse_where("status=active"), Predicate("status", "active"))

    def test_trims_surrounding_spaces(self):
        self.assertEqual(parse_where(" status = active "), Predicate("status", "active"))

    def test_requires_equals_sign(self):
        with self.assertRaises(SliceError):
            parse_where("status")

    def test_rejects_empty_column(self):
        with self.assertRaises(SliceError):
            parse_where("=active")


class ParseColumnsTest(unittest.TestCase):
    def test_defaults_to_header_order(self):
        self.assertEqual(parse_columns(None, ["id", "name"]), ["id", "name"])

    def test_keeps_requested_order(self):
        self.assertEqual(parse_columns("name,id", ["id", "name"]), ["name", "id"])

    def test_reports_unknown_columns(self):
        with self.assertRaises(SliceError) as ctx:
            parse_columns("id,owner", ["id", "name"])
        self.assertIn("owner", str(ctx.exception))


class SliceRowsTest(unittest.TestCase):
    def test_filters_by_predicate(self):
        result = list(slice_rows(ROWS, parse_where("status=active"), ["id"]))
        self.assertEqual(result, [{"id": "7"}, {"id": "9"}])

    def test_missing_cells_become_empty_strings(self):
        rows = [{"id": "1"}]
        self.assertEqual(list(slice_rows(rows, None, ["id", "name"])), [{"id": "1", "name": ""}])

    def test_without_columns_keeps_everything(self):
        self.assertEqual(len(list(slice_rows(ROWS))), 3)
