"""Offline checks that keep score, completion and label provenance distinct."""
import json
from pathlib import Path
import re
import unittest

import rc


class RobocurveScores(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((Path(__file__).resolve().parents[1]/"docs/robocurve.json").read_bytes())

    def test_cells(self):
        # Read the histogram directly. These tests do not call the generator.
        totals = {}
        cells = {}
        signatures = set()
        for key,b in self.data["batches"].items():
            complete = n = points = labels = 0
            self.assertEqual(len(b["tasks"]),6)
            for task,group in b["tasks"].items():
                scores = [int(k) for k,v in group["score_counts"].items() for _ in range(v)]
                self.assertEqual(len(scores),b["per_task"])
                self.assertTrue(all(0 <= x <= 100 for x in scores))
                actual = dict(n=len(scores),points=sum(scores),complete=scores.count(100),zero=scores.count(0))
                self.assertEqual(actual,self.data["summary"]["tasks"][key][task])
                cells[key,task] = (sum(scores),scores.count(100))
                complete += scores.count(100)
                n += len(scores)
                points += sum(scores)
                labels += group["human_labels"]
                for clip in group["examples"]:
                    self.assertIn(clip["points"],scores)
                    self.assertNotIn(clip["video"],signatures)
                    signatures.add(clip["video"])
            totals[key] = (n,complete,points,labels)
        self.assertEqual(len(signatures),86)
        self.assertEqual(totals, {
            "set-63":(120,2,200,15), "set-62":(36,0,0,13), "set-fable":(36,0,0,5),
            "gpt-tools":(120,31,7885,0), "claude-tools":(120,30,6901,0),
            "codex":(120,111,11678,1), "claude-code":(120,86,10682,4),
            "antigravity":(120,88,10767,3)})
        self.assertEqual(cells["gpt-tools","Stand Up Bottles"],(965,4))
        self.assertEqual(cells["codex","Stand Up Bottles"],(2000,20))
        self.assertEqual(cells["claude-code","Cap Pen"],(1390,3))
        self.assertEqual(cells["antigravity","Cap Pen"],(1335,6))
        for key,(n,complete,points,labels) in totals.items():
            row = self.data["summary"]["totals"][key]
            self.assertEqual((n,complete,points,labels),tuple(row[v] for v in ("n","complete","points","human_labels")))

    def test_no_cross_track_pairs(self):
        rows = self.data["summary"]["within_track"]
        self.assertEqual(len(rows),24)
        self.assertEqual(len({(r["task"],frozenset([r["a"],r["b"]])) for r in rows}),24)
        for r in rows:
            a,b = (self.data["batches"][r[k]] for k in ("a","b"))
            self.assertEqual(a["benchmark"],b["benchmark"])
            self.assertNotEqual(a["benchmark"],"six-easy-tasks-v1")
            self.assertEqual(a["control"],b["control"])
            x,y = (t["tasks"][r["task"]]["score_counts"] for t in (a,b))
            count = lambda vals: sum(k*int(i) for i,k in vals.items())
            if x.get("100",0)==y.get("100",0) or count(x)==count(y):
                result = "tie"
            else:
                result = "agree" if (x.get("100",0)>y.get("100",0))==(count(x)>count(y)) else "reversal"
            self.assertEqual(r["result"],result)
        self.assertCountEqual([x["task"] for x in rows if x["result"]=="reversal"],["Cap Pen","Sort Objects","Cap Pen"])
        self.assertEqual(sum(r["result"]=="tie" for r in rows),5)

    def test_three_recordings(self):
        group = self.data["batches"]["set-63"]["tasks"]["Bottle"]
        self.assertEqual(group["human_labels"],8)
        clips = group["examples"]
        self.assertEqual([r["trial"] for r in clips],list(range(1,21)))
        self.assertEqual([r["trial"] for r in clips if r["points"]==100],[10,17])
        self.assertEqual(sum(x["human_label"] for x in clips),8)
        pick = [clips[k-1] for k in (10,17,1)]
        self.assertEqual([r["human_label"] for r in pick],[False,False,True])
        self.assertEqual([x["video"].split("/")[-2] for x in pick],["02da171d","7bad775e","a4655d86"])
        for lang in ("","zh/"):
            site = Path(__file__).resolve().parents[1]/"docs"/lang/"case"/"bottle-cap"/"index.html"
            html = site.read_text(encoding="utf8")
            self.assertFalse(re.search(r'<(?:video|iframe) [^>]*src="https?://',html))
            self.assertEqual(html.count('class="hit"'),2)
            for row in pick:
                self.assertIn(row["video"]+"#t="+str(rc.STARTS[row["trial"]]),html)
            for row in clips:
                self.assertIn(row["log"],html)
