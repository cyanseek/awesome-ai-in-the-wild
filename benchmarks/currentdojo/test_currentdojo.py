"""Offline cross-checks against the original CurrentDojo CSV."""
import csv
import io
import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

import currentdojo as cd


class CurrentDojoTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (cd.ROOT / "manifest.csv").read_bytes()
        cls.records = list(csv.DictReader(io.StringIO(cls.raw.decode("utf-8-sig"))))
        cls.stored = json.loads((cd.ROOT / "currentdojo.json").read_text(encoding="utf-8"))
        cls.groups = cls.stored["groups"]

    def test_offline_and_stable(self):
        with patch.object(cd, "urlopen", side_effect=AssertionError("Unexpected network access")):
            with patch.object(sys, "argv", ["currentdojo.py", "--offline", "--check"]):
                self.assertEqual(cd.main(), 0)
            self.assertEqual(cd.summarize(self.raw), self.stored)

    def test_hash_failure_does_not_overwrite_output(self):
        with tempfile.TemporaryDirectory() as d:
            inp, out = Path(d) / "manifest.csv", Path(d) / "stats.json"
            inp.write_bytes(self.raw[:-1] + b"!")
            out.write_bytes(b"unchanged")
            p = subprocess.run(
                [sys.executable, "-B", str(cd.ROOT / "currentdojo.py"),
                 "--manifest", str(inp), "--output", str(out)],
                capture_output=True,
            )
            self.assertNotEqual(p.returncode, 0)
            self.assertIn(b"SHA-256 mismatch", p.stderr)
            self.assertEqual(out.read_bytes(), b"unchanged")

    def test_check_rejects_stale_json(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "stale.json"
            out.write_text("{}", encoding="utf-8")
            p = subprocess.run(
                [sys.executable, "-B", str(cd.ROOT / "currentdojo.py"),
                 "--offline", "--check", "--output", str(out)],
                capture_output=True,
            )
            self.assertNotEqual(p.returncode, 0)
            self.assertIn(b"does not match", p.stderr)
            self.assertEqual(out.read_bytes(), b"{}")

    def test_independent_sql_grouping(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("CREATE TABLE runs (p, t, m, id TEXT PRIMARY KEY, ok INT, pct REAL)")
        db.executemany(
            "INSERT INTO runs VALUES (:platform, :task, :model, :public_id, :full_success, :progress_pct)",
            self.records,
        )
        expected = list(db.execute(
            "SELECT p, t, m, COUNT(*), SUM(ok), AVG(ok), AVG(pct) "
            "FROM runs GROUP BY p,t,m ORDER BY p,t,m"
        ))
        keys = ["platform", "task", "model", "n", "full_success", "success_rate", "mean_progress_pct"]
        self.assertEqual(expected, [tuple(g[k] for k in keys) for g in self.groups])
        self.assertEqual(Counter(g["n"] for g in self.groups), {5: 60, 10: 56})
        self.assertEqual(sum(g["n"] for g in self.groups), 860)
        self.assertEqual(len(self.groups), 116)
        self.assertEqual(self.stored["coverage"]["unreported_groups"], 46)

    def test_examples_match_each_group_and_outcome(self):
        index = {r["public_id"]: r for r in self.records}
        ids = set()
        outcomes = Counter()
        for g in self.groups:
            self.assertEqual(g["unit"], "goal" if g["platform"] == "mobile" else "trial")
            for name, flag, count in (
                ("success", 1, g["full_success"]), ("failure", 0, g["n"] - g["full_success"])
            ):
                sample = g["examples"][name]
                self.assertEqual(sample is None, count == 0)
                if sample is None:
                    continue
                ids.add(sample["public_id"])
                outcomes[name] += 1
                row = index[sample["public_id"]]
                self.assertEqual(row["full_success"], str(flag))
                for key in ("platform", "task", "model"):
                    self.assertEqual(row[key], g[key])
                self.assertEqual(sample["url"], cd.BLOB + row["file"])
                self.assertEqual(sample["view"], row["view"])
                self.assertNotIn("substitute", sample["view"])
                for key in ("seconds", "full_seconds", "progress_pct"):
                    self.assertEqual(sample[key], float(row[key]) if row[key] else None)
        self.assertEqual(outcomes, {"success": 82, "failure": 106})
        self.assertEqual(len(ids), 188)

    def test_partial_progress_is_not_full_success(self):
        def get(task):
            return next(g for g in self.groups if g["task"] == task and g["model"] == "GPT-6.3 Astra")
        obstacle = get("Obstacle crossing")
        self.assertEqual((obstacle["full_success"], obstacle["n"]), (2, 5))
        self.assertEqual((obstacle["mean_progress_pct"], obstacle["success_rate"]), (75, 0.4))
        self.assertEqual(get("Screw in bulb")["examples"]["failure"]["progress_pct"], 75)
        self.assertIsNone(get("Paper to bin")["examples"]["failure"])
        self.assertIsNone(get("Pack and pour")["examples"]["success"])
        xylophone = get("Play xylophone")["examples"]["success"]
        self.assertEqual((xylophone["seconds"], xylophone["full_seconds"]), (114.62, 927.38))


if __name__ == "__main__":
    unittest.main()
