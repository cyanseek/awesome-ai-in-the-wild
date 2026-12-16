"""Short excerpts, direct sources and outcomes for the bilingual catalogue."""
from html import escape
from urllib.parse import urlsplit, parse_qs
import re

DATASET = "https://github.com/google-deepmind/perception_test"
LICENSE = "https://creativecommons.org/licenses/by/4.0/"
CASE = "cup-video"
# id / case / source field / start in creator's player / bilingual labels, title, result
CLIPS = [
    ("glass", CASE, "", 0, ("Tallest glass", "哪只最高"),
     ("Which glass is tallest?", "只问哪只杯子最高。"),
     ("Agnify asked the models to track the tallest glass that received water. Only the stemmed glass qualifies.",
      "Agnify 要求找出接过水的杯子里最高的那只。答案是高脚杯。")),
    ("dice", "dice", "Reveal", 39, ("Dice", "猜骰子"),
     ("Astra called a three. It was a three.", "Astra 猜 3，开出来是 3。"),
     ("The clip includes the starting face, motion and sound. A different roll fooled the model.",
      "视频有起始朝向、运动和声音。另一位作者重新掷，第一次就猜错了。")),
    ("miss", "dice", "Another miss", 18, ("Another roll", "换人再掷"),
     ("First guess 4. Actual roll 1.", "第一次猜 4，开出来是 1。"),
     ("The creator revealed the answer before adjusting the simulation. Only the first guess was blind.",
      "作者揭晓后才调整模拟参数。后面即使拟合出 1，也只有第一猜能算盲测。")),
    ("movie", "movie", "", 26, ("Reflected light", "白纸猜电影"),
     ("Light on paper gave away the movie.", "一张白纸，认出了《大话西游》。"),
     ("The creator shows A Chinese Odyssey Part One. The 36-second input was silent. Astra could use code, web search and Douban’s Top 250 list.",
      "作者展示的片名是《大话西游之月光宝盒》。反光视频 36 秒，无声。候选限定豆瓣 Top 250，允许写代码和联网。")),
    ("typing", "poetry-clip", "", 180, ("Typing sounds", "键盘声猜诗"),
     ("The reveal was a poem by Su Shi.", "视频揭晓的是苏轼《赠刘景文》。"),
     ("The prompt already specified a poem. This edited clip cannot establish what else was available to the model.",
      "题目开头就限定了古诗。剪辑无法证明模型只收到了键盘声。换成别人的录音，结果也变了。")),
    ("poets", "typing-claude", "Video", 0, ("Another poem", "再听一组"),
     ("The author reports a hit for Astra and a miss for Claude.", "作者说 Astra 猜中，Claude 猜错。"),
     ("The author says the prompt did not change. The original thread includes a Claude screenshot and the audio post. Model version and total trials for Claude are unknown.",
      "作者称提示词没换。帖子附 Claude 失手截图和键盘录音。Claude 版本和完整试次未披露。")),
    ("letters", "pen-four-choice", "", 31, ("Handwriting", "听笔猜字"),
     ("Ten out of ten, three ways.", "同一套四选一，三种输入都答对了。"),
     ("One writer, the same ten A–D questions. Audio only, silent video and both scored 10/10. One audio load was retried.",
      "同一人写的十道 A 到 D 选择题。只听声、只看静音视频、一起看和听，各得 10/10。一次音频读取失败后重开。")),
]
CROSS = {
    "dice": ("miss", "Watch the miss", "看失手那次"),
    "miss": ("dice", "Watch the hit", "看猜中那次"),
    "poets": ("keyboard", "A failed repeat", "换人后没复现"),
    "typing": ("zhihu-miss", "A different recording", "换份录音就猜错"),
    "letters": ("nine-characters", "Without choices", "去掉选项，九字对六字"),
}
CREDIT = {"dice":"李莫游", "miss":"北荒孤鳩"}
TERMS = {
    "bottle-cap": "Six Easy Tasks SET Codex robot robotics benchmark bottle cap original videos 真实世界 机械臂 机器人 真机视频 拧瓶盖 盖瓶盖",
    "robot-tools": "RoboDojo-RC Tier 1 Robocurve coding agents Claude Code Gemini Antigravity Codex robot benchmark videos harness Claude 同题 真机视频 机器人 机械臂 立瓶子 盖笔帽",
    "cup-video": "Perception Test tallest cup glass tracking HOTA 玻璃杯 杯子高度 最高的杯子 对比",
    "shredder": "shredder paper shredded documents reconstruction shredded paper 碎纸机 碎纸还原 碎纸复原 拼回 碎纸条",
    "torn-paper": "shredded paper torn paper reconstruction 纸片 拼纸 复原",
    "movie": "reflected light white paper movie screen reflection 白纸猜电影 光影 反光 屏幕 识别电影",
    "white-paper": "white paper light reflection 反射光 反光 屏幕",
    "dice": "dice roll cup sound audio 骰子 听骰子 猜点数 盲猜 骰盅",
    "eye": "reading reflection eyes 眼睛 眼球 倒影 反光 阅读",
    "four-photos": "geolocation photos places GeoGuessr 图片定位 看图识地 地点 照片定位",
    "location": "geolocation photos landmarks GeoGuessr 图片定位 看图识地 地点 照片定位",
    "lecco": "geolocation photos GeoGuessr 看图识地 照片定位",
    "pen-four-choice": "笔迹 看笔 听笔 识字 手写 四选一 听声猜字 handwriting pen sounds",
    "nine-characters": "笔迹 看笔 听笔 识字 手写 反例 handwriting pen",
    "water-pours": "水量 倒水 听声 water volume pouring",
}
for key in ("keyboard","typing-claude","zhihu-poem","zhihu-miss","zhihu-keyboard","poetry-clip","poem","typing"):
    TERMS[key] = "typing keyboard sounds keystrokes 键盘声 听键盘 打字声 键盘声音" + (
        " poem 古诗" if key in ("typing-claude","zhihu-poem","zhihu-miss","poetry-clip","poem") else "")
TITLES = {
    "shredder": ("Can GPT-6.3 Astra reconstruct shredded documents?", "GPT-6.3 Astra 能还原碎纸机处理的文件吗？"),
    "movie": ("GPT-6.3 Astra identified a movie from light on white paper", "GPT-6.3 Astra 看白纸反光猜电影"),
    "dice": ("GPT-6.3 Astra dice cup test, one hit and two misses", "GPT-6.3 Astra 猜骰子点数，有命中也有失手"),
    "keyboard": ("GPT-6.3 Astra and Claude on typing sounds", "GPT-6.3 Astra 与 Claude 听键盘声猜字的结果"),
    "typing-claude": ("GPT-6.3 Astra vs Claude on keyboard sounds, a creator’s report", "GPT-6.3 Astra 与 Claude 听键盘声猜诗，原片与失手截图"),
    "zhihu-poem": ("Astra and GLM on the same keyboard recording", "知乎实测，Astra 与 GLM 听同一段键盘声猜古诗"),
    "zhihu-miss": ("When GPT-6.3 Astra missed on a different typing recording", "换一段键盘录音，GPT-6.3 Astra 连字数都猜错了"),
    "four-photos": ("Where were these four photos taken? GPT-6.3 Astra on image geolocation", "看图识地，GPT-6.3 Astra 判断四张照片的拍摄地"),
    "eye": ("Reading text in eye reflections with GPT-6.3 Astra", "GPT-6.3 Astra 从眼睛倒影能读到什么？"),
    "cup-video": ("GPT-6.3 Astra vs GPT-6 Astra on the tallest glass", "GPT-6.3 Astra 与 GPT-6 Astra 对比，谁找到了最高的杯子？"),
    "poetry-clip": ("Can GPT-6.3 Astra name a poem from keyboard sounds?", "GPT-6.3 Astra 听键盘声猜诗，作者原片与输入条件"),
    "pen-four-choice": ("Can GPT-6.3 Astra hear which letter someone wrote?", "GPT-6.3 Astra 听笔尖声音做四选一，音视频对照"),
}


def source(case, key):
    return case["more"][key] if key else case["source"]


def original_player(href, start):
    url = urlsplit(href)
    match = re.fullmatch(r'/video/(BV[a-zA-Z0-9]+)/', url.path)
    if url.hostname != "www.bilibili.com" or not match:
        raise ValueError(href)
    assert int(parse_qs(url.query)["t"][0]) >= start
    return "https://player.bilibili.com/player.html?bvid=" + match[1] + "&autoplay=1&muted=1&danmaku=0&t=" + str(start)


def video_object(zh, base_url, page):
    return {"@type":"VideoObject", "name":TITLES[CASE][zh],
        "description": ("原始题目片段，三个杯子接水。无声节选，模型结果由 Agnify 单独报告。" if zh else
                        "A muted excerpt of three glasses in Perception Test video 5988. Agnify separately reports the two model outputs."),
        "contentUrl":base_url+"clips/glasses.mp4","thumbnailUrl":base_url+"clips/glasses.jpg",
        "url":page, "license":LICENSE, "duration":"PT7S", "uploadDate":"2026-12-16T08:41:21Z",
        "isBasedOn":DATASET, "creditText":"Perception Test, video_5988 · © 2022 DeepMind Technologies Limited. Muted excerpt."}


def feature(data, zh, case=None):
    """The static answer and direct originals work without JavaScript."""
    tr = lambda a,b: b if zh else a
    records={x["id"]:x for x in data}
    selected=[item for item in CLIPS if not case or item[1]==case]
    if not selected:
        return ""
    home = case is None
    base = ("../" if zh else "") + ("" if home else "../../")
    cases = "case/" if home else "../../case/"
    start = selected[0][0]
    lines = [f'<section id="watch" class="watch{" brief" if not home else ""}" aria-label="{tr("Watch the tests","看演示")}">']
    if len(selected)>1:
        lines.append(f'<nav class="reelnav" aria-label="{tr("Choose a clip","选择视频")}">')
        for key,slug,src,t,tab,*_ in selected:
            url = cases+slug+"/" if home else source(records[slug],src)
            if home and key in ("miss", "poets"):
                continue
            lines.append(f'<a href="{escape(url)}" data-show="{key}" aria-current="{str(key==start).lower()}">{tab[zh]}</a>')
        lines.append('</nav>')
    for key,slug,src,t,tab,title,detail in selected:
        item=records[slug]
        href=source(item,src)
        credit=escape(CREDIT.get(key,item["creator"]))
        video = key == "glass"
        hidden = "" if key==start else " hidden"
        lines.append(f'<div class="episode" data-episode="{key}"{hidden}>')
        if video:
            label=tr("A person pours water into the tallest of three glasses. Muted 7-second excerpt.","向三个杯子中最高的高脚杯倒水。原始题目，静音节选 7 秒。")
            lines.append(f'''<div class="projector"><video controls muted loop playsinline preload="none" poster="{base}clips/glasses.jpg" width="1024" height="576" aria-label="{label}"><source src="{base}clips/glasses.mp4" type="video/mp4"><a href="{base}clips/glasses.mp4">{label}</a></video></div>''')
        else:
            srcurl=escape(original_player(href,t))
            lines.append(f'''<div class="projector" data-player="{srcurl}" data-label="{escape(tab[zh])} · {credit}"><a class="playlink" href="{escape(href)}">▶ {tr("Play on Bilibili","在 B 站观看")} · {t//60}:{t%60:02d}</a></div>''')
        lines.append(f'<div class="outcome"><div class="micro">{tr("7s · Original task footage","7 秒 · 原始题目片段") if video else f"GPT-6.3 Astra · {credit}"}</div><h2>{escape(title[zh])}</h2>')
        if video:
            lines.append(f'''<div class="answers"><div><b>GPT-6.3 Astra</b> <strong>{tr("All three","三只都选了")}</strong></div>
<div><b>GPT-6 Astra</b> <strong>{tr("The stemmed glass","只选高脚杯")}</strong></div></div>''')
        lines.append(f'<p>{escape(detail[zh])}</p><div class="sources">')
        if video:
            lines.append(f'<a href="{href}">{tr("See Agnify’s boxes","看 Agnify 的标注")} ↗</a>')
        else:
            lines.append(f'<a href="{escape(href)}">{tr("Open on Bilibili","看 B 站原片")} ↗</a>')
        if key == "typing":
            pair_url = escape(records["typing-claude"]["more"]["Video"])
            inline = 'data-show="poets" ' if home else ''
            lines.append(f'<a {inline}href="{pair_url}">{tr("Another author tried Claude","另一位作者还试了 Claude")} →</a>')
        if key == "poets":
            lines.append(f'<a href="{item["more"]["Claude screenshot"]}">{tr("Claude screenshot","看 Claude 失手截图")} ↗</a>')
        if key in CROSS:
            target,en,cn=CROSS[key]
            if target in ("dice","miss"):
                url=records["dice"]["more"]["Another miss" if target=="miss" else "Reveal"]
                lines.append(f'<a data-show="{target}" href="{escape(url)}">{tr(en,cn)} →</a>')
            else:
                lines.append(f'<a href="{cases+target}/">{tr(en,cn)} →</a>')
        if home:
            lines.append(f'<a href="{cases+slug}/">{tr("Test details","实测条件")} →</a>')
        share = cases+slug+"/?clip="+key
        lines.append(f'<a class="shareclip" href="{share}">{tr("Share clip","分享片段")}</a>')
        lines.append('</div>')
        if video:
            lines.append(f'''<div class="credit"><a href="{DATASET}">Perception Test #5988</a> · © 2022 DeepMind Technologies Limited · <a href="{LICENSE}">CC BY 4.0</a> · {tr("Muted excerpt","静音节选")}</div>''')
        else:
            lines.append(f'<div class="credit">{tr("Video hosted by Bilibili","视频来自哔哩哔哩")} · {credit} · {t//60}:{t%60:02d}</div>')
        lines.append('</div></div>')
    lines.append('</section>')
    return "\n".join(lines)
