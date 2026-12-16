"""Offline checks for generated pages, machine-readable results and source links."""
from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
import sys
import unittest
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT/"docs"
CASES = json.loads((ROOT/"data/cases.json").read_text(encoding="utf8"))


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = set()

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if "id" in fields:
            if fields["id"] in self.ids:
                raise ValueError("duplicate id "+fields["id"])
            self.ids.add(fields["id"])
        for field in ("src", "href"):
            if field in fields:
                self.links.add(fields[field])


class CatalogueTest(unittest.TestCase):
    def test_local_routes(self):
        pages = list(DOCS.rglob("index.html"))
        self.assertEqual(len(pages),2*(len(CASES)+4))
        for path in pages:
            with self.subTest(page=path):
                parser = Links()
                parser.feed(path.read_text(encoding="utf8"))
                for link in parser.links:
                    parsed = urlsplit(link)
                    if parsed.scheme:
                        self.assertEqual(parsed.scheme,"https")
                        continue
                    dest = (path.parent/parsed.path).resolve() if parsed.path else path
                    if dest.is_dir():
                        dest = dest/"index.html"
                    self.assertTrue(dest.is_relative_to(DOCS) and dest.is_file(),link)
                    if dest == path and parsed.fragment:
                        self.assertIn(parsed.fragment,parser.ids)
                if path.parent in [DOCS,DOCS/"zh"]:
                    for case in CASES:
                        self.assertIn(case["id"],parser.ids)
                        self.assertIn(case["source"],parser.links)

    def test_feeds(self):
        for path in (DOCS/"feed.xml",DOCS/"zh/feed.xml"):
            entries = ET.parse(path).findall("{http://www.w3.org/2005/Atom}entry")
            self.assertEqual(len(entries),len(CASES))
        site = ET.parse(DOCS/"sitemap.xml")
        self.assertEqual(len(site.getroot()),2*(len(CASES)+4))

    def test_cli(self):
        def search(*args):
            return json.loads(subprocess.check_output([sys.executable,str(ROOT/"tools/search.py"),"--json",*args]))
        self.assertEqual(search(),CASES)
        self.assertIn("keyboard",[x["id"] for x in search("键盘","--category","audio")])
        self.assertTrue(all("claude" in " ".join(x["models"]).lower() for x in search("--model","Claude")))
        self.assertEqual(search("--model","nonexistent"),[])

    def test_source_outcomes(self):
        db = json.loads((DOCS/"currentdojo.json").read_text(encoding="utf8"))
        links = Links()
        links.feed((DOCS/"robots/index.html").read_text(encoding="utf8"))
        for record in db["groups"]:
            self.assertIn(record["task_id"],links.ids)
            for sample in record["examples"].values():
                if sample:
                    self.assertIn(sample["url"],links.links)


if __name__=="__main__":
    unittest.main()
