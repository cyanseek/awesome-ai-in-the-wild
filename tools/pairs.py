"""Build the two CurrentDojo pair explorers offline. Use --check to verify them."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from html import escape as e
from itertools import combinations
import json
from pathlib import Path
import sys

from build import DOCS, GIT, STALE, URL, data_html, preview, save
from robots import FOLDER, MODELS, PLATFORMS, RESULTS, TASKS

PATH = "robots/pairs/"
RANGES = PATH + "progress.json"
FEATURE = "upright-bottle"
DEFAULT = ("Claude Fable 5.2", "Gemini 4 Neon")
CATEGORIES = {
    "reverse": ("Reversal", "领先者反转"),
    "agree": ("Same leader", "同一款领先"),
    "progress_tie": ("Progress tied", "仅进度并列"),
    "completion_tie": ("Success tied", "仅成功率并列"),
    "both_tie": ("Both tied", "两项均并列"),
}
SOURCE = RESULTS["source"]
GROUPS = {(g["task_id"], g["model"]): g for g in RESULTS["groups"]}


def distribution(manifest):
    """Keep only progress histograms. A checkout need not include the source CSV."""
    if not manifest:
        return json.loads((DOCS / RANGES).read_text(encoding="utf8"))
    sys.path.insert(0, str(FOLDER))
    from currentdojo import parse
    counts = defaultdict(lambda: defaultdict(Counter))
    for row in parse(manifest.read_bytes()):
        task = row["file"].split("/")[-2]
        counts[task][row["model"]][f'{row["progress_pct"]:g}'] += 1
    result = {"revision": SOURCE["revision"], "progress_pct_counts": counts}
    save("docs/" + RANGES, json.dumps(result, sort_keys=True, separators=(",", ":")))
    return result


def read_pairs():
    data = json.loads((FOLDER / "real_pairs.json").read_text(encoding="utf8"))
    assert all(SOURCE[k] == v for k, v in data["source"].items())
    counts = Counter()
    for t in data["tasks"]:
        tid = t["task_id"]
        names = sorted(m for task, m in GROUPS if task == tid)
        assert names == sorted(t["models"])
        for m in names:
            g, scores = GROUPS[tid, m], t["models"][m]
            assert (g["platform"], g["unit"], g["task"]) == (t["platform"], t["unit"], t["task"])
            assert (g["n"], g["mean_progress_pct"], g["success_rate"]) == (
                scores["n"], scores["progress_pct"], scores["completion"])
        rows = [dict(zip(data["pair_columns"], r, strict=True)) for r in t["pairs"]]
        assert sorted((r["a"], r["b"]) for r in rows) == list(combinations(names, 2))
        counts.update(r["order"] for r in rows)
        # Lead with a reversal where possible, keeping every tie and agreement.
        t["pairs"] = sorted(rows, key=lambda r: (r["order"] != "reverse", r["a"], r["b"]))
    assert counts == {k: data["overall"]["orders"][k] for k in CATEGORIES}
    assert counts.total() == data["overall"]["pairs"]
    return data


def rates(row):
    return " ".join(f"{row[k]:.2%}" for k in ("progress", "completion", "uniform"))


def cells(values):
    return "".join(f"<td>{v}</td>" for v in values.split())


def query(task, a, b):
    return f'?task={task}&amp;models={MODELS.index(a)},{MODELS.index(b)}'


def model_card(g, hist, zh):
    tr = lambda a, b: b if zh else a
    model, tid, n = g["model"], g["task_id"], g["n"]
    levels = sorted(float(x) for x, count in hist.items() for _ in range(count))
    assert len(levels) == n and sum(levels) / n == g["mean_progress_pct"]
    bars = "".join(f'<i style="--height:{x:g}%" title="{x:g}%"></i>' for x in levels)
    desc = ", ".join(f"{x:g}%" for x in levels)
    videos = []
    for key, label in [("success", tr("Pass", "成功")), ("failure", tr("Miss", "未完成"))]:
        clip = g["examples"][key]
        if clip:
            assert clip["url"].startswith(SOURCE["dataset"] + "/blob/" + SOURCE["revision"] + "/recordings/")
            note = e(clip["view"])
            videos.append(f'<a href="{e(clip["url"])}" title="{note}" aria-label="{e(model)} · {label} · {note}">{label} ↗</a>')
    hidden = "" if tid == FEATURE and model in DEFAULT else " hidden"
    mean = "mean higher" if not hidden and model == DEFAULT[0] else "mean"
    full = "full higher" if not hidden and model == DEFAULT[1] else "full"
    return f'''<div class="score" data-key="{tid}-{MODELS.index(model)}"{hidden}>
<h3>{e(model)}</h3>
<div class="{mean}"><span>{tr("Mean progress","平均进度")}</span><strong>{g["mean_progress_pct"]:g}%</strong></div>
<div class="levels" role="img" aria-label="{desc}" title="{desc}">{bars}</div>
<small>{tr("Range","进度范围")} {levels[0]:g}–{levels[-1]:g}%</small>
<div class="{full}"><span>{tr("Full success","完整成功率")}</span><strong>{g["full_success"]}/{n}</strong> <b>{g["success_rate"]:.0%}</b></div>
<div class="film" role="group" aria-label="{tr("Source videos","原站录像")}">{"".join(videos)}</div></div>'''


def page(data, hist, zh):
    tr = lambda a, b: b if zh else a
    loc, base = tr("", "zh/"), tr("../../", "../../../")
    lang, other = tr("en", "zh-CN"), tr("zh-CN", "en")
    url = URL + loc + PATH
    title = tr("Real robot tests • Mean progress vs. full success", "真机对比 · 平均进度与完整成功率")
    desc = tr("Upright bottle on CurrentDojo. Claude Fable 5.2 averaged 70% progress but finished 2/5 trials. Gemini 4 Neon averaged 60% and finished 3/5.",
              "CurrentDojo 灵巧手立起瓶子，Claude Fable 5.2 平均进度 70%，完整成功 2/5。Gemini 4 Neon 进度 60%，却成功 3/5。")
    overall = data["overall"]
    orders = overall["orders"]
    coverage = RESULTS["coverage"]
    options, links, cards = [], [], []
    for t in sorted(data["tasks"], key=lambda t: t["task_id"] != FEATURE):
        tid, rows = t["task_id"], t["pairs"]
        name, platform = tr(t["task"], TASKS[tid]), PLATFORMS[t["platform"]][zh]
        unit = tr("goals", "按目标") if t["unit"] == "goal" else tr("trials", "按试次")
        totals = f'{len(t["models"])} {tr("models","款模型")} · {len(rows)} {tr("pairs","对")}'
        info = f"{platform} · {unit} · {totals}"
        options.append(f'<option value="{tid}" data-info="{info}" data-rates="{rates(t["summary"]["completion"])}">{e(name)}</option>')
        if tid == FEATURE:
            first_info, first_name = info, name
            first_task = rates(t["summary"]["completion"])
        for m in sorted(t["models"]):
            cards.append(model_card(GROUPS[tid, m], hist[tid][m], zh))
        for r in rows:
            a, b, order = r["a"], r["b"], r["order"]
            href = query(tid, a, b)
            if tid == FEATURE and (a, b) == DEFAULT:
                first_url, first_pair = href, rates(r)
                assert order == "reverse"
            hidden = "" if order == "reverse" else " hidden"
            links.append(f'<a href="{href}" data-kind="{order}" data-rates="{rates(r)}"{hidden}>'
                         f'<b>{e(name)}</b><span>{e(a)} · {e(b)}</span></a>')
    tabs = "".join(f'<button type="button" data-kind="{k}" aria-pressed="{str(k=="reverse").lower()}">{v[zh]} <b>{orders[k]}</b></button>'
                   for k, v in CATEGORIES.items())
    total = overall["pairs"]
    reverse = orders["reverse"]
    share = overall["order_share"]["reverse"]
    strict = orders["strict"]
    folds = overall["folds"]
    hold = data["leave_task_out"]
    winner, = hold["folds"][0]["progress_pick"]
    assert all(f["progress_pick"] == f["completion_pick"] == [winner] for f in hold["folds"])
    score = hold["overall"]["scores"]
    meta = {"@context": "https://schema.org", "@type": "Dataset", "url": url, "name": "CurrentDojo · " + title,
            "description": desc, "inLanguage": lang, "isBasedOn": SOURCE["manifest_page"], "citation": SOURCE["report"],
            "creator": {"@type": "Organization", "name": "AI in the Wild", "url": URL},
            "distribution": {"@type": "DataDownload", "encodingFormat": "application/json",
                             "contentUrl": URL + PATH + "results.json"}}
    def asset(file):
        digest = sha256((DOCS/file).read_text(encoding="utf8").encode()).hexdigest()[:9]
        return base + file + "?v=" + digest
    return f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | CurrentDojo · AI in the Wild</title><meta name="description" content="{desc}">
<link rel="canonical" href="{url}"><link rel="alternate" hreflang="en" href="{URL+PATH}">
<link rel="alternate" hreflang="zh-CN" href="{URL}zh/{PATH}"><link rel="alternate" hreflang="x-default" href="{URL+PATH}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">
<meta property="og:image" content="{URL+preview(zh,"pairs")}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{desc}"><meta name="twitter:card" content="summary_large_image">
<meta property="og:type" content="website"><meta property="og:url" content="{url}"><meta property="og:site_name" content="AI in the Wild">
<link rel="icon" href="{base}mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="{asset('site.css')}"><link rel="stylesheet" href="{asset(PATH+'pairs.css')}">
<script defer src="{asset('site.js')}"></script><script defer src="{asset(PATH+'pairs.js')}"></script>
<script type="application/ld+json">{data_html(meta)}</script></head>
<body><header><a class="brand" href="../../"><img src="{base}mark.svg" width="37" height="37" alt="">AI in the Wild</a>
<nav><a href="{base+tr('zh/','')+PATH}" lang="{other}">{tr("中文","English")}</a><a href="{GIT}">GitHub ↗</a>
<a class="contrib" href="{GIT}/issues/new/choose">{tr("+ Add a test","+ 补充实测")}</a></nav></header>
<main>
<div class="crumb"><a class="back" href="../">← {tr("All robot results","真机总表")}</a><a href="{SOURCE["report"]}">CurrentDojo · {SOURCE["snapshot_utc"][:10]} ↗</a></div>
<h1>{tr("Robot progress vs. full success","真机对比 · 平均进度与完整成功率")}</h1>
<p class="leadline">{tr(f"Changing the metric flips the leader in {reverse} of {total} same-task pairs.",f"同一平台、同一任务，{total} 对模型中有 {reverse} 对换个指标就换了领先者。")}</p>
<section class="stage" id="compare">
<div class="switch">
<div><h2 id="taskName">{e(first_name)}</h2><select id="task" hidden aria-label="{tr('Task','选择任务')}">{''.join(options)}</select>
<p id="context">{first_info}</p></div>
<div class="pairnav" hidden><button id="prev" aria-label="{tr('Previous pair','上一对')}">←</button><select id="pair" aria-label="{tr('Model pair','选择模型对')}"></select><button id="next" aria-label="{tr('Next pair','下一对')}">→</button></div>
<div class="tools"><span id="outcome" aria-live="polite">{CATEGORIES["reverse"][zh]}</span><a class="shareclip" href="{first_url}">{tr("Share pair","分享这对")} ↗</a></div>
</div>
<div class="duel" aria-live="polite">{''.join(cards)}</div>
<div class="caption"><span>{tr("Bars show each record’s progress, low to high. Green marks the higher value in this pair.","每根柱子代表一次进度得分，从低到高排列。绿色标出两款中较高的值。")}</span>
<a id="matrix" href="../?models=0,1,2,3#{FEATURE}">{tr("All models & videos","同题全部模型与录像")} →</a></div>
</section>
<section class="directory">
<div class="heading"><h2>{tr("All pairs","全部同题对比")} <span>{total}</span></h2><a href="#holdout">{tr("Holdout results","看留出结果")} ↓</a></div>
<div class="filters" hidden>{tabs}</div>
<div class="results" tabindex="0" role="region" aria-label="{tr('Choose a comparison','选择一对模型')}">{''.join(links)}</div>
<p>{tr(f"Both metrics have a clear leader in {strict} pairs. They disagree in {reverse} ({reverse/strict:.2%}). Giving each task equal weight and including ties, the reversal share is {share:.2%}.",
f"两项都分出高下的 {strict} 对中，{reverse} 对反转（{reverse/strict:.2%}）。若把并列也算入分母，先算每项的反转占比，再对 18 项取平均，结果为 {share:.2%}。")}</p>
</section>
<section id="holdout"><h2>{tr("Full success on held-out records","用留出的记录检验选型")}</h2>
<p>{tr("Set one record per model aside. Pick by the remaining mean progress or success rate, splitting ties equally. Score both choices on full success. The baseline gives each model half the weight.",
"每款各留一条，用其余记录分别按平均进度、完整成功率选模型。并列各占一半。看留出记录是否完整成功，和始终各选一半对照。")}</p>
<table><thead><tr><th>{tr("Scope","范围")}</th><th>{tr("By progress","按进度选")}</th><th>{tr("By success","按成功率选")}</th><th>{tr("50/50","各一半")}</th></tr></thead>
<tbody><tr id="pairRow"><th scope="row">{tr("This pair","当前两款")}</th>{cells(first_pair)}</tr>
<tr id="taskRow"><th scope="row">{tr("This task","当前任务")}</th>{cells(first_task)}</tr>
<tr><th scope="row">{tr("All 18 tasks","全部 18 项")}</th>{cells(rates(overall["completion"]))}</tr></tbody></table>
<p>{tr(f"Average within pairs, then across pairs within a task, then equally over 18 tasks. The {folds:,} combinations reuse 860 records. They overlap and cannot establish which rule will work better on a new robot.",
f"先在每对内平均，再在每项内对模型对平均，最后 18 项等权。{folds:,} 种组合重复用了 860 条记录，彼此不独立，无法据此断定哪种选法在新机器人上更好。")}</p>
<details><summary>{tr("Holding out a whole task","每次留出一整项任务")}</summary>
<p>{tr(f"Among the four models with all 18 tasks, both rules picked {winner} on the other 17 tasks every time. Held-out success was {score['progress']:.2%} for both, versus {score['uniform']:.2%} with equal weights. Other tasks on the same platform remained in the selection set.",
f"只比较覆盖全部任务的四款模型。每轮用其余 17 项选，两个指标每次都选中 {winner}，留出成功率均为 {score['progress']:.2%}，四款等权为 {score['uniform']:.2%}。选型时仍能看到同平台的其他任务。")}</p></details>
</section>
<section class="notes"><h2>{tr("Data and limits","数据来源与限制")}</h2>
<p>{tr("Current Robotics ran and scored the trials. Mean progress (0–100%) includes partial credit. Full success counts only the publisher’s success flags. Mobile goals can combine attempts. Other platforms count trials. Each group has 5 or 10 records. Ranges show observed extremes, not confidence intervals.",
"真机试验与评分来自 Current Robotics。平均进度（0–100%）计入部分得分，完整成功率只按原始成功标记计算。移动双臂按目标计，一个目标可含多次尝试，其余按试次计。每组只有 5 或 10 条，进度范围为实测最小和最大值，并非置信区间。")}</p>
<p>{tr(f"Across 9 models, {coverage['groups']} groups were reported and {coverage['unreported_groups']} omitted. Missing groups receive no score. Videos may be edited, partial or sped up. We used the published labels without rescoring. This analysis is separate from the official leaderboard.",
f"9 款模型共报告 {coverage['groups']} 组，缺少的 {coverage['unreported_groups']} 组不计分。录像可能剪辑、加速或仅保留片段。本站沿用原始标记，未重新评判录像。本站分析与官方榜单独立。")}</p>
<div class="refs"><a href="{SOURCE["report"]}">Current Robotics ↗</a><a href="{SOURCE["manifest_page"]}">{tr("Manifest","原始清单")} ↗</a>
<a href="{SOURCE["leaderboard"]}">{tr("Official leaderboard","官方榜单")} ↗</a><a href="{SOURCE["dataset_card"]}">{tr("Recording credits","录像来源")} ↗</a>
<a href="{GIT}/blob/main/benchmarks/currentdojo/{tr('REAL_PAIRS.md','REAL_PAIRS.zh-CN.md')}">{tr("How we counted","评分方法")} ↗</a>
<a href="{GIT}/blob/main/benchmarks/currentdojo/real_pairs.py">{tr("Code","复算代码")} ↗</a><a href="{base+PATH}results.json">{tr("Pair JSON","模型对 JSON")} ↗</a>
<a href="{base}currentdojo.json">{tr("Group JSON","分组 JSON")}</a><a href="{base+RANGES}">{tr("Progress counts","进度分布")}</a></div></section>
</main><div role="status" id="notice" hidden></div></body></html>'''


def build(manifest=None, writer=save):
    data = read_pairs()
    hist = distribution(manifest)
    assert hist["revision"] == SOURCE["revision"]
    for zh in (False, True):
        writer("docs/" + ("zh/" if zh else "") + PATH + "index.html", page(data, hist["progress_pct_counts"], zh))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--manifest", type=Path, help="Also rebuild or verify progress counts from the pinned CSV")
    build(parser.parse_args().manifest)
    if STALE:
        sys.exit("Regenerate with python tools/pairs.py: " + ", ".join(STALE))
