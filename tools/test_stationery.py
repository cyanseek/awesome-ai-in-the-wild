"""Offline checks for the StationeryBench source links and aggregate."""
from collections import Counter
import csv
import hashlib
import json
import unittest

import stationery as st


class Stationery(unittest.TestCase):
    def test_histogram(self):
        data = st.ARCHIVE.read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(hashlib.sha256(data).hexdigest(),
                         "6defa1fe8992be59399d92630e97898af5c5b13b415f62459fa8f89fff1cc20d")
        trials = Counter()
        for r in csv.DictReader(data.decode().splitlines()):
            trials[r["model"],r["task"]] += int(r["count"])
        self.assertEqual(trials, {(m,"T"+str(i)):20 for i in range(1,6)
                                  for m in ("GPT-6 Astra","MolmoAct2")})
        self.assertEqual(st.counts(), [(20,5,8,4),(20,0,5,0),(20,1,1,1),(20,1,1,1),(20,0,0,0)])

    def test_recordings(self):
        docs = st.ARCHIVE.parent
        cases = {r["id"]:r for r in json.loads((docs/"cases.json").read_bytes())}
        trials = {st.MARKER:[(8,"rig-4_51f90935","give_up",100),(6,"rig-4_be6867a0","done",50),
                             (10,"rig-4_ee404b15","done",100)],
                  st.CLIPS:[(1,"rig-6_61649666","done",75)]}
        for case, items in trials.items():
            self.assertEqual(cases[case]["models"],["GPT-6 Astra"])
            for lang in ("","zh"):
                page = (docs/lang/"case"/case/"index.html").read_text(encoding="utf-8")
                self.assertNotIn("<video", page)
                self.assertIn("stationerybench.csv", page)
                for n,run,tag,points in items:
                    prefix = "https://openai.robocurve.org/stationerybench/runs/"
                    self.assertIn(f'data-take="{n}" data-log="{prefix}transcripts/{run}.html"', page)
                    self.assertIn(f'href="{prefix}videos/{run}.mp4">#{n} · {tag} · {points}</a>', page)
