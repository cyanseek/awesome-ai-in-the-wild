"""Display published StationeryBench ratings alongside links to the publisher's recordings."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
from html.parser import HTMLParser
from html import escape as esc
from pathlib import Path

MARKER = "stationerybench-marker"
CLIPS = "stationerybench-paperclips"
VIDEOS = {
    MARKER: [(8,"Video 8","give_up",100),(6,"Video 6","done",50),(10,"Pass 10","done",100)],
    CLIPS: [(1,"Video","done",75)],
}
LABELS = [("Uncap the marker", "拔笔帽"), ("Pour paper clips", "倒回形针"),
          ("Pass the ruler", "两臂传尺"), ("Pull the middle sticky note", "抽出中间的便签"),
          ("Take out the eraser and close the lid", "取橡皮再合盖")]
ARCHIVE = Path(__file__).resolve().parents[1] / "docs" / "stationerybench.csv"


def counts():
    with ARCHIVE.open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))
    result = []
    for i in range(1,6):
        group = [r for r in rows if r["task"] == f"T{i}" and r["model"] == "GPT-6 Astra"]
        full = done = both = total = 0
        for r in group:
            count = int(r["count"])
            tagged = r["termination"] == "done"
            complete = r["progress"] == "100"
            total += count
            full += count * complete
            done += count * tagged
            both += count * (complete and tagged)
        if total != 20:
            raise ValueError(f"Missing trials for T{i}")
        result.append((total, full, done, both))
    return result


def render(x, zh, title, result, url, base, picture):
    def t(a,b):
        return b if zh else a

    code = x["id"]
    marker = code == MARKER
    other = CLIPS if marker else MARKER
    next_title = t("Pour paper clips","倒回形针") if marker else t("Uncap the marker","拔笔帽")
    links = x["more"]
    buttons, logs = "", ""
    for n,key,tag,points in VIDEOS[code]:
        vid, log = esc(links[key]), esc(links[f"Log {n}"])
        buttons += (f'<a class="rwatch" data-take="{n}" data-log="{log}" href="{vid}">'
                    f'#{n} · {tag} · {points}</a>')
        logs += f'<a href="{log}">#{n} {t("log","记录")} ↗</a>'
    note = (t("The publisher tags trial 8 as give_up. The label alone cannot establish why the run stopped.",
              "第 8 次的终止标签为 give_up。仅凭标签无法确定停机原因。") if marker else
            t("The prompt asked for some clips. The rubric also checks whether any missed the bowl and whether the robot released both objects.",
              "题目说倒些回形针。满分还要看有没有洒到碗外，以及机器人是否放开了两个物件。"))
    rows = counts()
    total, full, done, both = rows[0 if marker else 1]
    table = ""
    for i, (n, passes, tags, hits) in enumerate(rows):
        table += (f'<tr><th scope="row">T{i+1} · {t(*LABELS[i])}</th>'
                  f'<td>{passes}/{n}</td><td>{tags}</td><td>{hits}</td></tr>')
    thumb = f'<a href="{base+picture}" download="{code}.png">{t("Save card","保存结果卡")} ↓</a>' if picture else ""
    return f'''<article class="rc st" id="{code}"><div class="rc-lead">
<div class="rc-body"><div class="rc-kicker">StationeryBench · GPT-6 Astra · Inspect Robots</div>
<h1>{esc(title)}</h1><p>{result}</p>
<h2>{t("Watch the original trials","看真机原片")}</h2><div class="rc-watch">{buttons}</div>
<small>{t("Playback connects to Robocurve. Thinking pauses are cut.","选择播放后连接 Robocurve。原片删去了思考停顿。")}</small></div>
<div class="rc-plot"><div class="rc-score">
<div class="rc-dot-title"><b>{t(*LABELS[0 if marker else 1])}</b><span>{total} {t("trials","次")}</span></div>
<div class="st-big">{full} / {total}<span>{t("full credit","满分")}</span></div>
<p>{t(f"{done} trials tagged done. {both} earned full credit.",f"标为 done 的 {done} 次里，{both} 次满分。")}</p></div>
<div id="rc-player" hidden><div class="rfilm"></div><div class="rc-status">
<button type="button" id="rc-close">← {t("Scores","看分数")}</button>
<span id="rc-which" aria-live="polite"></span>
<a id="rc-out" rel="noreferrer" href="{x['source']}">{t("Original","原片")} ↗</a>
<a id="rc-log" rel="noreferrer" href="{x['source']}">{t("Log","记录")} ↗</a></div>
<p class="rerror" role="status" hidden>{t("Try the original clip or read the transcript.","请打开原片或查看操作记录。")}</p></div></div></div>
<div class="rc-evidence"><p>{note}</p><nav>{logs}
<a class="shareclip" href="{url}">{t("Copy link","复制链接")}</a>{thumb}</nav></div>
<section class="rc-all"><h2>{t("15 tagged done. Six of those got full credit.","15 次标为 done，其中 6 次满分。")}</h2>
<p>{t("Across all 100 attempts, the human grader awarded 100 points seven times, including one give_up. The grader knew which system ran each task.",
"100 次尝试中，人工打了 7 次满分，其中一次标为 give_up。评分者知道每次操作用的是哪个系统。")}</p>
<div class="st-table"><table><thead><tr><th>{t("Task","任务")}</th><th>{t("Full credit","满分")}</th><th>done</th><th>{t("Both","两者都有")}</th></tr></thead><tbody>{table}</tbody></table></div>
<p>{t("The CSV also includes MolmoAct2. The systems used different action interfaces and stopping rules. The CSV separates stop labels and human ratings.",
"CSV 另含 MolmoAct2。两套系统的动作接口与终止条件不同。终止标签和人工评分分列统计。")}</p>
<nav><a href="{x['source']}">Robocurve · {t("Prompt and rubric","题目与评分")} ↗</a>
<a href="{links['Run table']}">{t("All 200 trials","全部 200 次")} ↗</a>
<a href="{base}stationerybench.csv">CSV</a><a href="../{other}/">{next_title} →</a></nav>
</section></article>'''


class Report(HTMLParser):
    """Extract task, system, stop label and human score from the public all-runs table."""
    def __init__(self):
        super().__init__()
        self.rows, self.cells, self.cell = {}, None, None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.cells = []
        if tag == "td" and self.cells is not None:
            self.cell = ""

    def handle_data(self, text):
        if self.cell is not None:
            self.cell += text

    def handle_endtag(self, tag):
        if tag == "td" and self.cell is not None:
            self.cells.append(self.cell.strip())
            self.cell = None
        if tag == "tr" and self.cells is not None:
            if len(self.cells) == 9 and self.cells[1] in ("GPT-6 Astra", "MolmoAct2"):
                task, model, trial, points, stop = self.cells[:5]
                names = ["Uncap the marker","Pour paper clips into a lifted bowl",
                         "Hand a ruler between arms, cup to cup","Pull the middle sticky note from a stack",
                         "Open the box, take out an eraser, close the lid"]
                key = ("T"+str(names.index(task)+1), model, int(trial))
                if key in self.rows or not 1 <= key[2] <= 20:
                    raise ValueError("unexpected trial number")
                self.rows[key] = (stop, int(points))
            self.cells = None


def verify(path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != "3706482671ef0abc2e77de89c536038e12a626490aa7b47e52bb01244a02496d":
        raise ValueError("Unexpected StationeryBench report version")
    report = Report()
    report.feed(raw.decode("utf-8"))
    report.close()
    observed = Counter((t,m,label,points) for (t,m,_),(label,points) in report.rows.items())
    with ARCHIVE.open(encoding="utf-8", newline="") as source:
        expected = Counter()
        for r in csv.DictReader(source):
            expected[r["task"],r["model"],r["termination"],int(r["progress"])] += int(r["count"])
    if len(report.rows) != 200 or expected != observed:
        raise ValueError("unexpected trial histogram")
    print("Verified 200 rows from the public all-runs table")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source", type=Path, help="Saved StationeryBench report HTML")
    args = cli.parse_args()
    if args.source:
        verify(args.source)
    print("GPT-6 Astra | attempts | full | done | full and done")
    for task,data in zip(LABELS,counts()):
        print(task[0],*data,sep=" | ")
