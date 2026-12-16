"""Offline invariants for the clips and their source attribution."""
import json
from html import unescape
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
CASES = {x["id"]: x for x in json.loads((ROOT / "data/cases.json").read_text(encoding="utf8"))}


class Watch(unittest.TestCase):
    def test_answers_and_video(self):
        for prefix in ("", "zh"):
            home = (DOCS / prefix / "index.html").read_text(encoding="utf8")
            self.assertIn('data-episode="glass">', home)
            self.assertIn('<div class="answers">', home)
            self.assertNotIn("<iframe", home)
            self.assertIn("controls muted loop playsinline", home)
            self.assertIn('data-show="miss"', home)
            page = (DOCS / prefix / "case/cup-video/index.html").read_text(encoding="utf8")
            raw = re.search(r'<script type="application/ld\+json">(.*?)</script>', page).group(1)
            video = json.loads(raw)["mainEntity"]
            self.assertEqual(video["@type"], "VideoObject")
            self.assertEqual(video["duration"], "PT7S")
            self.assertIn("creativecommons.org/licenses/by/4.0", video["license"])
            for key in ("contentUrl", "thumbnailUrl"):
                media = DOCS / "clips" / video[key].split("/")[-1]
                self.assertTrue(media.is_file())
                self.assertIn(media.name, page)

    def test_official_players_and_originals(self):
        home = unescape((DOCS / "index.html").read_text(encoding="utf8"))
        players = re.findall(r'data-player="([^"]+)"', home)
        self.assertEqual(len(players), 6)
        originals = [url for c in CASES.values() for url in (c["source"], *c["more"].values())]
        for url in players:
            self.assertTrue(url.startswith("https://player.bilibili.com/player.html?bvid="))
            self.assertIn("&muted=1&danmaku=0&t=", url)
            video_id = url.split("bvid=")[1].split("&")[0]
            self.assertTrue(any(video_id in u and u in home for u in originals))

    def test_search_aliases(self):
        for phrase, slug in [("碎纸还原", "shredder"), ("听键盘", "poetry-clip"),
                             ("white paper", "movie"), ("geolocation", "four-photos")]:
            out = subprocess.check_output([sys.executable, ROOT / "tools/search.py", "--json", phrase])
            self.assertIn(slug, [x["id"] for x in json.loads(out)])


    def test_comparison_and_share_targets(self):
        for lang in ("", "zh"):
            home = (DOCS / lang / "index.html").read_text(encoding="utf8")
            self.assertIn('href="compare/"', home)
            links = re.findall(r'class="shareclip" href="case/([a-z-]+)/\?clip=([a-z]+)"', home)
            self.assertEqual(len(set(links)), 7)
            for slug, clip in links:
                detail = (DOCS / lang / "case" / slug / "index.html").read_text(encoding="utf8")
                self.assertIn('data-episode="' + clip + '"', detail)
            page = (DOCS / lang / "compare/index.html").read_text(encoding="utf8")
            self.assertEqual(page.count('<dd class="high">'), 5)
            self.assertEqual(page.count("<dd>—</dd>"), 1)
            for slug in ("apple-transfer", "toaster-loading"):
                self.assertIn(CASES[slug]["more"]["Astra miss"], page)
