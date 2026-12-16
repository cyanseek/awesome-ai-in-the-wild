"""Recount two Robocurve releases from one saved public runs page. Python 3.10+.

No network, model calls or evaluation of third-party code. The snapshot contains
counts, grade categories, integer scores and selected links, never raw logs.
"""
from __future__ import annotations

import argparse
from collections import Counter
from decimal import Decimal
import hashlib
from html.parser import HTMLParser
import itertools
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
SNAPSHOT = HERE.parents[1] / "docs/robocurve.json"
SOURCE = "https://robocurve.org/all-runs/"
HOST = "https://runs.robocurve.org"
TIER = "robodojo-rc-tier-1"
DIRECT = "robodojo-rc-coding-agent"
SET = "six-easy-tasks-v1"
OBJECTS = ("Cap Pen", "Stand Up Bottles", "Sort Objects", "Stack Bowls",
           "Pack And Pour Fruit", "Store In Safe")
EASY = ("Bottle", "Envelope", "Backpack", "Container", "Ziplock", "Padlock")
# suite, model ID, published batch ID, trials per task, mode
BATCHES = {
    "gpt-tools": (TIER, "gpt-6.2-astra", "gpt-6.2-astra-ultrafast-high-2026-11-17", 20, "ultrafast"),
    "claude-tools": (TIER, "claude-fable-5-2", "claude-fable-5-2-high-2026-11-09", 20, "fast"),
    "codex": (DIRECT, "codex-gpt-6.2-astra", "coding-agent-codex-2026-11-20", 20, "ultrafast"),
    "claude-code": (DIRECT, "claude-code-fable-5-2", "coding-agent-claude-code-2026-11-20", 20, "fast"),
    "antigravity": (DIRECT, "antigravity-gemini-4-neon-robotics", "coding-agent-antigravity-2026-11-22", 20, "standard"),
    "set-63": (SET, "codex-gpt-6.3-astra", "six-easy-tasks-codex-gpt-6-3-astra-2026-12-11", 20, "fast"),
    "set-62": (SET, "codex-gpt-6.2-astra", "six-easy-tasks-codex-2026-11-22", 6, "ultrafast"),
    "set-fable": (SET, "claude-code-fable-5-2", "six-easy-tasks-claude-code-2026-11-23", 6, "fast"),
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(value):
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode()).hexdigest()


class PublishedTable(HTMLParser):
    def __init__(self):
        super().__init__()
        self.content = []
        self.reading = False

    def handle_starttag(self, tag, attrs):
        if tag == "script" and dict(attrs).get("id") == "runs-data":
            require(dict(attrs).get("type") == "application/json", "expected data, not executable script")
            self.reading = True

    def handle_endtag(self, tag):
        if tag == "script":
            self.reading = False

    def handle_data(self, data):
        if self.reading:
            self.content.append(data)


def decode(page):
    parser = PublishedTable()
    parser.feed(page)
    parser.close()
    require(len(parser.content) == 1, "expected one runs-data table")
    table = json.loads(parser.content[0], parse_float=Decimal)
    names, n = table["fields"], table["count"]
    require(len(set(names)) == len(names) == len(table["columns"]), "ambiguous fields")
    columns = []
    for col in table["columns"]:
        values = col.get("values")
        if values is None:
            values = col["dictionary"]
            require(all(type(i) is int and 0 <= i < len(values) for i in col["indices"]), "invalid code")
            values = [values[i] for i in col["indices"]]
        require(len(values) == n, "column length")
        columns.append(values)
    return table["origins"], [dict(zip(names, r)) for r in zip(*columns)]


def valid_link(url, suffix):
    z = urlsplit(url)
    return (z.scheme == "https" and z.netloc == "runs.robocurve.org" and
            re.fullmatch(r"/[0-9A-Za-z/._-]+", z.path) and z.path.endswith(suffix)
            and ".." not in z.path and not z.query and not z.fragment)


def link(origins, field, suffix):
    pos, path = field
    require(type(pos) is int and 0 <= pos < len(origins) and origins[pos] == HOST, "origin")
    url = HOST + path
    require(valid_link(url, suffix), "unexpected run URL")
    return url


def collect(origins, rows):
    result, seen, logs, media = {}, set(), set(), set()
    audit = []
    for code, (suite, model, batch, n, mode) in BATCHES.items():
        selected = [r for r in rows if r["source"] == batch]
        tasks = EASY if suite == SET else OBJECTS
        require(len(selected) == len(tasks)*n, f"{code}: batch size")
        control = "end-effector" if suite == TIER else "direct"
        groups = {}
        for r in selected:
            task, trial = r["task"], r["trial"]
            require(task in tasks and type(trial) is int and 1 <= trial <= n, "task or trial")
            require((r["benchmark"], r["model"], r["effort"], r["mode"], r["control"]) ==
                    (suite, model, "high", mode, control), f"{code}: condition changed")
            require(r["id"] and r["id"] not in seen and r["replacement"] is False, "duplicate or replaced")
            seen.add(r["id"])
            require(r["grading"] in ("Autograded", "Human-labeled"), "grading")
            require(type(r["score"]) in (int, Decimal), "non-numeric score")
            value = Decimal(r["score"])*100
            require(0 <= value <= 100 and value == int(value), "score precision")
            if suite == SET:
                require(value in (0, 100), "nonbinary SET score")
            expected = "complete" if value == 100 else "zero" if value == 0 else "partial"
            require(expected == r["outcome"], "grade and published outcome disagree")
            log = link(origins, r["log"], ".html")
            require(len(r["videos"]) == 1, "camera count")
            video = link(origins, r["videos"][0]["url"], ".mp4")
            require(log not in logs and video not in media, "duplicate link")
            logs.add(log)
            media.add(video)
            record = dict(trial=trial, points=int(value), human_label=r["grading"] == "Human-labeled",
                          video=video, log=log)
            audit.append([code, task, trial, r["id"], record])
            group = groups.setdefault(task, {})
            require(trial not in group, "duplicate task and trial")
            group[trial] = record
        tests = {}
        for task in tasks:
            ordered = [groups[task][i+1] for i in range(n)]
            # Two outcomes by default, and every bottle attempt for the 6.3 view.
            examples, marks = [], set()
            for r in ordered:
                full = r["points"] == 100
                if (code == "set-63" and task == "Bottle") or full not in marks:
                    examples.append(r)
                marks.add(full)
            tests[task] = dict(score_counts=dict(sorted(Counter(str(r["points"]) for r in ordered).items())),
                               human_labels=sum(r["human_label"] for r in ordered), examples=examples)
        result[code] = dict(benchmark=suite, model=model, source=batch, per_task=n,
                            effort="high", mode=mode, control=control, tasks=tests)
    return dict(source=SOURCE, selected_rows_sha256=digest(sorted(audit)), batches=result)

PIN = "b7b76a23fa46b13508df820b0457c24163b6911132a5b2f05f6bb60e1f0bc5da"


def counts(group, n, binary=False):
    data = group["score_counts"]
    require(isinstance(data, dict) and data, "empty distribution")
    require(all(re.fullmatch(r"0|[1-9][0-9]?|100", k) and type(v) is int and v > 0
                for k, v in data.items()), "score distribution")
    require(not binary or set(data) <= {"100", "0"}, "SET includes partial points")
    require(sum(data.values()) == n, "denominator")
    require(type(group["human_labels"]) is int and 0 <= group["human_labels"] <= n, "label count")
    return {"n": n, "points": sum(int(k)*v for k, v in data.items()),
            "complete": data.get("100", 0), "zero": data.get("0", 0)}


def compare(tasks, a, b, task):
    left, right = tasks[a][task], tasks[b][task]
    # Both have 20 trials. Keep scores in integer hundredths to avoid rounding ties.
    require(left["n"] == right["n"] == 20, "different trial counts")
    product = (left["points"] - right["points"]) * (left["complete"] - right["complete"])
    outcome = "tie" if not product else "reversal" if product < 0 else "agree"
    return dict(a=a, b=b, task=task, result=outcome)


def summarize(db):
    require(db["source"] == SOURCE and db["selected_rows_sha256"] == PIN, "unrecognized selection")
    require(set(db["batches"]) == set(BATCHES), "conditions")
    tasks, totals, urls = {}, {}, set()
    for key, (suite, model, source, n, mode) in BATCHES.items():
        batch = db["batches"][key]
        require([batch[k] for k in ("benchmark","model","source","per_task","mode","control","effort")] ==
                [suite, model, source, n, mode, "end-effector" if suite == TIER else "direct", "high"], "batch")
        require(set(batch["tasks"]) == set(EASY if suite == SET else OBJECTS), "tasks")
        parts, total = {}, Counter()
        for task, group in batch["tasks"].items():
            parts[task] = scores = counts(group, n, suite == SET)
            total.update(scores)
            total["human_labels"] += group["human_labels"]
            samples, used = group["examples"], Counter()
            full_list = key == "set-63" and task == "Bottle"
            expect = n if full_list else int(scores["complete"] > 0) + int(scores["complete"] < n)
            require(len(samples) == len({r["trial"] for r in samples}) == expect, "example count")
            for r in samples:
                require(type(r["trial"]) is int and 1 <= r["trial"] <= n, "trial")
                require(type(r["points"]) is int and type(r["human_label"]) is bool, "example fields")
                for name, suffix in (("video",".mp4"),("log",".html")):
                    require(valid_link(r[name], suffix) and r[name] not in urls, "invalid link")
                    urls.add(r[name])
                used[str(r["points"])] += 1
            require(all(v <= group["score_counts"].get(k, 0) for k,v in used.items()), "example score")
            labels = sum(r["human_label"] for r in samples)
            require(labels <= group["human_labels"] <= n-len(samples)+labels, "example labels")
            if full_list:
                require([r["trial"] for r in samples] == list(range(1, n+1)), "trial order")
            else:
                require(len({r["points"] == 100 for r in samples}) == expect, "missing outcome")
        tasks[key], totals[key] = parts, dict(total)
    pairs = []
    for suite in (TIER, DIRECT):
        methods = [k for k,v in BATCHES.items() if v[0] == suite]
        for a,b in itertools.combinations(methods, 2):
            pairs.extend(compare(tasks, a, b, t) for t in OBJECTS)
    return {"tasks": tasks, "totals": totals, "within_track": pairs, "example_count":len(urls)//2}


def rebuild(page):
    db = collect(*decode(page))
    db["summary"] = summarize(db)
    return db


def check(snapshot):
    db = json.loads(snapshot.read_bytes())
    require(summarize(db) == db["summary"], "summary disagrees with counts")
    require(digest(db) == "97a31928c5be0ff30db5dc632452879ddb3473880e5079d520ced19335869705",
            "snapshot differs from reviewed release")
    return db


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, help="Saved HTML of the original public runs table")
    p.add_argument("--snapshot", type=Path, default=SNAPSHOT)
    p.add_argument("--out", type=Path, help="An unused path for a new projection from --source")
    args = p.parse_args()
    if args.out and not args.source:
        p.error("--out requires --source")
    if args.source:
        fresh = rebuild(args.source.read_text(encoding="utf-8"))
        if args.out:
            with args.out.open("x", encoding="utf-8", newline="\n") as f:
                json.dump(fresh, f, indent=2, ensure_ascii=False)
                f.write("\n")
    db = check(args.out or args.snapshot)
    if args.source:
        require(db == fresh, "published table differs from projection")
    for name, v in db["summary"]["totals"].items():
        print(name, f'{v["complete"]}/{v["n"]}', f'mean {v["points"]/v["n"]:.2f}%')
    pairs = db["summary"]["within_track"]
    print("Comparisons", len(pairs), dict(Counter(x["result"] for x in pairs)))
    print("Original recordings linked", db["summary"]["example_count"])


if __name__ == "__main__":
    main()
