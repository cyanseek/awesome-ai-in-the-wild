"""Render the two Robocurve cards. Static scores and links work without JavaScript."""
import json
from html import escape as esc
from pathlib import Path

DB = json.loads((Path(__file__).resolve().parents[1]/"docs/robocurve.json").read_bytes())
TASKS = {
    "Bottle": "给瓶子上盖", "Envelope": "把信装进信封", "Container": "取下盒盖",
    "Padlock": "用钥匙开锁", "Ziplock": "从密封袋取笔", "Backpack": "本子放进背包",
    "Stand Up Bottles": "立起三只瓶子", "Cap Pen": "盖笔帽", "Stack Bowls": "叠碗",
    "Sort Objects": "物件分类", "Pack And Pour Fruit": "装水果再倒出", "Store In Safe": "放进保险箱",
}
METHODS = {
    "set-63": ("GPT-6.3 Astra", "Codex"), "set-62": ("GPT-6.2 Astra", "Codex"),
    "set-fable": ("Claude Fable 5.2", "Claude Code"),
    "codex": ("GPT-6.2 Astra", "Codex"), "claude-code": ("Claude Fable 5.2", "Claude Code"),
    "antigravity": ("Gemini 4 Neon", "Antigravity"),
    "gpt-tools": ("GPT-6.2 Astra", "Inspect Robots"), "claude-tools": ("Claude Fable 5.2", "Inspect Robots"),
}
SET = ("set-63","set-62","set-fable")
TIER = ("gpt-tools","codex","claude-tools","claude-code","antigravity")
BOTTLE = "bottle-cap"
TOOLS = "robot-tools"
TITLES = {
    BOTTLE: ("GPT-6.3 Astra on Six Easy Tasks · Both bottle passes and a miss",
             "GPT-6.3 Astra 真机双臂实测，120 次仅两次得分，瓶盖原视频"),
    TOOLS: ("GPT-6.2 Astra on real robots · Codex vs Inspect Robots, Claude and Gemini",
            "同一模型换工具，GPT-6.2 Astra 在 Codex 和 Inspect Robots 的真机实测"),
}
# Seconds from the start of each public MP4. The final recording extends past control time.
STARTS = {10:315, 17:280, 1:333}


def results(task, key):
    return DB["batches"][key]["tasks"][task]["examples"]


def pct(row):
    return f'{row["points"]/row["n"]:.2f}'.rstrip("0").rstrip(".")+"%"


def render(x, zh, git, snapshot, url, picture):
    bottle = x["id"] == BOTTLE
    keys = SET if bottle else TIER
    tr = lambda en, cn: cn if zh else en
    task_name = lambda t: TASKS[t] if zh else t
    def ref(href, label, sty=""):
        return f'<a class="{sty}" rel="noreferrer" href="{esc(href)}">{esc(label)}</a>'
    def watch(href, label, name, log):
        return (f'<a class="rwatch" data-take="{esc(name)}" data-log="{esc(log)}" '
                f'rel="noreferrer" href="{esc(href)}">{esc(label)}</a>')
    top = []
    if bottle:
        kicker = "GPT-6.3 Astra · Codex / Six Easy Tasks"
        headline = tr("Two passes in 120 attempts. Both on Bottle.", "真机操作 120 次。两次得分都在瓶盖题。")
        deck = tr("The arms had six minutes to screw on the cap and lay the bottle down. The judge checked the bottle’s position and whether the cap covered its mouth. A photo can’t tell you how tight it is.",
                  "双臂要在 6 分钟内拧紧瓶盖，再把瓶子放倒。裁判看瓶子有没有侧放、盖子有没有盖在瓶口。照片看不出拧得紧不紧。")
        clips = results("Bottle","set-63")
        for trial in (10, 17, 1):
            r = clips[trial-1]
            title = tr(f"Pass {trial}" if r["points"] else f"Miss {trial}",
                       f"第 {trial} 次通过" if r["points"] else f"第 {trial} 次没过")
            top.append(watch(r["video"]+f"#t={STARTS[trial]}",title,"b"+str(trial),r["log"]))
        top.insert(0, f'<button hidden type="button" class="rwatch" data-take="trio">{tr("Watch all three · 15s","三组同看 · 15 秒")}</button>')
        top.append(watch(x["more"]["Teleoperation"],tr("Human operator","人工遥操作"),"human",x["source"]))
        highlight = tr("Watch the arms put the bottle down", "直接看机械臂放下瓶子")
        note = tr("The operator clip is sped up. The runs show the overhead view above two wrist cameras. Only start and end overhead photos went to the judge.",
                  "人工遥操作片段已加速。真机录像上方是俯视，下方是两台腕部相机。裁判只收到起止两张俯视照片。")
        dots = ""
        for task, group in DB["summary"]["tasks"]["set-63"].items():
            states = [q["points"] for q in clips] if task == "Bottle" else [0]*group["n"]
            if states.count(100) != group["complete"]:
                raise ValueError("update score plot")
            strip = "".join('<i class="hit">✓</i>' if v else "<i></i>" for v in states)
            dots += (f'<div><span>{esc(task_name(task))}</span><div class="rdots" aria-hidden="true">{strip}</div>'
                     f'<b>{group["complete"]}/{group["n"]}</b></div>')
        plaque = f'<div class="rc-dot-title"><b>{tr("Six Easy Tasks","六项日常操作")}</b><span>{tr("Full passes","完整通过")}</span></div><div class="rc-dot-list">{dots}</div>'
        caption = tr("One mark per trial. Only trials 10 and 17 passed, both by automatic grading.",
                     "每格一次。第 10、17 次由自动裁判判为通过。")
    else:
        kicker = "RoboDojo-RC · GPT-6.2 Astra"
        headline = tr("Same three bottles. Four passes or twenty?", "扶起三只瓶子，同一款 Astra 能差多少？")
        deck = tr("GPT-6.2 Astra stood up all three bottles in 4 of 20 attempts with Inspect Robots and 20 of 20 with Codex. The setups differed in software, controls and call limits.",
                  "都要让三只瓶子站稳。GPT-6.2 Astra 经 Inspect Robots 完成 4/20，经 Codex 完成 20/20。两边的工具、控制方式和调用上限都不同。")
        for key in ("codex","gpt-tools"):
            for r in results("Stand Up Bottles",key):
                label = METHODS[key][1]+tr(" · pass" if r["points"]==100 else " · partial",
                                           " · 完成" if r["points"]==100 else " · 部分完成")
                top.append(watch(r["video"],label,key+str(r["trial"]),r["log"]))
        highlight = tr("Watch the original runs", "直接看原片")
        note = tr("Robocurve also tested two sets of tools at the same 200-call limit. The original tools passed 5/10 and the expanded set passed 10/10. More than one tool changed.",
                  "Robocurve 还把两组调用上限都设为 200 次，原工具通过 5/10，增强工具通过 10/10。多项工具一起变了。")
        bars = ""
        for k in keys:
            model, agent = METHODS[k]
            score = DB["summary"]["tasks"][k]["Stand Up Bottles"]["complete"]
            bars += (f'<div class="rc-bar"><span>{model} · {agent}</span>'
                     f'<div aria-hidden="true"><i style="width:{score*5}%"></i></div><b>{score}/20</b></div>')
        plaque = f'<div class="rc-dot-title"><b>{tr("All three bottles up","三瓶全立")}</b><span>{tr("Full passes","完整通过")}</span></div>{bars}'
        caption = tr("Each row is a model and software combination. The runs were collected separately.",
                     "每行都是一组模型和工具组合。不同组分别采集。")

    media = f'''<div class="rc-plot"><div class="rc-score">{plaque}<p>{caption}</p></div>
<div id="rc-player" hidden><div class="rfilm"></div><div class="rc-status">
<button type="button" id="rc-close">← {tr("Scores","看分数")}</button>
<span id="rc-which" aria-live="polite"></span>
<a id="rc-out" rel="noreferrer" href="{x["source"]}">{tr("Original","原片")} ↗</a>
<a id="rc-log" rel="noreferrer" href="{x["source"]}">{tr("Source","出处")} ↗</a></div>
<p class="rerror" role="status" hidden>{tr("This player couldn’t load the recording. Open the original or read its log.","未能加载录像，请看原片或记录。")}</p></div></div>'''
    thumb = (f'<a href="{picture}" download="{x["id"]}.png">{tr("Save card","保存结果卡")} ↓</a>'
             if picture else "")
    link = x["source"]
    links = ref(link,tr("Task and grader" if bottle else "Tool comparison","任务与判分" if bottle else "工具对照")) + ref(DB["source"],tr("Run archive","逐次记录"))
    opening = f'''<article class="rc" id="{x["id"]}"><div class="rc-lead">
<div class="rc-body"><div class="rc-kicker">{kicker}</div>
<h1>{headline}</h1><p>{deck}</p>
<h2>{highlight}</h2><div class="rc-watch">{"".join(top)}</div>
<small>{tr("Play from Robocurve. Video selections and playback links connect to the source.","选择录像或打开播放链接后，从 Robocurve 加载原片。")}</small>
</div>{media}</div>
<div class="rc-evidence"><p>{note}</p><nav>Robocurve {links}
<a class="shareclip" href="{url}">{tr("Copy link","复制链接")}</a>{thumb}</nav></div>'''

    def method(key):
        model, agent = METHODS[key]
        return f'<strong>{model}</strong><small>{agent}</small>'

    def metric(row):
        n = row["n"]
        main = f'{row["complete"]}/{n}'
        alt = "" if bottle else f'<small>{pct(row)} {tr("mean","均分")}</small>'
        return f'<span class="rc-number">{main}{alt}</span>'

    def example(row):
        score = row["points"]
        status = tr("pass","通过") if score == 100 else tr("miss","未过") if not score else tr("partial","部分")
        label = f'#{row["trial"]} {status}'
        return ref(row["video"],label+" ↗","rlink") + ref(row["log"],tr("log","记录"),"rlog")

    tasks = list(DB["batches"][keys[0]]["tasks"])
    head = tr("Compare all six tasks","换一套工具再看") if not bottle else tr("Six tasks, three setups","六道题，三组配置")
    info = (tr("Codex and Claude Code used high reasoning. The GPT-6.3 runs used Fast with 20 attempts per task. GPT-6.2 used Ultrafast and Fable 5.2 used Fast, six attempts per task. The trial counts and speed settings differ.",
               "三组都用高推理档。GPT-6.3 用 Fast，每题 20 次。GPT-6.2 用 Ultrafast，Fable 5.2 用 Fast，各题 6 次。试次和速度档不同。")
            if bottle else
            tr("Out of 20 real attempts per row, how often did the robot earn full credit? The smaller number averages the published score, including partial credit. Inspect Robots used end-effector commands. The coding agents used direct control.",
               "每行真机做 20 次。大字是完整通过次数，小字的均分包含部分得分。Inspect Robots 下达末端动作指令，编程助手直接控制机械臂。"))
    toc = "".join(ref("#task-"+str(i),task_name(t)) for i,t in enumerate(tasks))
    table = f'<section class="rc-full"><h2>{head}</h2><p>{info}</p><nav class="rc-shortcuts">{toc}</nav><div class="r-cards">'
    for i,task in enumerate(tasks):
        table += f'<section class="r-card" id="task-{i}"><h3>{esc(task_name(task))}</h3>'
        for k in keys:
            sample = results(task,k)
            if bottle and k=="set-63" and task=="Bottle":
                sample = [sample[9],sample[0]]
            links = "".join("<span>"+example(s)+"</span>" for s in sample)
            table += (f'<div class="r-method"><div>{method(k)}</div>{metric(DB["summary"]["tasks"][k][task])}'
                      f'<div class="r-links">{links}</div></div>')
        table += "</section>"
    table += "</div></section>"

    if bottle:
        detail = tr("Every attempt at Bottle","上盖题的全部 20 次尝试")
        message = tr("GPT-6.3 Astra operated the arms. GPT-6.2 Astra judged both passes. Eight of the 20 published scores carry a human label. The first trial has both a model score and a human review of zero.",
                     "GPT-6.3 Astra 控制机械臂，两次得分的裁判是 GPT-6.2 Astra。20 条结果里有 8 条标为人工评分。第 1 次的自动评分和人工复核都给了零分。")
        items = []
        for q in clips:
            trial, score = q["trial"], q["points"]
            labels = tr("Human label","人工标注") if q["human_label"] else tr("Automatic","自动评分")
            href = q["video"]+(f"#t={STARTS[trial]}" if trial in STARTS else "")
            msg = f"#{trial} "+(tr("Pass","通过") if score else tr("Miss","未过"))
            items.append(f'<div class="rtrial{" r-good" if score else ""}">{ref(href,msg+" ↗")}<small>{labels}</small>{ref(q["log"],tr("Log","记录"))}</div>')
        insight = (f'<section class="rc-check"><h2>{detail}</h2><p>{message}</p>'
                   f'<div class="rtrials">{"".join(items)}</div></section>')
        next_label = tr("Stand three bottles up. What changed with Codex?","换成扶起三只瓶子，Codex 做到几次？")
        other = TOOLS
    else:
        swaps = [p for p in DB["summary"]["within_track"] if p["result"] == "reversal"]
        insight = f'''<section class="rc-check"><h2>{tr("The winner changes in three comparisons","换个指标，三组对比换了赢家")}</h2>
<p>{tr("Compare each pair on the same task within the same control track. Across 24 comparisons, mean score and full passes agree on a winner 16 times. Five have a tie on at least one measure. These three reverse.",
"限同一操作赛道、同一道题，每两组对比一次。24 组中，16 组按均分和完整通过次数选出同一方，5 组至少一个指标打平。余下 3 组的赢家变了。")}</p><div class="r-flips">'''
        for pair in swaps:
            task = pair["task"]
            names = sorted([pair["a"],pair["b"]],key=lambda k:-DB["summary"]["tasks"][k][task]["points"])
            a,b = names
            lhs, rhs = (DB["summary"]["tasks"][k][task] for k in names)
            race = "Inspect Robots" if a.endswith("-tools") else tr("Coding agents","编程助手")
            insight += f'''<div><small>{race}</small><h3>{esc(task_name(task))}</h3>
<strong>{tr("Higher mean","均分更高")}</strong>
<p>{METHODS[a][0]} · {pct(lhs)} {tr("vs","对")} {pct(rhs)}</p>
<strong>{tr("More full passes","完整通过更多")}</strong>
<p>{METHODS[b][0]} · {rhs["complete"]}/20 {tr("vs","对")} {lhs["complete"]}/20</p></div>'''
        insight += "</div></section>"
        next_label = tr("What if the robot also has to put the cap on?","如果还要给瓶子上盖呢？")
        other = BOTTLE
    labels = tr("Full results by setup","各组总成绩")
    totals = "".join(f'<div>{method(k)}{metric(DB["summary"]["totals"][k])}</div>' for k in keys)
    notes = tr("The first full pass and first lower score by trial number are linked where available. The Bottle list includes all 20 GPT-6.3 attempts. All recordings and grades come from Robocurve. The two benchmarks have different tasks and scoring rules.",
               "每项按编号取首次满分和首次未得满分的录像，缺少某类就只列另一类。上盖题另列 GPT-6.3 的 20 次记录。视频与评分来自 Robocurve。两套题的任务和评分规则不同。")
    data = ref(snapshot,"JSON") + ref(git+("/blob/main/benchmarks/robocurve/README.zh-CN.md" if zh else "/tree/main/benchmarks/robocurve"),tr("Recount the results","复算方法"))
    end = f'''<section class="rc-all"><h2>{labels}</h2><div>{totals}</div><p>{notes}</p>
<nav>{data}{ref("../../robots/pairs/",tr("Compare CurrentDojo","对照 CurrentDojo"))}{ref("../"+other+"/",next_label+" →")}</nav></section></article>'''
    triple = ""
    if bottle:
        triple = f"""<section id="trio" class="r-trio" hidden>
<div class="r-screen"></div><div class="rt-controls"><button type="button" id="trip-play">{tr("Pause","暂停")}</button>
<input type="range" id="trip-time" min="0" max="15" step="0.05" value="0" aria-label="{tr("Seconds into comparison","对照播放秒数")}">
<output id="trip-count" for="trip-time">0 / 15 s</output>
<button type="button" id="trip-close">{tr("Close","关闭")}</button></div>
<div class="rtnote"><span id="trip-note" role="status"></span> {tr("Approximate alignment by hand. These runs took place separately. Open a label for the original.",
"按放瓶动作手动选取起点，三次分开实测。点击每段标题打开原片。")}</div></section>"""
    return opening.replace('<div class="rc-evidence">',triple+'<div class="rc-evidence">')+insight+table+end
