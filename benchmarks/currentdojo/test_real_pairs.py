#!/usr/bin/env python3
"""Offline reference enumeration for real_pairs.json. No imports from the generator."""
import argparse
import csv
import hashlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "manifest.csv"
REPORT = ROOT / "real_pairs.json"
REVISION = "1e334f65838229c17a60f77f70b83b1a4345b259"
DIGEST = "e9652ddc8b71b47d9f754f76c4dfa32b3d0753d5838110f9f459729f284eaf18"
BLOB = f"https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings/blob/{REVISION}/"
CLASS = {(1, 1): "agree", (0, 0): "agree", (0, 1): "reverse", (1, 0): "reverse",
         (0.5, 0): "progress_tie", (0.5, 1): "progress_tie",
         (0, 0.5): "completion_tie", (1, 0.5): "completion_tie", (0.5, 0.5): "both_tie"}
KINDS = sorted(set(CLASS.values()))
RULES = ("progress", "completion", "uniform")


def mean(xs):
    return sum(xs, Q(0)) / len(xs)


def scores(rows):
    return [mean([Q(row[k]) for row in rows]) for k in ("progress_pct", "full_success")]


def weight(a, b):
    return Q(1, 2) if a == b else int(a > b)


def merge(items):
    keys = set().union(*items)
    return {k: mean([item.get(k, 0) for item in items]) for k in keys}


def decode(columns, array):
    if len(columns) != len(array) or len(set(columns)) != len(columns):
        raise ValueError("Bad table width or duplicate columns")
    return dict(zip(columns, array))


def reference_pair(a, b, cases):
    # Recompute both training sets by literal exclusion. No subtraction of group totals.
    splits = []
    for group in (a, b):
        splits.append([(row, scores([x for x in group if x is not row])) for row in group])
    sums = Counter()
    n = len(a) * len(b)
    for x, left in splits[0]:
        for y, right in splits[1]:
            p, c = [weight(l, r) for l, r in zip(left, right)]
            why = CLASS[p, c]
            successes = [int(x["full_success"]), int(y["full_success"])]
            progress = [Q(x["progress_pct"]), Q(y["progress_pct"])]
            chosen = {}
            for rule, w in zip(RULES, (p, c, Q(1, 2))):
                chosen[rule] = successes[0] * w + successes[1] * (1-w)
                sums[rule] += chosen[rule]
                sums[rule + "_pct"] += progress[0] * w + progress[1] * (1-w)
            d = chosen["completion"] - chosen["progress"]
            direction = "positive" if d > 0 else "negative" if d < 0 else "zero"
            sums["delta"] += d
            sums[why] += 1
            sums["delta_" + why] += d
            sums[why, direction] += 1
            sums["progress_ties"] += p == Q(1, 2)
            sums["completion_ties"] += c == Q(1, 2)
            sums["changes"] += p != c
            sums["mass_moved"] += abs(p-c)
            if "substitute" not in (x["view"] + y["view"]).lower():
                cases.setdefault((why, direction), (x, y, left, right, d))
    return {k: Q(v, n) for k, v in sums.items()}


def reference_task(train, held, candidates):
    # A model wins if no other candidate strictly beats it.
    p, c = [[m for m in candidates if all(train[m][i] >= train[t][i] for t in candidates)]
            for i in range(2)]
    s = dict(changes=int(p != c), progress_ties=int(len(p) > 1), completion_ties=int(len(c) > 1))
    for rule, winners in zip(RULES, (p, c, candidates)):
        s[rule] = mean([held[m][1] for m in winners])
        s[rule + "_pct"] = mean([held[m][0] for m in winners])
    s.update(delta=s["completion"] - s["progress"],
             progress_minus_uniform=s["progress"] - s["uniform"],
             completion_minus_uniform=s["completion"] - s["uniform"])
    return p, c, s


class Verify(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw = MANIFEST.read_bytes()
        if hashlib.sha256(raw).hexdigest() != DIGEST:
            raise ValueError("Unexpected CSV")
        cls.report = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.data = defaultdict(lambda: defaultdict(list))
        rows = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
        for row in sorted(rows, key=lambda r: r["public_id"]):
            cls.data[row["platform"], row["task"]][row["model"]].append(row)
        cls.full = {k: {m: scores(g) for m, g in groups.items()} for k, groups in cls.data.items()}

    def compare(self, got, expected, path="report"):
        if isinstance(expected, dict):
            self.assertEqual(set(got), set(expected), path)
            for k, v in expected.items():
                self.compare(got[k], v, path + "." + str(k))
        elif isinstance(expected, list):
            self.assertEqual(len(got), len(expected), path)
            for a, b in zip(got, expected):
                self.compare(a, b, path)
        elif isinstance(expected, Q):
            self.assertAlmostEqual(got, float(expected), delta=6e-13, msg=path)
        else:
            self.assertEqual(got, expected, path)

    def test_source_and_coverage(self):
        d = self.report
        self.compare(d["source"], dict(revision=REVISION, manifest_sha256=DIGEST,
                                      manifest_page=BLOB + "manifest.csv"))
        self.assertEqual(d["records"], sum(len(g) for t in self.data.values() for g in t.values()))
        models = {m for groups in self.data.values() for m in groups}
        platforms = {p for p, _ in self.data}
        self.assertEqual(set(d["platforms"]), platforms)
        self.compare(d["coverage"], {m: {p: sum(m in g for (q, _), g in self.data.items() if p == q)
                                         for p in platforms} for m in models})

    def check_scope(self, summary, items):
        s = Counter(merge([item[0] for item in items]))
        orders = sum((item[1] for item in items), Counter())
        proportions = {k: mean([Q(o[k], sum(o.values())) for _, o, _ in items]) for k in KINDS}
        proportions["strict"] = 1 - sum(v for k, v in proportions.items() if "tie" in k)
        reasons = {k: dict(share=s[k], delta=s["delta_" + k],
                           **{d: s[k, d] for d in ("positive", "negative", "zero")})
                   for k in KINDS}
        self.assertEqual(sum(v["delta"] for v in reasons.values()), s["delta"])
        self.compare(summary, dict(tasks=len(items), pairs=sum(orders.values()),
                     folds=sum(item[2] for item in items),
                     orders=dict(strict=orders["agree"] + orders["reverse"],
                                 **{k: orders[k] for k in KINDS}),
                     order_share=proportions, completion={r: s[r] for r in RULES},
                     progress_pct={r: s[r + "_pct"] for r in RULES}, reasons=reasons,
                     delta=s["delta"], changes=s["changes"], mass_moved=s["mass_moved"],
                     progress_ties=s["progress_ties"], completion_ties=s["completion_ties"],
                     progress_minus_uniform=s["progress"] - s["uniform"],
                     completion_minus_uniform=s["completion"] - s["uniform"]))

    def test_all_row_splits(self):
        d = self.report
        cases, by_task = {}, {}
        self.assertEqual([(t["platform"], t["task"]) for t in d["tasks"]], sorted(self.data))
        for t in d["tasks"]:
            key = t["platform"], t["task"]
            groups, full = self.data[key], self.full[key]
            self.assertEqual(t["unit"], "goal" if key[0] == "mobile" else "trial")
            self.assertEqual({r["file"].split("/")[-2] for g in groups.values() for r in g},
                             {t["task_id"]})
            self.compare(t["models"], {m: dict(n=len(g), progress_pct=full[m][0],
                                                completion=full[m][1]) for m, g in groups.items()})
            pairs = list(combinations(sorted(groups), 2))
            self.assertEqual(len(t["pairs"]), len(pairs))
            results, orders, folds = [], Counter(), 0
            for (a, b), arr in zip(pairs, t["pairs"]):
                row = decode(d["pair_columns"], arr)
                order = CLASS[tuple(weight(x, y) for x, y in zip(full[a], full[b]))]
                n = len(groups[a]) * len(groups[b])
                expected = reference_pair(groups[a], groups[b], cases)
                self.assertEqual(expected["uniform"], (full[a][1] + full[b][1]) / 2)
                results.append(expected)
                orders[order] += 1
                folds += n
                columns = [*RULES, "delta", "progress_ties", "completion_ties", "changes",
                           "mass_moved", *KINDS, "delta_reverse", "delta_progress_tie",
                           "delta_completion_tie"]
                self.compare(row, dict(a=a, b=b, order=order, folds=n,
                                       **{k: expected.get(k, 0) for k in columns}), str(key))
            by_task[key] = merge(results), orders, folds
            self.check_scope(t["summary"], [by_task[key]])
        for p, summary in d["platforms"].items():
            self.check_scope(summary, [v for (q, _), v in by_task.items() if p == q])
        self.check_scope(d["overall"], list(by_task.values()))
        self.assertEqual(len(cases), len(d["examples"]))
        for e in d["examples"]:
            x, y, left, right, delta = cases.pop((e["reason"], e["direction"]))
            self.compare(e["delta"], delta)
            for row, train, name in [(x, left, "a"), (y, right, "b")]:
                key = row["platform"], row["task"]
                self.assertEqual((e["platform"], e["task"]), key)
                self.compare(e[name], dict(model=row["model"], public_id=row["public_id"],
                    url=BLOB + row["file"], view=row["view"], train_progress_pct=train[0],
                    train_completion=train[1], train_n=len(self.data[key][row["model"]])-1,
                    progress_pct=Q(row["progress_pct"]), full_success=int(row["full_success"])))

    def test_all_task_splits(self):
        out = self.report["leave_task_out"]
        cover = Counter(m for t in self.data.values() for m in t)
        common = sorted(m for m, n in cover.items() if n == len(self.data))
        self.assertTrue(out["available"])
        self.assertEqual(out["models"], common)
        self.assertEqual(out["tasks"], len(self.data))
        self.assertEqual([(f["platform"], f["task"]) for f in out["folds"]], sorted(self.data))
        totals = {m: [sum(t[m][i] for t in self.full.values()) for i in range(2)] for m in common}
        results = {}
        for fold in out["folds"]:
            key = fold["platform"], fold["task"]
            test = self.full[key]
            train = {m: [(totals[m][i] - test[m][i]) / (len(self.data)-1) for i in range(2)]
                     for m in common}
            self.compare(fold["train"], train)
            p, c, s = reference_task(train, test, common)
            self.assertEqual((fold["progress_pick"], fold["completion_pick"]), (p, c))
            self.compare(fold["scores"], s)
            pairs = list(combinations(common, 2))
            self.assertEqual(len(fold["pairs"]), len(pairs))
            metrics = []
            for pair, arr in zip(pairs, fold["pairs"]):
                p, c, stats = reference_task(train, test, pair)
                metrics.append(stats)
                self.compare(decode(out["pair_columns"], arr),
                             dict(a=pair[0], b=pair[1], progress_pick=p, completion_pick=c,
                                  **{k: stats[k] for k in (*RULES, "delta", "progress_pct",
                                                           "completion_pct", "uniform_pct")}))
            self.compare(fold["pair_mean"], merge(metrics))
            results[key] = s, merge(metrics)
        self.assertEqual(set(out["platforms"]), {p for p, _ in self.data})
        for platform, got in [(None, out["overall"]), *out["platforms"].items()]:
            subset = [v for (p, _), v in results.items() if platform is None or p == platform]
            self.compare(got, dict(tasks=len(subset), scores=merge([x for x, _ in subset]),
                                   pair_mean=merge([y for _, y in subset])))

    def test_offline_cli(self):
        command = [sys.executable, "-B", str(ROOT / "real_pairs.py")]
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            target = Path(tmp) / "report.json"
            bad = Path(tmp) / "bad.csv"
            bad.write_bytes(b"not the pinned manifest")
            target.write_bytes(b"keep")
            for path, extra, message in [(bad, [], b"SHA-256 mismatch"),
                                         (MANIFEST, ["--check"], b"results differ")]:
                run = subprocess.run(command + ["--manifest", str(path), "--output", str(target)]
                                     + extra, capture_output=True)
                self.assertNotEqual(run.returncode, 0)
                self.assertIn(message, run.stderr)
                self.assertEqual(target.read_bytes(), b"keep")
            subprocess.run(command + ["--manifest", str(MANIFEST), "--output", str(REPORT),
                                      "--check"], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    parser.add_argument("--output", type=Path, default=REPORT)
    args = parser.parse_args()
    MANIFEST, REPORT = args.manifest, args.output
    unittest.main(argv=[__file__], verbosity=2)
