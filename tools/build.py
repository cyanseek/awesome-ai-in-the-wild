"""Publish the same attributed results as HTML, Markdown, JSON and Atom. Python 3.10+."""
import hashlib
from html import escape as e
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit
import robots
import watch
import compare
import rc
import stationery
import assembly

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
PROJECT = "cyanseek/awesome-ai-in-the-wild"
GIT = "https://github.com/" + PROJECT
URL = "https://cyanseek.github.io/awesome-ai-in-the-wild/"
TITLE = "Awesome AI in the Wild"
UPDATED = "2026-12-17"
SOURCE = (ROOT / "data/cases.json").read_text(encoding="utf8")
DATA = json.loads(SOURCE)
MANIFEST = json.loads((DOCS / "share/manifest.json").read_text(encoding="utf8"))
KINDS = {"report": ("Self-report","用户自述"), "demo": ("Demo", "作者演示"), "mixed": ("Mixed results", "有反例"),
         "study": ("Study", "研究记录"), "benchmark": ("Benchmark", "多题评测")}
CATEGORIES = {"image": ("Image", "图像"), "video": ("Video", "视频"),
              "audio": ("Audio", "声音"), "robot": ("Robots", "机器人")}
ZH_LABELS = {"Opus trial 3":"Opus 第 3 次","Terra miss":"Terra 失手片段","Fable miss":"Fable 失手原片","Paper":"论文","Astra trial 2":"Astra 第 2 次","Astra grip":"Astra 第 5 次抓环","Opus grip":"Opus 第 3 次抓环",
    "Video 6":"第 6 次录像","Video 8":"第 8 次录像","Log 6":"第 6 次记录",
    "Log 8":"第 8 次记录","Log 10":"第 10 次记录","Log 1":"第 1 次记录",
    "Poem report":"猜中古诗的回答","Different recording":"另一段录音","Zhihu thread":"知乎讨论",
    "Author’s recording":"作者公开录音","Everyday text":"日常文字","Answer excerpt":"回答摘录","Zhihu comment":"知乎评论中的失误",
    "Question archive":"题目存档","Independent retest":"另一组尝试","Report":"结果报道","Results":"整套得分",
    "Separate test":"他人失误","Close-ups":"补近照","Dice clip":"骰子演示","Astra miss":"Astra 未完成","Compare":"逐项对照","Manifest":"计分清单",
    "Footage notes":"画面分析","Repost":"中文转载","Shredder":"碎纸机型号","Another test":"另一则中文实测","Another poem":"另一首诗",
    "Full video":"完整视频","Photo 4":"第 4 张","Opening":"开场","Setup":"拍摄条件","Reveal":"揭晓","Another miss":"再看一次失误","Another try":"读者反例",
    "Pass 10":"第 10 次通过","Pass 17":"第 17 次通过","Miss 1":"第 1 次没过","Teleoperation":"人工遥操作","Run table":"逐条记录",
    "Codex pass":"Codex 完成","Inspect Robots miss":"Inspect Robots 部分完成","More photos":"更多照片","Conditions":"作者置顶","Scores":"成绩","Method":"方法","Checks":"排查记录",
    "Product":"产品介绍","Correction":"作者更正","Follow-up":"后续","Context":"报道","Smaller text":"换小字",
    "Claude screenshot":"Claude 失手截图","Audio post":"作者录音帖","Prompt note":"提示说明",
    "Video":"视频","Code":"代码","中文":"中文报道"}
STALE = []


def save(name, body):
    target = ROOT / name
    body = body.rstrip() + ("\n" if body else "")
    if "--check" in sys.argv:
        if not target.exists() or target.read_text(encoding="utf8") != body:
            STALE.append(str(name))
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(body, encoding="utf8", newline="\n")


def validate():
    assert len({x["id"] for x in DATA}) == len(DATA)
    for x in DATA:
        assert re.fullmatch("[a-z0-9-]+", x["id"]) and x["creator"].strip()
        assert x["kind"] in KINDS and x["category"] in CATEGORIES
        assert x["models"] and all(m.strip() for m in x["models"])
        for s in (x,x["zh"]):
            for field in ("input","result"):
                assert s[field].strip() and "|" not in s[field] and "\n" not in s[field]
                assert s[field].count("**") % 2 == 0
        for href in [x["source"],*x["more"].values()]:
            u = urlsplit(href)
            assert u.scheme == "https" and u.hostname and not u.username
            assert not re.search(r'[\s<>"()\\]',href)


def plain(s):
    return s.replace("**","")


def rich(s):
    return re.sub(r"\*\*(.+?)\*\*",r"<strong>\1</strong>",e(s))


def origin(x):
    return {"x.com":"X", "www.bilibili.com":"Bilibili", "www.reddit.com":"Reddit",
            "zhuanlan.zhihu.com":"Zhihu","www.zhihu.com":"Zhihu","huggingface.co":"Hugging Face","www.youtube.com":"YouTube"}.get(urlsplit(x["source"]).hostname,"")


def tag(x):
    return " ".join([x["id"], x["category"], *x["models"],x["creator"],x["input"],
                     x["result"],x["zh"]["input"],x["zh"]["result"],watch.TERMS.get(x["id"],""),
                     "robot assembly benchmark 机械臂 机器人 装配 抓环 试次" if x["id"]==assembly.ID else ""]).lower()


def data_html(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(",",":")).replace("<",r"\u003c")


def preview(zh,code):
    key = ("zh/" if zh else "en/")+code
    meta = MANIFEST.get(key)
    if not meta:
        return None
    if code not in ("robots", "compare", "pairs"):
        x = next(c for c in DATA if c["id"] == (watch.CASE if code=="index" else code))
        s = x["zh"] if zh else x
        data = "\n".join((s["input"],s["result"]," · ".join(x["models"]),x["creator"]))
        if hashlib.sha256(data.encode("utf8")).hexdigest()!=meta["source"]:
            return None
    file = "share/"+key+".png"
    assert hashlib.sha256((DOCS/file).read_bytes()).hexdigest()==meta["sha256"]
    return file+"?v="+meta["sha256"][:9]


def case_path(x):
    return "case/" + x["id"] + "/"


def row_links(x,zh):
    return [(ZH_LABELS.get(k,k) if zh else k,v.replace(URL+"robots/",URL+"zh/robots/") if zh else v) for k,v in x["more"].items()]


def generate(zh):
    tr = lambda a,b: b if zh else a
    lang = tr("en","zh-CN")
    loc = tr("","zh/")
    other = tr("zh/","")
    selector = lambda x: x["zh"] if zh else x
    summary = tr("Real-world multimodal tests of GPT-6.3 Astra, Claude and Gemini. Compare audio, vision and robotics results side by side. Listen to keyboard audio and watch the original videos of shredded documents and robot manipulation. Check the test conditions and failed attempts.",
                 "GPT-6.3 Astra、Claude 和 Gemini 的真实世界多模态测评。从听键盘声、碎纸复原、白纸反光猜电影，到照片定位和机械臂操作。并排看声音、视觉和机器人任务的结果，点开原视频核对测试条件和失败案例。")
    def card(x,lead=False,single=False):
        s = selector(x)
        link = ("../../" if single else "") + case_path(x)
        model = " · ".join(x["models"])
        cat = x["category"]
        kind = x["kind"]
        aux = "".join(f'<a href="{e(h)}">{e(k)} ↗</a>' for k,h in row_links(x,zh))
        site = origin(x)
        src = tr("Original","原文") if not site else site
        action = tr("See the test","看实测")
        target = x["source"]
        if x["id"] == assembly.ID:
            action = tr("Watch both grips", "同看两边抓环")
            target = link + "?watch=grip"
        if x["id"] in rc.TITLES:
            action = tr("Watch all three" if x["id"]==rc.BOTTLE else "Compare setups", "三组同看" if x["id"]==rc.BOTTLE else "对照两组")
            target = link + ("?watch=trio" if x["id"] == rc.BOTTLE else "")
        if x["id"] in stationery.VIDEOS:
            action = tr("Watch trial ", "看第 ") + str(stationery.VIDEOS[x["id"]][0][0]) + tr("", " 次")
            target = link + "?watch=" + str(stationery.VIDEOS[x["id"]][0][0])
        if site in ["X","Bilibili","Reddit"]:
            action = tr("Open on ","看原帖 · ") + tr(site,"B 站" if site=="Bilibili" else site)
        elif site=="Zhihu":
            action=tr("Read on Zhihu","看知乎原文")
        elif site in ("Hugging Face","YouTube"):
            action=tr("Watch clip","看录像")
        cls = "story" + (" lead" if lead else "") + (" solo" if single else "")
        hero = '<div class="cover" aria-hidden="true"></div>' if lead else ""
        head = "h1" if single else "h2"
        code = x["id"]
        picture = preview(zh,code) if single else None
        if single and code == assembly.ID:
            return assembly.render(zh, "../../../" if zh else "../../", URL+loc+case_path(x), picture, GIT)
        if single and code in stationery.VIDEOS:
            return stationery.render(x, zh, s["input"], rich(s["result"]), URL+loc+case_path(x),
                                     "../../../" if zh else "../../", picture)
        if single and code in rc.TITLES:
            base = "../../../" if zh else "../../"
            return rc.render(x, zh, GIT, base+"robocurve.json", URL+loc+case_path(x), base+picture if picture else None)
        extra = f'<a class="save" href="{"../../../" if zh else "../../"}{picture}" download="{code}.png">{tr("Save card","保存结果卡")} ↓</a>' if picture else ""
        return f'''<article id="{code}" class="{cls}" data-cat="{cat}" data-kind="{kind}" data-model="{e(model.lower())}" data-q="{e(tag(x))}">
{hero}<div class="body"><div class="byline"><span class="category"><svg aria-hidden="true"><use href="#i-{cat}"/></svg>{CATEGORIES[cat][zh]}</span><span class="flag {kind}">{KINDS[kind][zh]}</span></div>
<{head}><a href="{link}">{e(s["input"])}</a></{head}>
<div class="model">{e(model)}</div>
<p>{rich(s["result"])}</p>
<div class="links"><a class="primary" href="{e(target)}">{action} <span>↗</span></a>{extra}
<a class="perma" href="{link}" title="{tr('Link to this result','这条结果的独立链接')}" aria-label="{tr('Share','分享')} {e(s["input"])}"><svg aria-hidden="true"><use href="#i-link"/></svg></a></div>
<div class="refs"><a href="{e(x["source"])}">{e(x["creator"])}</a>{aux}</div></div></article>'''

    def layout(path,body,title,desc,structured):
        base = "../"*len([p for p in (loc+path).split("/") if p])
        prefix = "../"*len([p for p in path.split("/") if p]) or "./"
        url = URL+loc+path
        picture = preview(zh,path.strip("/").split("/")[-1] or "index")
        social = ""
        if picture:
            social = f'<meta property="og:image" content="{URL+picture}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{e(desc)}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{URL+picture}">'
        svg = (ROOT/"tools/icons.svg").read_text(encoding="utf8")
        version = lambda name: hashlib.sha256((DOCS/name).read_text(encoding="utf8").encode("utf8")).hexdigest()[:9]
        study = ""
        if path.strip("/").split("/")[-1] in rc.TITLES.keys() | stationery.VIDEOS.keys():
            study = (f'<meta name="referrer" content="no-referrer"><link rel="stylesheet" href="{base}robocurve.css?v={version("robocurve.css")}">'
                     f'<script defer src="{base}robocurve.js?v={version("robocurve.js")}"></script>')
        if path == f"case/{assembly.ID}/":
            study = (f'<meta name="referrer" content="no-referrer"><link rel="stylesheet" href="{base}assembly.css?v={version("assembly.css")}">'
                     f'<script defer src="{base}assembly.js?v={version("assembly.js")}"></script>')
        return f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}"><link rel="alternate" hreflang="en" href="{URL+path}">
<link rel="alternate" hreflang="zh-CN" href="{URL}zh/{path}"><link rel="alternate" hreflang="x-default" href="{URL+path}">
<link rel="alternate" type="application/atom+xml" title="{TITLE}" href="{prefix}feed.xml">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website"><meta property="og:url" content="{url}"><meta property="og:site_name" content="{TITLE}">
{social}{study}
<meta name="theme-color" content="#fcfaf5"><link rel="icon" href="{base}mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="{base}site.css?v={version('site.css')}"><script defer src="{base}site.js?v={version('site.js')}"></script>
<script type="application/ld+json">{data_html(structured)}</script></head>
<body>{svg}<header><a class="brand" href="{prefix}"><img src="{base}mark.svg" width="37" height="37" alt="">AI in the Wild</a>
<nav><a href="{base+other+path}" lang="{tr('zh-CN','en')}">{tr('中文','English')}</a><a href="{GIT}">GitHub ↗</a>
<a class="contrib" href="{GIT}/issues/new/choose">{tr('+ Add a test','+ 补充实测')}</a></nav></header>
<main>{body}</main><footer><p>{tr('Results belong to the cited tests. One clip gives no success rate. See video credits and sources.','结果来自各条实测。单条视频无法给出成功率。每段视频都注明来源。')}</p>
<nav><a href="{GIT}/blob/main/VIDEO-CREDITS.md">{tr("Video credits","视频来源")}</a><a href="{GIT}">GitHub ↗</a><a href="{base}cases.json">JSON</a><a href="{base}llms.txt">llms.txt</a><a href="{prefix}feed.xml">Atom</a><a href="{GIT}/blob/main/CONTRIBUTING.md">{tr("Method","收录规则")}</a></nav></footer>
<div role="status" id="notice" hidden></div></body></html>'''
    def list_item(x):
        s=selector(x)
        return {"@type":"CreativeWork","name":s["input"],"url":URL+loc+case_path(x),
            "description":plain(s["result"]),"citation":[x["source"],*x["more"].values()],
            "keywords":x["models"],"inLanguage":lang}
    items = [{"@type":"ListItem","position":i,"item":list_item(x)} for i,x in enumerate(DATA,1)]
    listing = {"@context":"https://schema.org","@type":"ItemList","name":TITLE,
               "description":summary,"url":URL+loc,"itemListElement":items}
    def btn(k,label):
        return f'<button type="button" data-filter="{k}" aria-pressed="{"false" if k else "true"}">{label}</button>'
    filters = "".join(btn(k,v) for k,v in [("",tr("All","全部")),("gpt","GPT"),("claude","Claude"),
               ("gemini","Gemini"),("mixed",tr("Mixed results","有反例")),("robot",tr("Robots","机器人"))])
    label = tr("Search by model, test or author","搜索模型、实测或作者")
    body = f'''<section class="intro"><h1>{tr("Real-world AI tests", "现实世界的 AI 实测")}</h1><p>{tr("Original sources, hits and misses.", "结果、原片和反例放在一起。")}</p>
<div class="quicklinks"><a class="boardlink" href="compare/">{tr("Compare","同题对比")}</a>
<a class="boardlink" href="robots/">{tr("Robots","真机榜")}</a></div>
<span class="stamp">{UPDATED} <b>·</b> <span id="total" aria-live="polite">{len(DATA)}</span> {tr("tests","条")}</span></section>
<section aria-label="{tr('Filter results','筛选结果')}" id="tools" hidden><div class="pills">{filters}</div>
<label class="search"><svg aria-hidden="true"><use href="#i-search"/></svg><input type="search" id="q" aria-label="{label}" placeholder="{label}"></label></section>
{watch.feature(DATA,zh)}
<a class="robot-story" href="case/agent-as-policy/?watch=grip"><strong>{tr("Astra and Opus both went 5/5 on robot assembly.", "真机装配，Astra 和 Opus 都是 5 次全成。")}</strong>
<span>{tr("Slowest Astra run, 10.6 minutes. Fastest Opus run, 14.4.", "Astra 最慢 10.6 分钟，Opus 最快 14.4 分钟。")}</span>
<b>{tr("Watch their best runs", "同看各自最快的一次")} <span aria-hidden="true">→</span></b></a>
<a class="robot-story" href="case/stationerybench-marker/?watch=8"><strong>{tr("The run tagged give_up got 100/100.", "拔笔帽，标着 give_up 的那次拿了满分。")}</strong>
<span>{tr("Astra got 50/100 on a run tagged done.", "同一题，另一次标为 done，只得 50 分。")}</span>
<b>{tr("Watch trial 8","看第 8 次原片")} <span aria-hidden="true">→</span></b></a>
<a class="robot-story" href="case/bottle-cap/?watch=trio"><strong>{tr("Astra scored twice in 120 attempts.", "Astra 真机操作 120 次，得分 2 次。")}</strong>
<span>{tr("Both scores came from the same bottle task.", "两次都在给瓶子上盖。")}</span>
<b>{tr("Compare the three recordings","同看三段原片")} <span aria-hidden="true">→</span></b></a>
<a class="robot-story" href="robots/pairs/"><strong>{tr("Who stood the bottle up more often?", "谁让瓶子站起来的次数更多？")}</strong>
<span>{tr("Claude led on progress. Gemini finished 3 out of 5 to Claude’s 2.", "Claude 平均进度领先。各试 5 次，Gemini 立起 3 次，Claude 立起 2 次。")}</span>
<b>{tr("Compare 344 pairs", "看 344 组真机对比")} <span aria-hidden="true">→</span></b></a>
<div class="grid">''' + "\n".join(card(x,i==0) for i,x in enumerate(DATA)) + '</div>'
    body+=f'<p id="empty" hidden>{tr("No results for this combination.","没有找到符合条件的实测。")} <a href="./">{tr("Show all","显示全部")}</a></p>'
    title = tr("GPT-6.3 Astra, Claude & Gemini real-world AI demos | Awesome AI in the Wild",
               "GPT-6.3 Astra、Claude、Gemini 多模态实测合集与原视频 | AI in the Wild")
    save("docs/"+loc+"index.html",layout("",body,title,summary,listing))
    matchup, name, intro, meta, md = compare.build(DATA, zh, URL + loc)
    save("docs/"+loc+"compare/index.html", layout("compare/", matchup, name+" | AI in the Wild", intro, meta))
    table, label, lead, meta = robots.collection(zh,URL,GIT)
    save("docs/"+loc+"robots/index.html",layout("robots/",table,label+" · GPT-6.3 Astra, Claude, Gemini | AI in the Wild", lead,meta))
    for i,x in enumerate(DATA):
        s = selector(x)
        path=case_path(x)
        related = sorted([z for z in DATA if z!=x],key=lambda z:z["category"]!=x["category"])[:3]
        view = f'<a class="back" href="../../">← {tr("All tests","全部实测")}</a>'+card(x,x["id"]=="shredder",True)
        clip = watch.feature(DATA,zh,x["id"])
        if clip:
            view = view.replace("</a>", "</a>"+clip, 1)
        if "Claude" in " ".join(x["models"]) or x["id"] in ("shredder", "cup-video"):
            view+=f'<div class="pair-link"><a href="../../compare/">{tr("Compare GPT-6.3 Astra, Claude and Gemini","GPT-6.3 Astra、Claude 和 Gemini 同题对比")} →</a></div>'
        view+=f'<h2 class="more">{tr("More tests","更多实测")}</h2><div class="grid">'
        view+="".join(card(y).replace('href="case/', 'href="../../case/') for y in related)+'</div>'
        structured={"@context":"https://schema.org",**list_item(x)}
        page_title=watch.TITLES[x["id"]][zh] if x["id"] in watch.TITLES else s["input"]+" · "+x["models"][0]
        if x["id"] in rc.TITLES:
            page_title = rc.TITLES[x["id"]][zh]
            structured["isBasedOn"] = rc.DB["source"]
            structured["subjectOf"] = {"@type":"Dataset", "name":"Robocurve scores by task and setup", "url":URL+"robocurve.json"}
        if x["id"] == assembly.ID:
            page_title = tr("GPT-6 Astra vs Claude Opus 5 in robot assembly", "GPT-6 Astra 和 Claude Opus 5 真机装配实测") + " · Agent as Policy"
            structured["isBasedOn"] = x["source"]
            structured["subjectOf"] = {"@type":"Dataset", "name":"Agent as Policy · Table 2",
                                       "url":URL+"agent-policy.json", "isBasedOn":assembly.DB["dataset"]}
        if x["id"] in stationery.VIDEOS:
            page_title = "StationeryBench · GPT-6 Astra · " + s["input"]
            structured["isBasedOn"] = x["source"]
            structured["subjectOf"] = {"@type":"Dataset", "name":"StationeryBench termination and progress",
                                       "url":URL+"stationerybench.csv"}
        if x["id"] == watch.CASE:
            structured["@type"]="WebPage"
            structured["mainEntity"]=watch.video_object(zh, URL, URL+loc+path)
        page=layout(path,view,page_title+" | AI in the Wild",plain(s["result"]),structured)
        save("docs/"+loc+path+"index.html",page)
    utc = UPDATED+"T00:00:00Z"
    feed=[f'<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="{lang}">',
          f'<id>{URL+loc}</id><title>{TITLE}</title><link href="{URL+loc}feed.xml" rel="self"/>',
          f'<link href="{URL+loc}"/><updated>{utc}</updated><author><name>{TITLE}</name></author>']
    for x in DATA:
        u = URL+loc+case_path(x)
        s = selector(x)
        feed.append(f'<entry><id>{u}</id><title>{e(s["input"])}</title><link href="{u}"/><link href="{e(x["source"])}" rel="related"/><updated>{utc}</updated><summary>{e(plain(s["result"]))}</summary></entry>')
    save("docs/"+loc+"feed.xml","\n".join(feed+["</feed>"]))
    readme(zh,loc,tr,selector,summary,md)


def readme(zh,loc,tr,selector,summary,md):
    lead=DATA[0]
    base=URL+loc
    cup=base+"case/cup-video/"
    suffix=tr("en","zh")
    title=tr("GPT-6.3 Astra picked all three glasses. GPT-6 Astra picked the tallest.",
             "只问哪只杯子最高。GPT-6.3 Astra 选了三只，GPT-6 Astra 只选了高脚杯。")
    clip=tr("Play 7 seconds","看 7 秒原片")
    sub=tr("[中文实测视频 · 机器人、碎纸复原、键盘声与白纸反光](README.zh-CN.md)","[English](README.md)")
    lines=["# "+TITLE,"",f"**{title}**","",
        f"[**{clip}**]({cup}) · "+tr("[All tests]","[全部实测]")+"("+base+") · "+
        tr("[Compare models]","[同题对比]")+"("+base+"compare/) · "+tr("[Robot benchmark]","[真机榜]")+"("+base+"robots/) · "+sub,"",
        f'<a href="{cup}"><picture><source media="(prefers-reduced-motion: reduce)" srcset="docs/clips/glasses-{suffix}.jpg"><img src="docs/clips/glasses-{suffix}.webp" alt="{title}" width="850"></picture></a>',"",
        tr("[Agnify’s result](https://blog.agnify.ai/gpt-6-3-astra-grounded-video-qa/#where-it-loses-a-choice-it-leaves-open) · [Perception Test #5988](VIDEO-CREDITS.md) · © 2022 DeepMind Technologies Limited · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · Muted excerpt, added text.",
           "[Agnify 实测](https://blog.agnify.ai/gpt-6-3-astra-grounded-video-qa/#where-it-loses-a-choice-it-leaves-open) · [Perception Test #5988](VIDEO-CREDITS.md) · © 2022 DeepMind Technologies Limited · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · 静音节选，另加结果说明。"),"",
        " · ".join("["+name+"]("+base+"?clip="+key+")" for key,name in [
            ("dice",tr("The die landed on 3","猜中骰子")),("miss",tr("Another creator got a miss","换人再掷，猜错了")),
            ("movie",tr("A movie from reflected light","白纸猜电影")),("typing",tr("A poem from typing sounds","听键盘声猜诗")),("letters",tr("Hearing a handwritten letter","听笔猜字"))]),"",
        summary,"",
        tr("**[Original videos and misses]("+base+"?filter=mixed)** · [Reassemble four pages]("+base+"case/shredder/) · [A poem by sound]("+base+"?clip=poets) · [Reflected light]("+base+"?clip=movie) · [Robot arms]("+base+"case/bottle-cap/)",
           "**[再听一组键盘声]("+base+"?clip=poets)** · 作者称提示词不变，Astra 猜中，Claude 猜错。[作者原帖与失手截图](https://linux.do/t/topic/3362295/2)"),"",
        tr("Nobody told GPT-6.3 Astra how many documents went into the shredder. [Thijs says it recovered all four in 20 minutes.](%s)",
           "没人告诉 GPT-6.3 Astra 碎了几份文件。[作者说，20 分钟后，四份都拼了回来。](%s)")%lead["source"],"",
        "[JSON](data/cases.json) · [Raw JSON](https://raw.githubusercontent.com/cyanseek/awesome-ai-in-the-wild/main/data/cases.json) · [Agent skill](skills/ai-in-the-wild/SKILL.md) · "+tr("[Add a test]","[补充实测]")+"("+GIT+"/issues/new/choose)","",
        tr("Choose a view","按内容查看")+"  "+"  ·  ".join("["+v+"]("+URL+loc+"?filter="+k+")" for k,v in
         [("gpt","GPT"),("claude","Claude"),("gemini","Gemini"),("mixed",tr("Mixed results","有反例")),("robot",tr("Robots","机器人"))]),"",
        tr("| What did the model get? | What happened? | Sources |","| 给模型什么 | 结果 | 看现场 |"),"| --- | --- | --- |"]
    after_intro = lines.index(summary) + 3
    lines[after_intro:after_intro] = ["",
        tr("**[Compare 9 models on real robots]","**[对照 9 款模型的真机表现]")+"("+URL+loc+"robots/)** · "+
        tr("18 tasks, 860 scored records and 188 linked clips. GPT-6.3 Astra put paper in the bin 5/5 times. It finished the obstacle course 2/5 times.",
           "18 项任务、860 条计分记录、188 条录像链接。GPT-6.3 Astra 捡纸团 5 次全成，跨障碍只成功 2 次。")]
    board = preview(zh,"robots")
    if board:
        lines[after_intro+3:after_intro+3]=["[!["+tr("Full completions across two tasks","两项任务的完整成功次数")+"](docs/"+board.split("?")[0]+")]("+URL+loc+"robots/)",""]
    lines[after_intro+3:after_intro+3] = [
        tr("**[Claude led on progress. Gemini stood the bottle up more often.]",
           "**[Claude 的进度更高，Gemini 立起瓶子的次数更多。]")+"("+base+"robots/pairs/)** "+
        tr("Claude Fable 5.2 averaged 70% and finished 2/5. Gemini 4 Neon averaged 60% and finished 3/5. See all 13 reversals in 344 comparisons.",
           "Claude Fable 5.2 平均进度 70%，成功 2/5。Gemini 4 Neon 平均进度 60%，成功 3/5。344 组对比中，有 13 组按两种指标选出了不同的赢家。"),""]
    insert = after_intro + 1
    lines[insert:insert] = [
        tr("**[GPT-6 Astra and Claude Opus 5 both went 5/5 on robot assembly.]",
           "**[真机装配，GPT-6 Astra 和 Claude Opus 5 都是 5 次全成。]")+"("+base+"case/agent-as-policy/?watch=grip)** "+
        tr("The slowest Astra run took 10.6 minutes. The fastest Opus run took 14.4. High effort, different tools.",
           "Astra 最慢 10.6 分钟，Opus 最快 14.4 分钟。两组都开高推理强度，用的工具不同。")+" "+
        tr("[Watch a miss]","[看六角环滑落]")+"("+base+"case/agent-as-policy/?watch=miss) · "+
        tr("[All 40 trials]","[看完整 40 次]")+"("+base+"case/agent-as-policy/#trials)","",
        tr("**[A marker run tagged give_up scored 100/100.]","**[拔笔帽，标为 give_up 的一次拿了满分。]")+"("+base+"case/stationerybench-marker/?watch=8)** "+
        tr("Astra scored 50 on [a run tagged done]","标为 done 的[第 6 次却只得 50 分]")+"("+base+"case/stationerybench-marker/?watch=6)"+
        tr(". [Pouring paper clips]","。[倒回形针，满分有多难？]")+"("+base+"case/stationerybench-paperclips/?watch=1) · "+
        tr("[Recount 200 trials](benchmarks/robocurve/stationery.md)","[复核 200 条](benchmarks/robocurve/stationery.zh-CN.md)"),"",
        tr("**[Two passes in 120 real robot trials. Watch three recordings side by side.]","**[双臂真机操作 120 次，只在上盖题得分两次。三段录像同看。]")+"("+base+"case/bottle-cap/?watch=trio)** "+
        tr("GPT-6.3 Astra in Codex. The judge checked cap placement. [GPT-6.2 Astra with different tools]","GPT-6.3 Astra 经 Codex 操作。判分只核对位置。[扶起三只瓶子，换个工具能差多少？]")+"("+base+"case/robot-tools/)",""] + md + [""]
    for x in DATA:
        s=selector(x)
        refs=" · ".join("["+k+"]("+v+")" for k,v in [(x["creator"],x["source"]),*row_links(x,zh)])
        lines.append("| **["+s["input"]+"]("+x["source"]+")**<br>"+", ".join(x["models"])+" | "+s["result"]+" | "+refs+" |")
    lines+=["",tr("A single clip gives no success rate. Inputs, tools and time limits differ. Each result links to its source. See [video sources and licenses](VIDEO-CREDITS.md).",
        "输入、工具和用时各异，单条视频无法给出成功率。每条都附有出处，[片源与许可](VIDEO-CREDITS.md)。"),"",
        tr("## Search offline","## 离线查询"),"",tr("Clone the repo and run with Python 3.10+. No dependencies or API key.","克隆仓库后用 Python 3.10+ 运行，无需安装其他依赖或提供密钥。"),"",
        "~~~sh","python tools/search.py --model Claude","python tools/search.py --kind mixed --json","python tools/search.py 键盘","~~~","",
        tr("## Try a simulation","## 自己跑仿真"),"",
        tr("[RoboShift](https://cyanseek.github.io/RoboShift/) lets you give a delivery job to a computer use agent and check the receiving camera. The lab runs locally. [Watch three simulated pushes](https://cyanseek.github.io/RoboShift/pointing/#replay) with different time limits. These simulations have separate scores from the real robot tests.",
           "[RoboShift](https://cyanseek.github.io/RoboShift/zh/) 可在本地给电脑操作助手派送货任务，查看收货相机，核对是否真的送达。也可[切换三种推法和判分时间](https://cyanseek.github.io/RoboShift/zh/pointing/#replay)。仿真结果与上面的真机成绩分开。"),"",
        tr("## Contribute","## 参与整理"),"",tr("Share the original link, model, input and outcome. Failed attempts and independent checks are especially useful. Leave out private data. [How to contribute](CONTRIBUTING.md)",
        "欢迎附上原片链接、模型、输入和结果，尤其是失败样本和独立复测。请勿提交私人资料。[收录规则](CONTRIBUTING.md)")+
        " · [Atom]("+URL+loc+"feed.xml) · [llms.txt]("+URL+"llms.txt)"]
    save(tr("README.md","README.zh-CN.md"),"\n".join(lines))


def build():
    validate()
    save("docs/.nojekyll","")
    save("docs/cases.json",SOURCE)
    save("docs/currentdojo.json",(robots.FOLDER/"currentdojo.json").read_text(encoding="utf8"))
    for zh in (False,True):
        generate(zh)
    import pairs
    pairs.build(writer=save)
    save("docs/robots/pairs/results.json",(robots.FOLDER/"real_pairs.json").read_text(encoding="utf8"))
    pages = [URL+lang+p for lang in ("","zh/") for p in ["","robots/","robots/pairs/","compare/"]+[case_path(x) for x in DATA]]
    save("docs/sitemap.xml",'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+
         "".join(f"<url><loc>{u}</loc></url>\n" for u in pages)+"</urlset>")
    save("docs/llms.txt", f"""# {TITLE}

> Real-world GPT-6.3 Astra, Claude and Gemini multimodal tests. Original videos, external measurements and counterexamples. One clip cannot establish a success rate.

## Start with the evidence

- [GPT-6.3 Astra vs Claude and Gemini]({URL}compare/) · [同题对比]({URL}zh/compare/). Five rows with source links and separate units. No pooled rank.
- [Plain-text repository mirror](https://raw.githubusercontent.com/{PROJECT}/main/README.md) and [public JSON](https://raw.githubusercontent.com/{PROJECT}/main/data/cases.json) for clients without HTML rendering.

- [Which glass is tallest?]({URL}case/cup-video/) Seven seconds of Perception Test video 5988. Compare Agnify's result for GPT-6.3 Astra and GPT-6 Astra. [Clip license]({GIT}/blob/main/VIDEO-CREDITS.md)
- [Shredded documents]({URL}case/shredder/), [typing sounds]({URL}case/keyboard/), [movie from reflected light]({URL}case/movie/) and [a missed dice roll]({URL}case/dice/?clip=miss).
- [Another typing test]({URL}case/typing-claude/?clip=poets). Creator’s 85-second video and a reported Claude miss. [Source](https://linux.do/t/topic/3362295)
- [中文实测与原视频]({URL}zh/) · [知乎的键盘声实验]({URL}zh/case/zhihu-poem/) · [另一份录音的反例]({URL}zh/case/zhihu-miss/) · [真机榜]({URL}zh/robots/).

## Sources

- [Bilingual JSON]({URL}cases.json): models, input, outcome, creator, original source, follow-up sources and Chinese summaries.
- [Agent as Policy · GPT-6 Astra vs Claude Opus 5 on robot assembly]({URL}case/agent-as-policy/) · [中文双视角]({URL}zh/case/agent-as-policy/). Both high-effort configurations passed 5/5. Mean successful run times were 9.2 and 22.2 minutes with different tools. [40 trial records and recording links]({URL}agent-policy.json) · [Original table]({assembly.DB["results"]}). The two chapter recordings are the fastest runs. Keep the three failures without recordings in the denominator.
- [GPT-6 Astra on StationeryBench]({URL}case/stationerybench-marker/) · [中文真机原片]({URL}zh/case/stationerybench-marker/). A marker trial tagged give_up earned full credit. All five [paper clip trials marked done]({URL}case/stationerybench-paperclips/) earned 75 points. [Stop labels and scores]({URL}stationerybench.csv) cover 200 trials including MolmoAct2. The action and stopping rules differ. [Verify all 200 counts]({GIT}/blob/main/benchmarks/robocurve/stationery.md).
- [GPT-6.3 Astra on Six Easy Tasks]({URL}case/bottle-cap/) · [中文上盖视频]({URL}zh/case/bottle-cap/). Both passes in 120 trials were on Bottle. The grader checks placement. Tightness remains unverified.
- [Codex vs Inspect Robots and other software]({URL}case/robot-tools/) · [中文真机对比]({URL}zh/case/robot-tools/). [Robocurve task scores]({URL}robocurve.json) and [recount instructions]({GIT}/tree/main/benchmarks/robocurve). Two suites, 792 records, 86 linked trials. Three ranking reversals in 24 within-track comparisons on RoboDojo-RC. Do not pool with CurrentDojo.
- [Physical robot results]({URL}robots/) and [derived JSON]({URL}currentdojo.json). CurrentDojo, 860 records, 9 models, 18 tasks, 188 linked recordings. A mobile goal may combine attempts. Missing groups are unreported.
- [Real robot head-to-heads]({URL}robots/pairs/) · [中文真机对比]({URL}zh/robots/pairs/). Mean progress and full completion disagree in 13 of 344 comparisons. [Derived pair scores]({URL}robots/pairs/results.json) include exact group counts and held-out comparisons. [Protocol]({GIT}/blob/main/benchmarks/currentdojo/REAL_PAIRS.md)
- [Method]({GIT}/blob/main/CONTRIBUTING.md)
- [中文]({URL}zh/)
- [Feed]({URL}feed.xml)
- [Agent skill]({GIT}/blob/main/skills/ai-in-the-wild/SKILL.md)

## Tests

"""+"\n".join(f'- [{x["input"]}]({URL+case_path(x)}) — {", ".join(x["models"])}. {plain(x["result"])} [Source]({x["source"]})' for x in DATA))
    if STALE:
        sys.exit("Regenerate with python tools/build.py: "+", ".join(STALE))
    print(f"{len(DATA)} cases, {len(pages)} pages")


if __name__=="__main__":
    build()
