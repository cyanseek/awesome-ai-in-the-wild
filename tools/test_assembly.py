"""Offline invariants for the Agent as Policy index, recordings and UI."""
from html.parser import HTMLParser
import json
from pathlib import Path
import unittest
from urllib.parse import urlsplit

import assembly


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


class AssemblyTests(unittest.TestCase):
    def test_all_attempts(self):
        wins = [5, 5, 5, 5, 1, 0, 5, 3]
        self.assertEqual([g["wins"] for g in assembly.GROUPS.values()], wins)
        stamps = set()
        missing = set()
        for key, g in assembly.GROUPS.items():
            self.assertEqual(g["n"], 5)
            self.assertEqual([r["trial"] for r in g["rows"]], [1, 2, 3, 4, 5])
            self.assertEqual(g["wins"], sum(r["success"] for r in g["rows"]))
            self.assertEqual(g["with_video"], sum(bool(r["media"]) for r in g["rows"]))
            for row in g["rows"]:
                stamps.add(row["stamp"])
                self.assertTrue(row["source"].endswith(f'#t-t2-{key}-t{row["trial"]:02}'))
                if not row["media"]:
                    missing.add((key, row["trial"]))
                    self.assertFalse(row["success"])
                else:
                    self.assertEqual(set(row["media"]), {"wrist", "top"})
                    self.assertIn(row["arm"], {"left", "right"})
            success_times = [r["minutes"] for r in g["rows"] if r["success"]]
            if success_times:
                self.assertAlmostEqual(g["mean_success_minutes"],
                                       sum(success_times)/len(success_times), delta=0.100001)
            else:
                self.assertIsNone(g["mean_success_minutes"])
        self.assertEqual(len(stamps), 40)
        self.assertEqual(missing, {("fable_high", 5), ("luna_high", 3), ("luna_high", 4)})

    def test_original_media(self):
        raw = [m for g in assembly.GROUPS.values() for r in g["rows"] for m in r["media"].values()]
        other = assembly.DB["episodes"] + assembly.DB["highlights"]
        self.assertEqual(len(raw), 74)
        self.assertEqual(len({m["src"] for m in raw + other}), 80)
        for m in raw + other:
            url = urlsplit(m["src"])
            self.assertEqual(url.scheme, "https")
            self.assertEqual(url.netloc, "huggingface.co" if m in raw else "agent-as-policy-2026.github.io")
            self.assertTrue(url.path.endswith(".mp4"))
            self.assertEqual((url.query, url.fragment), ("", ""))
            self.assertEqual(m["codec"], "avc1")
            self.assertGreater(m["duration_s"], 10)
            self.assertGreater(m["bytes"], 1_000_000)

    def test_time_claims(self):
        astra, opus = [assembly.GROUPS[k] for k in assembly.CODES]
        self.assertEqual((astra["harness"], opus["harness"]), ("Codex CLI", "Claude Code"))
        for g, low, high, mean in ((astra, 7.9, 10.6, 9.2), (opus, 14.4, 31.9, 22.2)):
            self.assertEqual((g["effort"], g["wins"]), ("high", 5))
            times = [r["minutes"] for r in g["rows"]]
            self.assertEqual((min(times), max(times)), (low, high))
            self.assertEqual(g["mean_success_minutes"], mean)
        for zh in (False, True):
            views = assembly.pairings(zh)
            self.assertEqual(len(views), 11)
            self.assertEqual([v["trial"] for v in views["closest"]["views"]], [2, 3])
            self.assertEqual([v["trial"] for v in views["short"]["views"]], [5, 3])
            self.assertEqual([v["key"] for v in views["miss"]["views"]], ["terra_high", "sol_high"])
            self.assertEqual([v["start"] for v in views["grip"]["views"]], [97.79, 178.135])
            for pair in views.values():
                for v in pair["views"]:
                    r = assembly.GROUPS[v["key"]]["rows"][v["trial"]-1]
                    self.assertEqual(r["source"], v["source"])
                    self.assertIn(f'{r["minutes"]:.1f}', v["label"])

    def test_clock_mapping(self):
        for i, ep in enumerate(assembly.DB["episodes"]):
            self.assertEqual(ep["trial"], (5, 3)[i])
            events = assembly.events(ep)
            self.assertEqual(len(events), 8)
            self.assertEqual([events[n]["run_s"] for n in (2, 3, 5, 6)],
                             [r["run_s"] for r in ep["gripper"]])
            for slug, pos, _, _ in assembly.STEPS:
                view = assembly.pairings(False)[slug]["views"][i]
                self.assertEqual(view["src"], ep["src"])
                self.assertEqual(view["start"], events[pos]["video_s"])
                self.assertLess(view["start"], ep["duration_s"])
                self.assertAlmostEqual(view["start"]*view["speed"], events[pos]["run_s"])
                self.assertEqual(2/view["speed"], (2, 1)[i])

    def test_language_pages(self):
        for loc in ("", "zh/"):
            src = (DOCS / loc / "case" / assembly.ID / "index.html").read_text(encoding="utf8")
            parser = Links()
            parser.feed(src)
            self.assertIn('name="referrer" content="no-referrer"', src)
            self.assertEqual(src.count('data-pair="'), 11)
            self.assertEqual(src.count('data-slot="'), 40)
            self.assertEqual(src.count('data-state="missing"'), 3)
            self.assertEqual(src.count('data-camera="w"'), 37)
            self.assertEqual(src.count('data-camera="t"'), 37)
            self.assertIn('id="ap-custom"', src)
            self.assertIn('id="ap-angles"', src)
            self.assertIn('agent-policy.json', src)
            self.assertIn('10.6', src)
            self.assertIn('14.4', src)
            self.assertIn('agent-as-policy/?watch=grip', (DOCS / loc / "index.html").read_text(encoding="utf8"))
            for tag, attrs in parser.tags:
                if tag == "video":
                    self.assertNotIn("src", attrs)
                    self.assertEqual(attrs["preload"], "none")
                self.assertFalse(attrs.get("src", "").startswith("http"))
            data = json.loads(src.split('id="ap-index" type="application/json">')[1].split("</script>")[0])
            self.assertEqual(data, assembly.pairings(bool(loc)))


if __name__ == "__main__":
    unittest.main()
