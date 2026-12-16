"""A comparison of two published robot runs with different encoded clocks."""
from html import escape as esc
import json
from pathlib import Path

ID = "agent-as-policy"
DB = json.loads((Path(__file__).resolve().parents[1] / "docs/agent-policy.json").read_bytes())
GROUPS = {g["key"]: g for g in DB["groups"]}
CODES = ("astra_high", "opus5_high")
STEPS = [
    ("start", 0, "Demo", "看示范"),
    ("scene", 1, "Inspect", "看现场"),
    ("grip", 2, "Grasp ring", "抓六角环"),
    ("release", 3, "Release ring", "松开环"),
    ("check", 4, "Check fit", "查第一对"),
    ("sleeve", 5, "Grasp sleeve", "抓圆套筒"),
    ("drop", 6, "Release sleeve", "松开筒"),
    ("finish", 7, "Withdraw", "抬手验收"),
]


def events(episode):
    items = episode["chapters"] + [r for r in episode["gripper"] if r["action"] == "open"]
    return sorted(items, key=lambda r: r["run_s"])


def pairings(zh):
    def t(a, b):
        return b if zh else a

    def view(media, position=None, camera=None, best=False):
        group = GROUPS[media["key"]]
        number = media["trial"]
        run = group["rows"][number - 1]
        label = t("Pass", "通过") if run["success"] else t("Miss", "失败")
        if best:
            label = t("Best", "组内最快")
        label += t(f' #{number}', f' · 第 {number} 次')
        label += t(f' · {run["minutes"]:.1f} min', f' · {run["minutes"]:.1f} 分钟')
        speed = media.get("speed", 1)
        stream = run["media"][camera] if camera else media
        start = 0
        if position is not None:
            mark = events(media)[position]
            start = mark["video_s"]
            minute, second = divmod(int(mark["run_s"]), 60)
            stamp = f'{minute:02}:{second:02}'
            label += t(f' · Event {stamp}', f' · 日志 {stamp}')
        return dict(src=stream["src"], start=start, speed=speed, key=group["key"],
                    trial=number, title=group["model"], label=label, source=run["source"],
                    mb=round(stream["bytes"]/1_000_000, 1))

    astra, opus, terra, sol = DB["highlights"]
    both = DB["episodes"]
    fast = t("Group bests · Astra #5 and Opus #3, both left arm. Different resets.",
             "两组各自最快的一次，Astra 第 5 次和 Opus 第 3 次。均为左臂，初始摆放有差异。")
    result = {
        "short": dict(name=t("8× highlights", "8 倍速剪辑"), rate=8,
                      note=fast + t(" Separate edits.", " 作者分别剪辑。"),
                      views=[view(astra, best=True), view(opus, best=True)]),
    }
    for slug, i, en, cn in STEPS:
        result[slug] = dict(name=t(en, cn), rate=2, views=[view(ep, i, best=True) for ep in both],
                            note=fast + t(" Each clip starts at its own log entry.",
                                          " 分别跳到各自的日志时刻。"))
    result["closest"] = dict(name=t("Closest times", "最慢对最快"), rate=1,
        note=t("Astra #2, right arm, vs Opus #3, left arm. Full wrist recordings include setup. The starts are unaligned.",
               "Astra 最慢的第 2 次用右臂，Opus 最快的第 3 次用左臂。腕部原片含准备过程，开头未对齐。"),
        views=[view(dict(key=k,trial=n), camera="wrist") for k,n in zip(CODES, (2,3))])
    result["miss"] = dict(name=t("Terra’s miss", "看滑落"), rate=8,
        note=t("Two edited runs. Terra fitted the round sleeve but the ring slipped and pushed its post out of reach. Sol finished both pairs.",
               "两段剪辑。Terra 装好圆套筒后，六角环滑落，把短柱推到够不到的位置。Sol 完成两对装配。"),
        views=[view(terra), view(sol)])
    return result


def table(zh):
    def t(a, b):
        return b if zh else a

    views = {"top":t("Overhead","俯拍"), "wrist":t("Wrist","腕部")}
    arms = {"left":t("Left","左臂"), "right":t("Right","右臂")}
    levels = {"high":"高", "medium":"中", "low":"低"}
    parts = []
    for g in GROUPS.values():
        time = g["mean_success_minutes"]
        duration = "—" if time is None else t(f'{time:.1f} min', f'{time:.1f} 分钟')
        effort = levels[g["effort"]] if zh else g["effort"]
        items = []
        for r in g["rows"]:
            passed, n = r["success"], r["trial"]
            mark = t("Pass","成功") if passed else t("Miss","失败")
            if r["minutes"] is None:
                stamp = t("No time", "用时缺失")
            else:
                stamp = t(f'{r["minutes"]:.1f} min', f'{r["minutes"]:.1f} 分')
            links = []
            for camera,m in r["media"].items():
                size = m["bytes"]/1_000_000
                links.append(f'<a href="{esc(m["src"])}" data-camera="{camera[0]}" title="{size:.1f} MB" rel="noreferrer">{views[camera]} ↗</a>')
            side = arms.get(r.get("arm"),"")
            if not links:
                links.append(t("No recording","录像缺失"))
            status = "pass" if passed else "fail" if side else "missing"
            items.append(f'''<li data-state="{status}" data-slot="{g["key"]}-{n}">
<a class="ap-row" href="{esc(r["source"])}"><b>#{n} {mark}</b><small>{side} {stamp}</small></a>
<span>{" ".join(links)}</span></li>''')
        info = t(f'{g["effort"]} effort', f'推理强度{effort}')
        parts.append(f'''<div class="ap-series" data-key="{g["key"]}" data-level="{effort}">
<div><h3>{esc(g["model"])}</h3><small>{esc(g["harness"])} · {info}</small>
<strong>{g["wins"]}/{g["n"]} · {duration}</strong></div><ol>{"".join(items)}</ol></div>''')
    return "".join(parts)


def render(zh, base, url, picture, git):
    def t(a, b):
        return b if zh else a

    pairs = pairings(zh)
    def button(key):
        name = pairs[key]["name"]
        return f'<button type="button" data-pair="{key}" aria-pressed="false">{name}</button>'

    def chooser(half):
        name = t("Left", "左侧") if half == 0 else t("Right", "右侧")
        return f'''<div><select class="ap-run" aria-label="{name} · {t("Trial","试次")}"></select>
<select class="ap-camera" aria-label="{name} · {t("Camera","机位")}">
<option value="w">{t("Wrist","腕部")}</option><option value="t">{t("Overhead","俯拍")}</option>
</select></div>'''

    def metric(key):
        g = GROUPS[key]
        scores = [x["minutes"] for x in g["rows"]]
        # The min/max markers share one 0–32 minute axis.
        low, high = min(scores), max(scores)
        span = f'{low:.1f}–{high:.1f}'
        dots = "".join(f'<i style="left:{100*v/32:.3f}%"></i>' for v in scores)
        return f'''<div class="ap-metric">
<strong>{esc(g["model"])}</strong><small>{esc(g["harness"])} · 5/5</small>
<div class="ap-range" aria-hidden="true"><em style="left:{100*low/32:.3f}%;width:{100*(high-low)/32:.3f}%"></em>{dots}</div>
<span>{t("Mean","平均")} <b>{g["mean_success_minutes"]:.1f}</b> {t("min","分钟")}</span><small>{t("Range","范围")} {span}</small></div>'''

    body = []
    for ep in DB["episodes"]:
        key, n = ep["key"], ep["trial"]
        name = GROUPS[key]["model"]
        source = ep["src"] + "#t=" + str(events(ep)[2]["video_s"])
        body.append(f'''<div class="ap-tile">
<div class="ap-name"><strong>{name}</strong><a class="ap-record" href="{GROUPS[key]["rows"][n-1]["source"]}">{t("Trial","记录")} ↗</a></div>
<p class="ap-marker">{t("Best time", "最快")} · #{n}</p>
<div class="ap-stage"><video controls muted playsinline preload="none" hidden></video>
<div class="ap-placeholder"><span>{t("First grip", "首次抓环")}</span><b>{t("Log", "日志")} {int(events(ep)[2]["run_s"]//60):02}:{int(events(ep)[2]["run_s"]%60):02}</b>
<a href="{source}">{t("Watch at source","打开原片")} ↗</a></div></div>
<p class="ap-status" role="status"></p>
<a class="ap-direct" href="{source}" rel="noreferrer">{t("Original recording","原片")} ↗</a></div>''')
    extras = "".join(button(i) for i in ("short","closest","miss"))
    actions = "".join(button(s[0]) for s in STEPS)
    doc = git + "/tree/main/benchmarks/agent-as-policy"
    meta = json.dumps(pairs,ensure_ascii=False,separators=(",",":")).replace("<",r"\u003c")
    save = f'<a href="{base+picture}" download="assembly.png">{t("Save card","保存卡片")}</a>' if picture else ""
    return f'''<article class="assembly" id="{ID}">
<div class="ap-topline"><a href="{DB["results"]}">Agent as Policy · {t("Table 2","表 2")} ↗</a>
<a href="#trials">{t("40 trials","40 次记录")} ↓</a>{save}</div>
<h1>{t("Five for five. Who finished faster?", "真机装配，五次全成。谁更快？")}</h1>
<p class="ap-lead">{t("The slowest Astra run took <strong>10.6 minutes</strong>. The fastest Opus run took <strong>14.4</strong>.",
                      "Astra 最慢 <strong>10.6 分钟</strong>，Opus 最快 <strong>14.4 分钟</strong>。")}</p>
<p class="ap-detail">{t("After watching a demonstration, each system had to fit two pairs of parts using one YAM arm. Both used high reasoning effort with different tools.",
                        "看一段示范，用一只 YAM 机械臂装好两对零件。两组都开高推理强度，分别使用 Codex CLI 和 Claude Code。")}</p>
<div class="ap-two ap-results">{metric(CODES[0])}{metric(CODES[1])}</div>
<section class="ap-viewer" aria-label="{t("Side-by-side recordings","两段录像对照")}">
<script id="ap-index" type="application/json">{meta}</script>
<div class="ap-toolbar" hidden>
<button type="button" class="ap-play" id="ap-play">{t("Play both","两边同看")}</button>
<button type="button" id="ap-pick" aria-expanded="false" aria-controls="ap-custom">{t("Pick trials","自选原片")}</button>
<div class="ap-options">{extras}</div>
<a class="shareclip" href="{url}?watch=grip">{t("Copy link","复制链接")}</a></div>
<div class="ap-steps" hidden>{actions}</div>
<div id="ap-custom" hidden>
<div class="ap-two">{chooser(0)}{chooser(1)}</div>
<div class="ap-switch"><button type="button" id="ap-angles">{t("See both cameras for the left run","同看左侧试次的两个机位")}</button>
<span>{t("Choose a trial or camera to play both. Original files are 6–181 MB each.", "选择试次或机位就会播放两边原片。每条约 6 至 181 MB。")}</span></div></div>
<div class="ap-two ap-clips">{"".join(body)}</div>
<div class="ap-now"><span id="ap-rate" hidden></span><p id="ap-note">{t("Play the fastest run for each system. Jump to the same action on two different clocks.",
                   "并排看各自最快的一次。选同一个动作，两段原片各自跳到对应的日志时刻。")}</p></div>
<p class="ap-hint">{t("Playback connects to the authors’ site or Hugging Face. The original links work without JavaScript.",
                     "播放时从作者网站或 Hugging Face 加载。也可以直接打开原片。")}</p>
</section>
<section class="ap-archive" id="trials">
<h2>{t("What happened in all 40 attempts?", "40 次尝试，哪几次没做成？")}</h2>
<p>{t("Eight setups, 29 successes. Of 11 misses, eight have videos. Three missing recordings still count. Times next to a model are means for successful runs.",
      "8 组配置，共成功 29 次。失败的 11 次中有 8 次带录像，缺录像的 3 次也计入分母。模型旁的平均用时只统计成功试次。")}</p>
<div class="ap-filters" hidden><button type="button" data-show="all" aria-pressed="true">{t("All","全部")} 40</button>
<button type="button" data-show="fail" aria-pressed="false">{t("Misses","失败")} 11</button>
<button type="button" data-show="pass" aria-pressed="false">{t("Passes","成功")} 29</button>
<button type="button" data-show="missing" aria-pressed="false">{t("No video","无录像")} 3</button></div>
<p class="ap-small">{t("Choose a trial number for the authors’ record. Overhead and wrist links open the original MP4s (6–181 MB).",
    "点次数看作者的判定。俯拍、腕部链接直达两种机位的原片，单条约 6 至 181 MB。")}</p>
{table(zh)}
</section>
<section class="ap-info">
<div><h2>{t("What counts as a pass?", "怎么算装好了？")}</h2>
<p>{t("Fit the hexagonal ring over the short post and the round sleeve over the stepped cylinder. Human judges require both pairs to stay assembled after the gripper opens and moves away.",
      "把六角环套上短柱，把圆套筒套上阶梯圆柱。夹爪张开、手臂撤离后，两对零件都要保持装好，由人验收。")}</p>
<p>{t("The authors reset the scene by hand. Trial sides can vary. Five attempts per setup on one task cannot isolate a model’s speed from its tools or the environment.",
      "作者手动复位，试次间有左右臂和摆放差异。每组只试 5 次，模型、工具和环境各自影响了多少，单凭这组数据无法判断。")}</p></div>
<div><h2>{t("How to read the clocks", "三个时间怎么看？")}</h2>
<p>{t("Loading delays can offset playback. Times in minutes are the authors’ task measurements. The log locates a command or a check. Physical contact may occur later. A player shows elapsed video time including setup and editing.",
      "视频加载速度不同，起播可能有时差。分钟数是作者报告的任务用时。日志标的是发出指令或检查的时刻，实际接触可能更晚。播放器的进度还受准备过程和剪辑影响。")}</p>
<p>{t("For the chapter views, the Opus file is already at 2×. We play the Astra file at 2× and the Opus file at 1×. Short edits use separate clocks. Published means can differ slightly from averages of rounded entries.",
      "分段录像里，Opus 文件本身已加速两倍。播放器用两倍速播 Astra、原速播 Opus，让两边都按实际时间的两倍推进。短剪辑用各自的时间轴。平均值取自原表，逐条用时四舍五入后再平均会有小差异。")}</p></div></section>
<div class="ap-sources">
<a href="{DB["paper"]}">{t("Paper","论文")} v4 ↗</a>
<a href="{DB["results"]}">{t("Original table","成绩原表")} ↗</a>
<a href="{DB["dataset"]}">{t("Recordings","录像库")} ↗</a>
<a href="{base}agent-policy.json">JSON</a><a href="{doc}">{t("Recount","复算方法")} ↗</a>
<a href="{DB["dataset_license"]}">{t("Data","数据")} · CC BY 4.0</a></div>
</article>'''
