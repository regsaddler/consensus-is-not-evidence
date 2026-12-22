import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import trace_sources as app

ROOT = Path(__file__).resolve().parents[1]


def example(name):
    return app.load(ROOT / "examples" / (name + ".json"))


class LineageTests(unittest.TestCase):
    def test_one_origin_through_diamond(self):
        result = app.trace(example("echo"))
        self.assertEqual(result["roots"], {"bulletin": ["ada", "ben", "cam", "dev", "eve"]})
        self.assertEqual(result["status"], "ONE_DECLARED_ROOT")
        self.assertEqual(result["reports"], 5)

    def test_separate_not_independent(self):
        data = example("separate")
        self.assertEqual(data["reports"], example("echo")["reports"])
        result = app.trace(data)
        self.assertEqual(result["status"], "DISJOINT_AS_DECLARED")
        self.assertEqual(len(result["roots"]), 5)
        self.assertIs(result["independence_established"], False)

    def test_shared_and_disjoint(self):
        data = example("separate")
        data["sources"]["feed"] = ["radio"]
        data["sources"]["unused"] = None
        result = app.trace(data)
        self.assertEqual(result["status"], "SHARED_ROOTS")
        self.assertEqual(result["roots"]["radio"], ["ada", "ben"])
        data["reports"] = {"ada": "feed"}
        self.assertEqual(app.trace(data)["status"], "ONE_REPORT")

    def test_gap_on_one_branch(self):
        result = app.trace(example("gap"))
        self.assertEqual(result["gaps"], {"ben": ["feed"], "cam": ["feed"]})
        self.assertEqual(result["roots"], {"radio": ["ada", "cam"]})
        self.assertEqual(result["status"], "INCOMPLETE")

    def test_invalid_graph(self):
        for patch in [{"ghost": ["ghost"]}, {"feed": ["digest"]}, {"a": ["b"]},
                      {"feed": [None]}, {"map": "feed"}, {"map": ["radio", "radio"]}]:
            data = example("echo")
            data["sources"].update(patch)
            with self.assertRaises(ValueError, msg=str(patch)):
                app.trace(data)

    def test_reject_missing_report_source_and_schema_drift(self):
        for patch in [{"reports": {}}, {"reports": {"ada": "lost"}},
                      {"sources": None}, {"extra": "more"}]:
            with self.assertRaises(ValueError):
                app.trace(example("echo") | patch)

    def test_human_summary(self):
        run = subprocess.run([sys.executable, "-IB", "trace_sources.py", "examples/echo.json"],
                             cwd=ROOT, capture_output=True, text=True, timeout=10, check=True)
        self.assertIn("reports: 5 | declared roots: 1", run.stdout)
        self.assertIn("Neither accuracy nor independence is established.", run.stdout)

    def test_cli(self):
        for name, code in [("echo", 0), ("separate", 0), ("gap", 1), ("missing", 2)]:
            run = subprocess.run([sys.executable, "-IB", "trace_sources.py", "--json",
                                  f"examples/{name}.json"], cwd=ROOT,
                                 capture_output=True, text=True, timeout=10)
            self.assertEqual(run.returncode, code)
            if code != 2:
                self.assertEqual(json.loads(run.stdout), app.trace(example(name)))
            else:
                self.assertEqual(run.stdout, "")

    def test_duplicate_fields(self):
        self.reject_bytes(b'{"claim": {"x": 1, "x": 2}}')

    def reject_bytes(self, raw):
        with TemporaryDirectory() as d:
            path = Path(d) / "case.json"
            path.write_bytes(raw)
            with self.assertRaises(ValueError):
                app.load(path)

    def test_input_limits(self):
        self.reject_bytes(b" " * app.MAX_BYTES + b"{}")
        self.reject_bytes(b"\xff")
        for value in ["bad\n", "A", "a" * 49, "x/y", 1, None]:
            with self.assertRaises(ValueError):
                app.label(value)
        with self.assertRaises(ValueError):
            app.mapping({f"x{i}": [] for i in range(129)})
