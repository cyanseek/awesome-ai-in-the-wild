#!/usr/bin/env python3
"""Recalculate CurrentDojo full-success rates from one pinned CSV. Python 3.9+."""
import argparse
import csv
import hashlib
import io
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent
DATASET = "https://huggingface.co/datasets/JeffChen2001/currentdojo-recordings"
REVISION = "1e334f65838229c17a60f77f70b83b1a4345b259"
SHA256 = "e9652ddc8b71b47d9f754f76c4dfa32b3d0753d5838110f9f459729f284eaf18"
SIZE = 162_611
MANIFEST_URL = f"{DATASET}/resolve/{REVISION}/manifest.csv"
BLOB = f"{DATASET}/blob/{REVISION}/"
COLUMNS = (
    "public_id", "platform", "task", "model", "progress_pct", "full_success",
    "file", "view", "seconds", "full_seconds",
)


def load_bytes(path, online):
    if online:
        request = Request(MANIFEST_URL, headers={"User-Agent": "CurrentDojo-recount/1.0"})
        with urlopen(request, timeout=30) as response:
            return response.read(SIZE + 1)
    with path.open("rb") as handle:
        return handle.read(SIZE + 1)


def parse(raw):
    digest = hashlib.sha256(raw).hexdigest()
    if digest != SHA256 or len(raw) != SIZE:
        raise ValueError(f"manifest.csv SHA-256 mismatch. Got {digest}, expected {SHA256}")
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    if tuple(reader.fieldnames or ()) != COLUMNS:
        raise ValueError("Unexpected manifest header")
    ids, files, rows = set(), set(), []
    for row in reader:
        if None in row or any(not row[k] for k in COLUMNS if k != "full_seconds"):
            raise ValueError(f"Incomplete row at CSV line {reader.line_num}")
        uid, file = row["public_id"], row["file"]
        if uid in ids or file in files:
            raise ValueError(f"Duplicate public ID or recording path at {uid}")
        ids.add(uid)
        files.add(file)
        if not re.fullmatch(r"CD-[0-9a-f]{12}", uid) or not re.fullmatch(
            r"recordings/(?:[a-z0-9.-]+/){2,3}" + re.escape(uid) + r"\.mp4", file
        ) or ".." in file:
            raise ValueError(f"Unexpected recording path at {uid}")
        if row["full_success"] not in {"0", "1"}:
            raise ValueError(f"Invalid completion flag at {uid}")
        row["full_success"] = int(row["full_success"])
        row["progress_pct"] = float(row["progress_pct"])
        if not 0 <= row["progress_pct"] <= 100:
            raise ValueError(f"Invalid progress at {uid}")
        for field in ("seconds", "full_seconds"):
            value = float(row[field]) if row[field] else None
            if value is not None and (not math.isfinite(value) or value <= 0):
                raise ValueError(f"Invalid {field} at {uid}")
            row[field] = value
        rows.append(row)
    return rows


def example(rows, success):
    def preference(row):
        view = row["view"].lower()
        return ("substitute" in view, "partial" in view, "joined" in view,
                "condensed" in view, row["seconds"], row["public_id"])

    hit = min((r for r in rows if r["full_success"] == success), key=preference, default=None)
    if hit is None:
        return None
    return {
        "public_id": hit["public_id"],
        "url": BLOB + quote(hit["file"], safe="/"),
        "progress_pct": hit["progress_pct"],
        "view": hit["view"],
        "seconds": hit["seconds"],
        "full_seconds": hit["full_seconds"],
    }


def summarize(raw):
    rows = parse(raw)
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["platform"], row["task"], row["model"]].append(row)

    groups = []
    for (platform, task, model), cohort in sorted(grouped.items()):
        n = len(cohort)
        successes = sum(r["full_success"] for r in cohort)
        groups.append({
            "platform": platform,
            "task": task,
            "task_id": cohort[0]["file"].split("/")[-2],
            "model": model,
            "unit": "goal" if platform == "mobile" else "trial",
            "n": n,
            "full_success": successes,
            "success_rate": successes / n,
            "mean_progress_pct": sum(r["progress_pct"] for r in cohort) / n,
            "examples": {"success": example(cohort, 1), "failure": example(cohort, 0)},
        })

    tasks = {(r["platform"], r["task"]) for r in rows}
    models = sorted({r["model"] for r in rows})
    coverage = []
    for model in models:
        observed = [g for g in groups if g["model"] == model]
        coverage.append({
            "model": model,
            "tasks": len(observed),
            "records": sum(g["n"] for g in observed),
            "groups_by_n": dict(sorted(Counter(str(g["n"]) for g in observed).items())),
        })
    return {
        "schema_version": 1,
        "source": {
            "name": "CurrentDojo",
            "publisher": "Current Robotics",
            "dataset": DATASET,
            "revision": REVISION,
            "snapshot_utc": "2026-12-13T04:56:30Z",
            "manifest_url": MANIFEST_URL,
            "manifest_page": BLOB + "manifest.csv",
            "manifest_sha256": SHA256,
            "manifest_bytes": SIZE,
            "dataset_card": BLOB + "README.md",
            "license_tag": "other",
            "report": "https://current-robotics.com/blog/currentdojo",
            "leaderboard": "https://current-robotics.com/currentdojo/results/?lang=en",
        },
        "method": {
            "scope": "Published manifest rows grouped by platform, task and model.",
            "success_rate": "sum(full_success) / n, on a 0 to 1 scale.",
            "progress": "Mean progress in percent. Partial progress does not count as full success.",
            "denominator": "One row per scored trial or mobile goal. A goal may combine attempts.",
            "coverage": "No row means unreported. Model coverage and denominators differ. No pooled ranking.",
            "examples": "Prefer original, complete, unjoined, uncondensed recordings, then shortest clip and public ID. Null means no matching outcome.",
            "duration": "seconds is the edited clip length. full_seconds is the reported duration, or null if absent.",
        },
        "coverage": {
            "records": len(rows),
            "tasks": len(tasks),
            "models": len(models),
            "groups": len(groups),
            "unreported_groups": len(models) * len(tasks) - len(groups),
            "by_model": coverage,
        },
        "recording_flags": {
            **{flag: sum(flag in r["view"].lower() for r in rows)
               for flag in ("20×", "partial", "condensed", "joined", "substitute")},
            "missing_full_seconds": sum(r["full_seconds"] is None for r in rows),
        },
        "groups": groups,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--manifest", type=Path, help="Use a local CSV only. Never access the network.")
    source.add_argument("--offline", action="store_true", help="Require the adjacent manifest.csv.")
    source.add_argument("--fetch", action="store_true", help="Fetch only the pinned CSV, even when cached.")
    parser.add_argument("--cache", type=Path, help="Save verified CSV bytes to a new file.")
    parser.add_argument("--output", type=Path, default=ROOT / "currentdojo.json")
    parser.add_argument("--check", action="store_true", help="Compare with --output and leave it unchanged.")
    args = parser.parse_args()
    path = args.manifest or ROOT / "manifest.csv"
    online = args.fetch or (not args.offline and not args.manifest and not path.exists())
    if args.output.resolve() == path.resolve() or (
        args.cache and args.cache.resolve() == args.output.resolve()
    ):
        parser.error("Use separate paths for the CSV and the JSON")
    try:
        raw = load_bytes(path, online)
        summary = summarize(raw)
        expected = json.dumps(summary, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
        if args.check:
            if args.output.read_text(encoding="utf-8") != expected:
                raise ValueError(f"Recomputed JSON does not match {args.output}")
        if args.cache:
            with args.cache.open("xb") as handle:
                handle.write(raw)
        if not args.check:
            args.output.write_bytes(expected.encode("utf-8"))
    except (ValueError, OSError, csv.Error) as exc:
        parser.exit(1, f"CurrentDojo verification failed. {exc}\n")
    stats = summary["coverage"]
    action = "Verified" if args.check else "Wrote"
    print(f"{action} {args.output.name} from {stats['records']} records, "
          f"{stats['models']} models, {stats['tasks']} tasks, {stats['groups']} groups.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
