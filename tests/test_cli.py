import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from csvslice.cli import run

CSV_TEXT = "id,name,status\n7,rpc-eu-west,active\n8,rpc-eu-north,paused\n9,rpc-us-east,active\n"


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.data = Path(self.tmp.name) / "endpoints.csv"
        self.data.write_text(CSV_TEXT, encoding="utf-8")

    def test_projects_columns(self):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = run([str(self.data), "--where", "status=active", "--columns", "id,name"])
        self.assertEqual(code, 0)
        self.assertEqual(
            buffer.getvalue().splitlines(),
            ["id,name", "7,rpc-eu-west", "9,rpc-us-east"],
        )

    def test_count_mode(self):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = run([str(self.data), "--where", "status=paused", "--count"])
        self.assertEqual(code, 0)
        self.assertEqual(buffer.getvalue().strip(), "1")

    def test_writes_output_file(self):
        target = Path(self.tmp.name) / "out.csv"
        code = run([str(self.data), "--columns", "id", "--out", str(target)])
        self.assertEqual(code, 0)
        self.assertEqual(target.read_text(encoding="utf-8").splitlines(), ["id", "7", "8", "9"])

    def test_unknown_column_exits_two(self):
        self.assertEqual(run([str(self.data), "--columns", "owner"]), 2)

    def test_missing_file_exits_one(self):
        self.assertEqual(run([str(Path(self.tmp.name) / "nope.csv")]), 1)
