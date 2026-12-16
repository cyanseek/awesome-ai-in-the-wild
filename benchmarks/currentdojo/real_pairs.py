#!/usr/bin/env python3
"""Compare progress and completion choices on a pinned local CurrentDojo manifest."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
from urllib.parse import quote

import currentdojo as source

HERE = Path(__file__).resolve().parent
REASONS = ("agree", "reverse", "progress_tie", "completion_tie", "both_tie")
SIGNS = ("positive", "zero", "negative")
RULES = ("progress", "completion", "uniform")
PAIR_COLUMNS = ["a", "b", "order", "folds", *RULES, "delta",
                "progress_ties", "completion_ties", "changes", "mass_moved",
                *REASONS, "delta_reverse", "delta_progress_tie", "delta_completion_tie"]


def average(values):
    values = list(values)
    return sum(values, F(0)) / len(values)


def pooled(items):
    """Equal weight per item. Missing Counter entries are zero."""
    total = Counter()
    for item in items:
        total.update(item)
    return Counter({key: F(value, len(items)) for key, value in total.items()})


def sign(x):
    return (x > 0) - (x < 0)


def reason(p, c):
    if not p:
        return "progress_tie" if c else "both_tie"
    if not c:
        return "completion_tie"
    return "agree" if p == c else "reverse"


def point(row):
    return F(str(row["progress_pct"])), row["full_success"]


def prepare(rows):
    scores = [point(row) for row in rows]
    n = len(rows)
    if n < 2:
        raise ValueError("Each reported group needs at least two rows")
    totals = [sum(column) for column in zip(*scores)]
    full = tuple(F(x, n) for x in totals)
    splits = []
    for row, score in zip(rows, scores):
        train = tuple(F(t - x, n - 1) for t, x in zip(totals, score))
        splits.append((row, score, train))
    return full, splits


def compare(a, b):
    return tuple(sign(x - y) for x, y in zip(a, b))


def example(split, n):
    row, _, train = split
    return dict(public_id=row["public_id"], model=row["model"], view=row["view"],
                url=source.BLOB + quote(row["file"], safe="/"),
                train_n=n - 1, train_progress_pct=train[0],
                train_completion=train[1], progress_pct=row["progress_pct"],
                full_success=row["full_success"])


def pair_stats(left, right, key, examples):
    a, b = left[1], right[1]
    total = Counter()
    for i, j in product(a, b):
        p, c = compare(i[2], j[2])
        why = reason(p, c)
        x, y = i[1], j[1]
        # The signs encode twice the departure from a 50:50 choice of A.
        delta = F((c - p) * (x[1] - y[1]), 2)
        direction = SIGNS[1 - sign(delta)]
        total[why] += 1
        total[why, direction] += 1
        total[why, "delta"] += delta
        for rule, s in zip(RULES, (p, c, 0)):
            total[rule] += F((1 + s) * x[1] + (1 - s) * y[1], 2)
            total[rule, "pct"] += ((1 + s) * x[0] + (1 - s) * y[0]) / 2
        tag = (why, direction)
        if tag not in examples and all("substitute" not in k[0]["view"].lower() for k in (i, j)):
            examples[tag] = dict(platform=key[0], task=key[1], reason=why,
                                 direction=direction, delta=delta, a=example(i, len(a)),
                                 b=example(j, len(b)))
    return Counter({k: F(v, len(a) * len(b)) for k, v in total.items()})


def summarize(s):
    p, c, u = (s[r] for r in RULES)
    return dict(completion={r: s[r] for r in RULES}, delta=c-p,
                progress_minus_uniform=p-u, completion_minus_uniform=c-u,
                progress_pct={r: s[r, "pct"] for r in RULES},
                progress_ties=s["progress_tie"] + s["both_tie"],
                completion_ties=s["completion_tie"] + s["both_tie"],
                changes=1 - s["agree"] - s["both_tie"],
                mass_moved=s["reverse"] + (s["progress_tie"] + s["completion_tie"]) / 2,
                reasons={k: dict(share=s[k], delta=s[k, "delta"],
                                 **{d: s[k, d] for d in SIGNS}) for k in REASONS})


def counts(orders):
    out = {k: orders[k] for k in REASONS}
    out["strict"] = out["agree"] + out["reverse"]
    return out


def scope(entries):
    orders = sum((e[0] for e in entries), Counter())
    proportions = pooled([Counter({k: F(v, sum(o.values())) for k, v in o.items()})
                          for o, _, _ in entries])
    return dict(tasks=len(entries), pairs=sum(orders.values()), orders=counts(orders),
                order_share=counts(proportions), folds=sum(e[1] for e in entries),
                **summarize(pooled([e[2] for e in entries])))


def task_pairs(key, groups, examples):
    pairs, stats, orders = [], [], Counter()
    folds = 0
    for a, b in combinations(sorted(groups), 2):
        x, y = groups[a], groups[b]
        order = reason(*compare(x[0], y[0]))
        orders[order] += 1
        n = len(x[1]) * len(y[1])
        folds += n
        s = pair_stats(x, y, key, examples)
        stats.append(s)
        report = summarize(s)
        pairs.append([a, b, order, n, *(s[r] for r in RULES), report["delta"],
                      report["progress_ties"], report["completion_ties"],
                      report["changes"], report["mass_moved"], *(s[k] for k in REASONS),
                      *(s[k, "delta"] for k in REASONS[1:4])])
    if not pairs:
        raise ValueError(f"Fewer than two reported models for {key}")
    entry = (orders, folds, pooled(stats))
    models = {m: dict(n=len(rows), progress_pct=full[0], completion=full[1])
              for m, (full, rows) in groups.items()}
    return dict(platform=key[0], task=key[1], models=models, summary=scope([entry]),
                pairs=pairs), entry


def hold_task(train, test, models):
    winners = []
    for k in range(2):
        best = max(train[m][k] for m in models)
        winners.append([m for m in models if train[m][k] == best])
    p, c = winners
    s = Counter(progress_ties=int(len(p) > 1), completion_ties=int(len(c) > 1),
                changes=int(p != c))
    for rule, selected in zip(RULES, [p, c, models]):
        s[rule] = average(test[m][1] for m in selected)
        s[rule + "_pct"] = average(test[m][0] for m in selected)
    s["delta"] = s["completion"] - s["progress"]
    s["progress_minus_uniform"] = s["progress"] - s["uniform"]
    s["completion_minus_uniform"] = s["completion"] - s["uniform"]
    return dict(progress_pick=p, completion_pick=c, scores=s)


def compact_pair(fold):
    return [*fold["models"], fold["progress_pick"], fold["completion_pick"],
            *(fold["scores"][r] for r in RULES), fold["scores"]["delta"],
            *(fold["scores"][r + "_pct"] for r in RULES)]


def other_tasks(data, common, platforms):
    result = dict(models=common, tasks=len(data))
    if len(common) < 2 or len(data) < 2:
        result["available"] = False
        return result
    folds = []
    for key, groups in data.items():
        train = {m: tuple(average(other[m][0][k] for t, other in data.items() if t != key)
                          for k in range(2)) for m in common}
        test = {m: groups[m][0] for m in common}
        pairs = [dict(models=pair, **hold_task(train, test, pair))
                 for pair in combinations(common, 2)]
        folds.append(dict(platform=key[0], task=key[1], train=train,
                          **hold_task(train, test, common),
                          pairs=[compact_pair(pair) for pair in pairs],
                          pair_mean=pooled([p["scores"] for p in pairs])))

    def aggregate(subset):
        return dict(tasks=len(subset), scores=pooled([f["scores"] for f in subset]),
                    pair_mean=pooled([f["pair_mean"] for f in subset]))

    result.update(available=True, folds=folds, overall=aggregate(folds),
                  pair_columns=["a", "b", "progress_pick", "completion_pick",
                                *RULES, "delta", *(r + "_pct" for r in RULES)],
                  platforms={p: aggregate([f for f in folds if f["platform"] == p])
                             for p in platforms})
    return result

def analyze(raw):
    rows = source.parse(raw)
    by_task = defaultdict(lambda: defaultdict(list))
    for row in sorted(rows, key=lambda r: r["public_id"]):
        by_task[row["platform"], row["task"]][row["model"]].append(row)
    data = {key: {m: prepare(group) for m, group in sorted(groups.items())}
            for key, groups in sorted(by_task.items())}
    platforms = sorted({p for p, _ in data})
    models = sorted(set.union(*(set(groups) for groups in data.values())))
    common = sorted(set.intersection(*(set(groups) for groups in data.values())))
    tasks, entries, examples = [], {}, {}
    for key, groups in data.items():
        task, entries[key] = task_pairs(key, groups, examples)
        row = by_task[key][next(iter(groups))][0]
        task.update(task_id=row["file"].split("/")[-2],
                    unit="goal" if key[0] == "mobile" else "trial")
        tasks.append(task)
    overall = scope(list(entries.values()))
    strata = {p: scope([e for (platform, _), e in entries.items() if platform == p])
              for p in platforms}
    coverage = {m: {p: sum(m in g for (platform, _), g in data.items() if platform == p)
                    for p in platforms} for m in models}
    cases = [examples.get((k, d), dict(reason=k, direction=d, unavailable=True))
             for k in REASONS for d in SIGNS if overall["reasons"][k][d]]
    return dict(schema_version=1, source=dict(revision=source.REVISION,
                manifest_sha256=source.SHA256, manifest_page=source.BLOB + "manifest.csv"),
                records=len(rows), coverage=coverage, pair_columns=PAIR_COLUMNS,
                overall=overall, platforms=strata, tasks=tasks, examples=cases,
                leave_task_out=other_tasks(data, common, platforms))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=HERE / "manifest.csv")
    parser.add_argument("--output", type=Path, default=HERE / "real_pairs.json")
    parser.add_argument("--check", action="store_true", help="Verify JSON without writing")
    args = parser.parse_args()
    if (args.manifest.resolve() == args.output.resolve() or
            (args.manifest.exists() and args.output.exists() and args.output.samefile(args.manifest))):
        parser.error("The CSV and JSON must be separate files")
    try:
        report = analyze(source.load_bytes(args.manifest, online=False))
        encoded = json.dumps(report, ensure_ascii=False, separators=(",", ":"),
                             allow_nan=False, default=lambda q: round(float(q), 12)) + "\n"
        if args.check:
            if args.output.read_text(encoding="utf-8") != encoded:
                raise ValueError(f"Recomputed results differ from {args.output}")
        else:
            args.output.write_bytes(encoded.encode("utf-8"))
    except (ValueError, OSError, csv.Error) as exc:
        parser.exit(1, f"CurrentDojo pair analysis failed. {exc}\n")
    stats = report["overall"]
    action = "Verified" if args.check else "Wrote"
    print(f"{action} {args.output.name} from {report['records']} records, "
          f"{stats['tasks']} tasks, {stats['pairs']} pairs, {stats['folds']} holdouts.")


if __name__ == "__main__":
    main()
