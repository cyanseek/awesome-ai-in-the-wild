"""Recompute the table 2 comparison from the authors' public data using Python 3.10+.
Only the trial counts, joins, metadata and public references are retained.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
from hashlib import sha256
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import re
import struct
from urllib.parse import urljoin
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
SNAPSHOT = HERE.parents[1] / "docs" / "agent-policy.json"
SITE = "https://agent-as-policy-2026.github.io/"
DATA = "https://huggingface.co/datasets/Agent-as-Policy/agent-as-policy/"
REVISION = "bc7cd0c957528eae309e724970c758906ba54d5e"
RAW = DATA + "raw/" + REVISION + "/"
RESOLVE = DATA + "resolve/" + REVISION + "/"
URLS = dict(trials=SITE + "trials.html", results=SITE + "results.html",
            paper=RAW + "docs/paper_trials.json", videos=RAW + "videos/metadata.csv",
            e1=SITE + "data/viewer/e1.json", e2=SITE + "data/viewer/e2.json")
EXPECT = {"astra_low": 5, "astra_medium": 5, "astra_high": 5, "sol_high": 5,
          "terra_high": 1, "luna_high": 0, "opus5_high": 5, "fable_high": 3}


def check(cond, message):
    if not cond:
        raise ValueError(message)


def load(url):
    with urlopen(url, timeout=25) as r:
        content = r.read(500001)
    check(len(content) <= 500000, "metadata size exceeded")
    return content.decode("utf8")


class Trials(HTMLParser):
    def __init__(self):
        super().__init__()
        self.items = []

    def handle_starttag(self, tag, attributes):
        a = dict(attributes)
        if a.get("data-table") == "table2" and a.get("data-slot"):
            row = {key[5:]:value for key,value in attributes if key.startswith("data-")}
            check(a["id"] == "t-" + row["slot"], "anchor")
            self.items.append(row)


def join(texts):
    trials = Trials()
    trials.feed(texts["trials"])
    cards = trials.items
    check(len(cards) == len({c["slot"] for c in cards}) == len({c["stamp"] for c in cards}) == 40,
          "expected 40 unique trials")
    paper = {r["session_id"][:15]: r for r in json.loads(texts["paper"])
             if r["paper_group"] == "model_comparison"}
    check(len(paper) == 37, "unexpected HF release count")
    videos = defaultdict(dict)
    for r in csv.DictReader(io.StringIO(texts["videos"])):
        if r["session_id"][:15] in paper:
            cam = r["camera"]
            session = r["session_id"]
            check(cam not in videos[session] and cam in ("wrist", "top"), "camera")
            check(r["file_name"] == session + "/" + cam + ".mp4", "camera path")
            check(r["task_role"] == "evaluated" and r["task"] == "twopairs", "task")
            for attr in ("session_id", "model", "task", "effort", "trial", "outcome", "batch"):
                check(r[attr] == paper[session[:15]][attr], "manifest " + attr)
            videos[session][cam] = r
    groups = {}
    for c in cards:
        key, trial = c["slot"].rsplit("-t", 1)
        key = key.removeprefix("t2-")
        check(key in EXPECT and c["trial"] == f"{int(trial)} of 5", "number")
        check(c["outcome"] in ("success", "failure") and c["arm"] == "single", "condition")
        group = groups.setdefault(key, dict(key=key, model=c["model"], harness=c["harness"],
                                            effort=c["effort"], rows=[]))
        check(all(c[x] == group[x] for x in ("model", "harness", "effort")), "same treatment")
        row = dict(trial=int(trial), success=c["outcome"] == "success",
                   minutes=float(c["time"]) if c.get("time") else None,
                   stamp=c["stamp"], source=SITE + "trials.html#t-" + c["slot"],
                   media={})
        group["rows"].append(row)
        p = paper.get(c["stamp"])
        if p is None:
            continue
        session = p["session_id"]
        check(re.fullmatch(r"[0-9]{8}_[0-9]{6}_paper_twopairs_[a-z0-9_]+", session), "session")
        check(p["outcome"] == ("success" if row["success"] else "fail"), "outcome")
        check(p["effort"] == c["effort"], "effort")
        check(re.sub(r"[^a-z0-9]", "", p["model"].lower()) ==
              re.sub(r"[^a-z0-9]", "", c["model"].lower()), "model")
        streams = videos[session]
        check(set(streams) == {"top", "wrist"}, "camera count")
        check(streams["top"]["arms"] == streams["wrist"]["arms"], "arm side")
        row["session"] = session
        row["arm"] = streams["top"]["arms"]
        for cam in ("top", "wrist"):
            f = streams[cam]
            name = "videos/" + f["file_name"]
            row["media"][cam] = dict(src=RESOLVE + name, bytes=int(f["bytes"]))
    for g in groups.values():
        g["rows"].sort(key=lambda row:row["trial"])
        g["n"] = len(g["rows"])
        g["wins"] = sum(r["success"] for r in g["rows"])
        g["with_video"] = sum(bool(r["media"]) for r in g["rows"])
        check(g["n"] == 5 and g["wins"] == EXPECT[g["key"]], "group counts")
    check(sum(g["with_video"] for g in groups.values()) == 37, "linked count")
    return list(groups.values())


def range_bytes(url, first, last):
    """Read MP4 index metadata only. Never consume media on an ignored Range request."""
    headers = {"Range": f"bytes={first}-{last}", "Accept-Encoding":"identity"}
    req = Request(url, headers=headers)
    with urlopen(req, timeout=24) as reply:
        cr = reply.headers.get("Content-Range", "")
        check(reply.status == 206 and cr.startswith(f"bytes {first}-{last}/"), "require Range")
        check(reply.headers.get("Content-Type", "").split(";")[0] == "video/mp4", "require MP4")
        size = int(cr.split("/")[-1])
        buf = reply.read(last-first+1)
        check(len(buf) == last-first+1, "incomplete interval")
        return buf, size


def media_header(url):
    # The source files use a front-loaded moov box. For unknown layouts stop there.
    start, size = range_bytes(url, 0, 39)
    check(start[:8] == b"\0\0\0 ftyp" and start[36:40] == b"moov", "unexpected atom order")
    check(struct.unpack(">I", start[32:36])[0] >= 800, "short moov")
    body, size2 = range_bytes(url, 40, 767)
    check(size == size2, "object changed")
    movie = start + body
    at = movie.index(b"mvhd")
    check(movie[at+4] == 0, "mvhd version")
    scale, ticks = struct.unpack_from(">II", movie, at+16)
    at = movie.index(b"stsd")
    check(movie[at+8:at+12] == b"\0\0\0\1", "sample entries")
    codec = movie[at+16:at+20].decode("ascii")
    check(codec in ("avc1","hvc1","hev1","av01","vp09","mp4v"), "video codec")
    w, h = struct.unpack_from(">HH", movie, at+44)
    check(0 < w <= 4096 and 0 < h <= 4096, "dimensions")
    return dict(bytes=size, codec=codec, width=w, height=h, duration_s=round(ticks/scale, 3))


def fetch_probe(url):
    for _ in range(2):
        try:
            return media_header(url)
        except Exception as exc:
            why = type(exc).__name__
    return {"error": why}


EXTRA = ["twopair-astra-high-8x", "twopair-opus5-8x", "twopair-terra-failure-8x",
         "twopair-sol-8x", "uncut-astra-twopair", "uncut-opus5-twopair"]


def all_urls(groups):
    urls = [SITE + "media/" + name + ".mp4" for name in EXTRA]
    for key in ("terra_high", "fable_high", "astra_high", "opus5_high", "sol_high", "luna_high",
                "astra_low", "astra_medium"):
        g = next(g for g in groups if g["key"] == key)
        for row in g["rows"]:
            urls.extend(v["src"] for v in row["media"].values())
    return urls


class Marks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.marks = {}

    def handle_starttag(self, tag, attrs):
        row = dict(attrs)
        slot = row.get("data-slot","")
        if tag == "a" and slot.startswith("t2-"):
            check(slot not in self.marks, "duplicate result")
            self.marks[slot] = row


def index(groups, texts, headers):
    """Compare the trial cards, result marks, released manifest and media headers."""
    marks = Marks()
    marks.feed(texts["results"])
    check(len(marks.marks) == 40, "result count")
    by_key = {g["key"]:g for g in groups}
    # Keep the published means. The one-decimal trial details support a
    # cross-check, but may not reproduce the last digit.
    table = texts["results"].split('id="models-table2"', 1)[1].split("</table>", 1)[0]
    seen = set()
    for line in table.split("</tr>"):
        slots = re.findall(r'data-slot="t2-([a-z0-9_]+)-t[0-9]{2}"', line)
        if not slots:
            continue
        key = slots[0]
        check(slots == [key] * 5 and key not in seen, "unexpected table row")
        seen.add(key)
        g = by_key[key]
        fraction, = re.findall(r'<span class="agp-frac">([0-9]+/[0-9]+)</span>', line)
        check(fraction == f'{g["wins"]}/{g["n"]}', "table success count")
        value = re.findall(r'<span class="agp-stat">([^<]+)</span>', line)[0]
        minutes = None if value == "no successful trial" else float(value)
        times = [r["minutes"] for r in g["rows"] if r["success"]]
        check((minutes is None) == (len(times) == 0), "time denominator")
        if times:
            check(abs(sum(times)/len(times) - minutes) <= 0.100001, "time mismatch")
        g["mean_success_minutes"] = minutes
    check(seen == set(by_key), "missing model row")
    missing = set()
    for g in groups:
        for row in g["rows"]:
            slot = f't2-{g["key"]}-t{row["trial"]:02d}'
            mark = marks.marks[slot]
            check(mark["data-model"] == g["model"] and mark["data-harness"] == g["harness"], slot)
            check(mark["data-outcome"] == ("success" if row["success"] else "failure"), slot)
            check(urljoin(SITE, mark["href"]) == row["source"], slot)
            check((float(mark["data-time"]) if mark["data-time"] else None) == row["minutes"], slot)
            row["report"] = mark["data-agent"]
            if not row["media"]:
                missing.add(slot)
            for media in row["media"].values():
                info = headers[media["src"]]
                check(info["bytes"] == media["bytes"] and info["codec"] == "avc1", slot)
                media.update(info)
    check(missing == {"t2-fable_high-t05", "t2-luna_high-t03", "t2-luna_high-t04"}, "missing video")
    # The short clips show these unique rounded times in the caption. Their edit
    # clocks are independent of the longer videos and cannot be interchanged.
    clips = []
    for name, key, real in zip(EXTRA, ("astra_high", "opus5_high", "terra_high", "sol_high"),
                               (7.9, 14.4, 22.1, 9.1)):
        path = "media/" + name + ".mp4"
        caption = texts["results"].split(path,1)[1][:2700]
        check(f"{real} min" in caption and "8x" in caption, name)
        row, = [r for r in by_key[key]["rows"] if r["minutes"] == real]
        clips.append(dict(key=key, trial=row["trial"], src=SITE+path, speed=8,
                          match="model and unique rounded time", **headers[SITE + path]))

    episodes = []
    for slug, key in (("e1","astra_high"), ("e2","opus5_high")):
        obj = json.loads(texts[slug])
        trial = obj["trial"]["k"]
        g = by_key[key]
        row = g["rows"][trial-1]
        agent = obj["agent"]
        check(obj["outcome"]["audited"] == "success" and row["success"], slug)
        check(all(g[k] == agent[k] for k in ("model","harness","effort")), "episode setup")
        check(row["minutes"] == min(r["minutes"] for r in g["rows"]), "selected success")
        top = obj["video"]["top"]
        mapping = top["time_map"]
        speed = mapping["speed"]
        url = urljoin(SITE, top["src"])
        check(top["video_duration_s"] == headers[url]["duration_s"], "episode duration")
        check(top["speed"] == speed and top["encoded_from_s"] == mapping["encoded_from_s"], slug)

        def point(t):
            video_t = round((t - mapping["encoded_from_s"]) / speed, 3)
            check(0 <= video_t <= top["video_duration_s"], "seek beyond encoded video")
            return dict(run_s=t, video_s=video_t)

        for t, video_t in mapping["anchors"]:
            check(point(t)["video_s"] == video_t, "episode time map")
        chapters = [point(c["t"]) for c in obj["chapters"]]
        steps = [r for r in obj["events"] if r["type"] == "robot"]
        grips = [dict(action=r["target"]["action"], **point(r["t"])) for r in steps if r["cmd"]=="gripper"]
        check([v["action"] for v in grips] == ["close","open","close","open"], "gripper events")
        check(len(chapters) == 6 and all(grips[a]["run_s"] == chapters[b]["run_s"]
                                         for a,b in ((0,2),(2,4))), "chapter markers")
        errors = [dict(code=r["res"]["error_code"], **point(r["t"])) for r in steps if not r["ok"]]
        episodes.append(dict(key=key, trial=trial, source=URLS[slug], src=url, speed=speed, **headers[url],
                             chapters=chapters, gripper=grips, errors=errors))
    return dict(title="Agent as Policy for Robotic Manipulation", table=2,
                results=SITE+"results.html#models-table2", trials=URLS["trials"],
                paper="https://arxiv.org/abs/2609.12541v4", dataset=DATA + "tree/" + REVISION,
                metadata=URLS["videos"], manifest=URLS["paper"],
                dataset_license="https://creativecommons.org/licenses/by/4.0/",
                groups=groups, highlights=clips, episodes=episodes)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--media", action="store_true", help="check 80 remote video headers too")
    args = p.parse_args()
    saved = json.loads(SNAPSHOT.read_bytes())
    with ThreadPoolExecutor(max_workers=4) as pool:
        texts = dict(zip(URLS, pool.map(load, URLS.values())))
    expected = json.loads((HERE / "sources.json").read_bytes())
    for key, text in texts.items():
        check(sha256(text.encode()).hexdigest() == expected[key], "source changed: " + key)
    groups = join(texts)
    links = all_urls(groups)
    check(len(set(links)) == len(links) == 80, "expected 80 video addresses")
    items = [m for g in saved["groups"] for r in g["rows"] for m in r["media"].values()]
    items.extend(saved["highlights"] + saved["episodes"])
    fields = ["bytes", "codec", "width", "height", "duration_s"]
    headers = {m["src"]: {k:m[k] for k in fields} for m in items}
    check(set(links) == set(headers), "unmatched links")
    if args.media:
        with ThreadPoolExecutor(max_workers=4) as pool:
            for address, info in zip(links, pool.map(fetch_probe, links)):
                check(headers[address] == info, "metadata mismatch: " + address)
        print("Checked 80 remote MP4 headers.")
    check(index(groups, texts, headers) == saved, "published data differ")
    print("40 trials, 29 successes, 37 with both views. Three missing recordings retained.")
    print("Checked all trial links and times against the six source documents.")


if __name__ == "__main__":
    main()
