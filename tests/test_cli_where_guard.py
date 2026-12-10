import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from csvslice.cli import run


class WhereGuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.data = Path(self.tmp.name) / "endpoints.csv"
        self.data.write_text("id,status\n7,active\n", encoding="utf-8")

    def test_unknown_where_column_exits_two(self):
        self.assertEqual(run([str(self.data), "--where", "owner=ops"]), 2)

    def test_known_where_column_succeeds(self):
        self.assertEqual(run([str(self.data), "--where", "status=active", "--count"]), 0)
