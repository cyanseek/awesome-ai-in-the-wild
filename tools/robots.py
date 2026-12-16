"""Static, linkable task comparisons for the pinned CurrentDojo measurements."""
from html import escape as e
import json
from pathlib import Path

FOLDER = Path(__file__).resolve().parents[1] / "benchmarks/currentdojo"
RESULTS = json.loads((FOLDER / "currentdojo.json").read_text(encoding="utf8"))
MODELS = ["GPT-6.3 Astra", "Claude Fable 5.2", "Gemini 4 Neon", "GPT-6.2 Astra",
          "Claude Opus 5.5","GPT-6.2 Sol","Gemini 4 Argon","Gemini 4 Carbon","Gemini 4 Hydrogen"]
TASKS = {"paper-to-bin":"把纸团扔进垃圾桶", "obstacle-crossing":"跨过障碍", "towel-to-washer":"把毛巾放入洗衣机",
    "pen-insertion":"把笔插进笔筒","screw-in-bulb":"拧灯泡","upright-bottle":"立起瓶子",
    "bowl-stacking":"叠碗","draw-a-triangle":"画三角形","play-xylophone":"敲木琴","pack-and-pour":"装好再倒出",
    "button-pressing":"按按钮","color-memory":"记住颜色","toaster-loading":"把面包放进烤面包机","towel-folding":"叠毛巾",
    "apple-transfer":"搬苹果","cabinet-wiping":"擦柜子","panda-search":"找熊猫","shark-delivery":"送鲨鱼玩偶"}
PLATFORMS = {"dexterous":("Dexterous hand","灵巧手"), "humanoid":("Humanoid","人形机器人"),
             "fixed":("Fixed arms","固定双臂"), "mobile":("Mobile arms","移动双臂")}


def collection(zh, root_url, git):
    tr = lambda a,b: b if zh else a
    src, stats = RESULTS["source"], RESULTS["coverage"]
    groups = {(r["task_id"],r["model"]):r for r in RESULTS["groups"]}
    assert set(MODELS)=={m for t,m in groups} and set(TASKS)=={t for t,m in groups}
    assert len(groups)==stats["groups"] and sum(r["n"] for r in groups.values())==stats["records"]
    assert all(0<=r["full_success"]<=r["n"] for r in groups.values())
    prefix = "../" if not zh else "../../"
    url = root_url+tr("","zh/")+"robots/"
    title = tr("Real robot results by task", "真机成绩逐项对照")
    desc = tr("On a humanoid robot, GPT-6.3 Astra put paper in a bin 5/5 times. It finished the obstacle course 2/5 times. Compare 9 models on 18 tasks.",
              "同一款人形机器人，GPT-6.3 Astra 捡纸团 5 次全成，跨障碍只成功 2 次。对照 9 款模型、18 项任务的成功和失败录像。")
    select = "".join(f'<button type="button" class="toggle" data-col="{i}" aria-pressed="{str(i<4).lower()}">{model}</button>'
                     for i,model in enumerate(MODELS))
    heads = "".join(f'<th scope="col" data-col="{i}">{model}</th>' for i,model in enumerate(MODELS))
    rows = []
    for task,zh_name in TASKS.items():
        meta = next(v for (k,_),v in groups.items() if task==k)
        name = tr(meta["task"],zh_name)
        unit = tr("goals","目标") if meta["unit"]=="goal" else tr("trials","试次")
        row = f'<tr id="{task}"><th scope="row"><a class="anchor" href="#{task}">{e(name)} #</a><small>{PLATFORMS[meta["platform"]][zh]} · {unit}</small></th>'
        for i,model in enumerate(MODELS):
            r = groups.get((task,model))
            cell = f'<td data-col="{i}">'
            if r is None:
                row += cell+f'<span class="na" title="{tr("Unreported","未报告")}">—</span></td>'
                continue
            count, n = r["full_success"],r["n"]
            bar = "yes" if count==n else "no" if count==0 else "some"
            cell+=f'<b>{count}<span>/{n}</span></b><i class="meter {bar}" style="--fill:{count/n*100:g}%"></i>'
            for key,label in [("success",tr("Pass","成功")),("failure",tr("Miss","未完成"))]:
                sample = r["examples"][key]
                if not sample:
                    continue
                assert sample["url"].startswith(src["dataset"]+"/blob/"+src["revision"]+"/recordings/")
                note = f'{sample["view"]} · {sample["seconds"]:g}s'
                cell+=f'<a class="clip {key}" href="{e(sample["url"])}" title="{e(note)}" aria-label="{e(model+" · "+name+" · "+label)}">{label} ↗</a>'
            row+=cell+"</td>"
        rows.append(row+"</tr>")
    report = f'<a href="{src["report"]}">Current Robotics ↗</a>'
    data = f'<a href="{prefix}currentdojo.json">JSON</a>'
    method = f'<a href="{git}/tree/main/benchmarks/currentdojo">{tr("Method and code","复算方法与代码")} ↗</a>'
    html = f'''<a class="back" href="../">← {tr("All tests","全部实测")}</a>
<section class="board"><div class="byline"><span>CurrentDojo · 2026-12-13</span><span>{report} · {method} · {data}</span></div>
<h1>{title}</h1><p class="summary">{desc}</p>
<p class="source">{tr("860 scored records from Current Robotics. Counts show full completions per trial or mobile goal. A dash means no published result. Clips can be sped up, edited or partial.",
"按 Current Robotics 的 860 条计分记录复算。每格显示完整成功数和总数，移动双臂按目标计，其余按试次计。横线表示没有报告。录像可能加速、剪辑或只保留部分过程。")}</p>
<p class="boardlinks"><a href="pairs/">{tr("Compare any two models on the same task", "同一项任务，两款模型谁做得好？")} →</a> · {tr("13 of 344 comparisons change leaders when you count finished jobs instead of average progress.", "从平均进度改看成功次数，344 组对比里有 13 组换了领先者。")}</p>
<div class="modelpicker" id="picker" hidden><div class="pills">{select}</div>
<button type="button" id="allmodels">{tr("Show all","全选")}</button><button type="button" id="resetmodels">{tr("Reset","重置")}</button></div>
<div class="scroller" tabindex="0" role="region" aria-label="{title}"><table><thead><tr><th scope="col">{tr("Task","实测任务")}</th>{heads}</tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>
<p class="source">{tr("Source labels are preserved. Some mobile goals combine attempts. Each group has five or ten records. Scores from different task sets aren’t pooled. Each available outcome links to one recording selected by documented rules.",
"沿用原始成败标记，未重判录像。移动任务的一个目标可包含多次尝试。每组 5 或 10 条，各模型的任务覆盖不同，因此不做综合排名。每种已出现的结果各链接一条录像。")}</p>
<p class="boardlinks">{tr("Separate experiment", "另一个实验")} · <a href="../case/agent-as-policy/?watch=grip">{tr("Astra vs Opus on a YAM arm. Compare their fastest assembly runs.", "Astra 和 Opus 用 YAM 机械臂装配。同看各自最快的一次。")} →</a></p>
<p class="boardlinks"><a href="{src["manifest_page"]}">{tr("Source manifest","原始清单")} ↗</a> · <a href="{src["leaderboard"]}">{tr("Official leaderboard","官方榜单")} ↗</a> · {method} · {data}</p></section>'''
    obj = {"@context":"https://schema.org", "@type":"Dataset","url":url,"name":"CurrentDojo · "+title,
        "description":desc,"isBasedOn":src["manifest_page"],"citation":src["report"],
        "creator":{"@type":"Organization","name":"AI in the Wild","url":root_url},
        "distribution":{"@type":"DataDownload","encodingFormat":"application/json","contentUrl":root_url+"currentdojo.json"}}
    return html,title,desc,obj
