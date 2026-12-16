"""A small cross-source comparison. Keep each measure and its source together."""
from html import escape
import json
from pathlib import Path

MODELS = ("GPT-6.3 Astra", "Claude Opus 5.5", "Claude Fable 5.2", "Gemini 4 Neon")
SHORT = ("Astra", "Opus", "Fable", "Neon")
PAPER = "https://zavo.ai/appliedresearch-bench"
ROOT = Path(__file__).resolve().parents[1]


def comparison(data):
    """A missing value is not a zero. Read both physical tasks from the scored manifest."""
    physical = json.loads((ROOT/"docs/currentdojo.json").read_text(encoding="utf8"))
    records = {c["id"]: c for c in data}
    def full(task):
        results = {g["model"]: g for g in physical["groups"] if g["task_id"] == task}
        return [f'{results[m]["full_success"]}/{results[m]["n"]}' for m in MODELS]
    tests = [
        ("apple-transfer", ("Move an apple", "搬苹果"), full("apple-transfer"),
         ("CurrentDojo · Goals completed. A mobile goal can include several attempts.",
          "CurrentDojo · 移动双臂，按完整达成的目标计。一个目标可能包含多次尝试。")),
        ("toaster-loading", ("Load a toaster", "把面包放进烤面包机"), full("toaster-loading"),
         ("CurrentDojo · Completed trials on fixed arms. Astra had five trials, the others ten.",
          "CurrentDojo · 固定双臂，按完整完成的试次计。Astra 试了 5 次，其他模型各 10 次。")),
        ("tracked-video", ("Pick the right object", "按描述选中视频里的物体"),
         ["97.3%", "92.7%", None, "96.0%"],
         ("Agnify · Correct target across 300 questions. Tracking quality is measured separately.",
          "Agnify · 300 题选对目标的比例。后续能不能持续跟住，要看另一项分数。")),
        ("meter", ("Read the exact value", "精确读出数值"),
         ["79.6%", "69.6%", "77.4%", "83.5%"],
         ("Roboflow · Exact-value OCR, all examples. High effort, Dec 14, 2026.",
          "Roboflow · 数值读取整组题的精确匹配率。2026 年 12 月 14 日，high 档。")),
        ("visible-dice", ("Detect objects in photos", "在照片中检测物体"),
         ["75.7%", "60.1%", "68.2%", "71.2%"],
         ("Roboflow · mAP@50 over 600 images. High effort, Dec 14, 2026. The dice are visible.",
          "Roboflow · 600 张图的 mAP@50。2026 年 12 月 14 日，high 档。示例图里的骰子直接可见。"))
    ]
    for slug,_,values,_ in tests:
        item = records[slug]
        for model, score in zip(MODELS, values):
            if score is not None:
                assert model in item["models"] and score in item["result"], (slug, model, score)
    return tests


def build(data, zh, base):
    tr = lambda a, b: b if zh else a
    index = {x["id"]:x for x in data}
    title = tr("GPT-6.3 Astra vs Claude and Gemini on real-world tasks",
               "GPT-6.3 Astra、Claude 和 Gemini 的真实场景实测对比")
    intro = tr("Opus moved the apple in 5/5 goals. It loaded the toaster in 0/10 trials. Astra finished 2/5 and 4/5.",
               "搬苹果，Opus 5/5。放面包，Opus 0/10。Astra 两项分别为 2/5 和 4/5。")
    items = []
    heading = tr("Astra vs Claude vs Gemini", "Astra、Claude、Gemini 同题对比")
    tests = comparison(data)
    body = [f'<a class="back" href="../">← {tr("All tests","全部实测")}</a>',
            f'<div class="matchup"><h1>{heading}</h1><p class="opening">{intro}</p>',
            '<p>'+tr("Green marks the highest reported value in each row. A dash means unavailable. Different units, no combined score.",
                     "绿色为每行最高值，横线表示未列成绩。各行单位不同，不计算总分。")+'</p>',
            '<div class="names">'+''.join('<span>'+m+'</span>' for m in MODELS)+'</div>']
    md = [f'**[{heading}]({base}compare/)**', '',
          '| '+tr("Task", "任务")+' | '+' | '.join(MODELS)+' |','| --- | ---: | ---: | ---: | ---: |']
    for i,(slug, labels, scores, detail) in enumerate(tests,1):
        item = index[slug]
        target = '../case/'+slug+'/'
        src = escape(item["source"])
        row_label = labels[zh]
        cells = []
        def magnitude(value):
            if value is None:
                return -1
            if value.endswith("%"):
                return float(value[:-1]) / 100
            n, d = value.split("/")
            return int(n) / int(d)
        maximum = max(map(magnitude, scores))
        for m,label,v in zip(MODELS,SHORT,scores):
            style = ' class="high"' if magnitude(v) == maximum else ''
            cells.append(f'<div><dt><span>{m}</span><b>{label}</b></dt><dd{style}>{v or "—"}</dd></div>')
        links = f'<a href="{src}">{tr("Source","出处")} ↗</a>'
        if slug in ("apple-transfer","toaster-loading"):
            fail = escape(item["more"]["Astra miss"])
            links = (f'<a href="{src}">{tr("Success","成功录像")} ↗</a>'
                     f'<a href="{fail}">{tr("Astra miss","Astra 失手")} ↗</a>'
                     f'<a href="../robots/?models=0,1,2,4#{slug}">{tr("All models","比较录像")} →</a>')
        body.append(f'''<section id="{slug}"><div class="match-label"><h2><a href="{target}">{row_label}</a></h2>
<p>{detail[zh]}</p><div class="match-links">{links}</div></div><dl>{"".join(cells)}</dl></section>''')
        items.append({'@type':'ListItem','position':i,'name':row_label,'url':base+'case/'+slug+'/'})
        md.append(f'| [{row_label}]({item["source"]}) | '+' | '.join(v or "—" for v in scores)+' |')
    md += ['',tr("Apple goals can include retries. The toaster counts trials. A dash means no reported score. Compare within each row.",
                 "苹果按目标计，允许多次尝试。面包按试次计。横线表示未列成绩。仅在同一行对比。")]
    keys = index['keyboard']
    body.append(f'''<aside><h2>{tr("What about typing sounds?","只听键盘声呢？")}</h2>
<p>{tr("Two people could not repeat the first result with the same recording. After a prompt change, Astra and Claude Fable each got fragments. The Fable version is unknown.",
       "两位朋友拿同一段录音都没复现第一次的结果。换了提示后，Astra 和 Claude Fable 都只答对部分文字。Fable 版本未披露。")}</p>
<div class="match-links"><a href="{escape(keys['more']['Follow-up'])}">{tr("Creator’s follow-up","作者后续")} ↗</a>
<a href="../case/keyboard/">{tr("What changed","实测条件")} →</a>
<a href="../case/typing-claude/?clip=poets">{tr("A different author tried Claude","另一位作者的 Claude 失手截图与原片")} →</a>
<a href="../case/zhihu-miss/">{tr("Different audio","换一段录音")} →</a></div></aside>
<aside><h2>{tr("Did they both reassemble the same paper?","两款模型拼过同一批碎纸吗？")}</h2>
<p>{tr("The four-document demonstration reports Astra only. Zavo separately tests programs on generated scans. Its Shredder score combines several measures, including whether neighboring pieces line up.",
       "四份文件那次实拍只有 Astra 的作者报告。另一个常被提到的 Zavo 碎纸测试，考的是程序处理生成的扫描图，综合计算相邻碎片的位置、方向等指标。")}</p>
<div class="match-links"><a href="../case/shredder/">{tr("Physical demonstration","实拍与反例")} →</a><a href="{PAPER}">{tr("Zavo’s generated tasks","Zavo 生成题规则")} ↗</a></div></aside>
</div>''')
    return '\n'.join(body), title, intro, {"@context":"https://schema.org","@type":"ItemList","name":title,
           "description":intro,"url":base+"compare/","itemListElement":items}, md
