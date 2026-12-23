"""Build both editions and the offline reader using only Python's standard library."""
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
OFFLINE = "https://github.com/yue0403/ai-milestones-2026/raw/refs/heads/main/index.html"
LANGS = ("zh-CN", "en")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, text):
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def pair(value):
    if not (isinstance(value, list) and len(value) == 2 and
            all(isinstance(x, str) and x.strip() for x in value)):
        raise ValueError(f"Missing translation: {value!r}")


def chronological_key(e):
    # Place northern autumn after summer without inventing an exact event date.
    return e["date"] + ("-09" if e.get("season") else "")


def stamp(e, l):
    if e.get("season"):
        return (e["date"] + " 年" + e["season"][0]) if not l else e["season"][1] + " " + e["date"]
    return e["date"]


def topic_ids(e):
    # A reader may reach one event from evidence in one chapter and a question in another.
    return list(dict.fromkeys(e["topics"] + e.get("potentialTopics", [])))


def read_data():
    d = load(SRC / "overview.json")
    d["events"] = sorted((e for p in sorted((SRC / "records").glob("*.json"))
                          for e in load(p)), key=chronological_key)
    ids = set()
    for item in d["themes"] + d["periods"] + d["events"]:
        key = item["id"]
        if key in ids or not re.fullmatch("[a-z][a-z0-9-]*", key):
            raise ValueError(f"Invalid or duplicate id: {key}")
        ids.add(key)
        for field in ("title", "short", "answer", "intro", "season", "what", "now", "future"):
            if field in item:
                pair(item[field])
    for item in d["kinds"] + [d[k] for k in ("title", "cutoff", "intro", "method", "pending", "pendingNote")]:
        pair(item)
    if [p["start"] for p in d["periods"]] != sorted(set(p["start"] for p in d["periods"])):
        raise ValueError("Period starts must increase")
    for e in d["events"]:
        k, day = e["id"], e["date"]
        if not re.fullmatch(r"\d{4}(-\d{2}(-\d{2})?)?", day):
            raise ValueError(f"Bad date: {k}")
        date.fromisoformat(day + {4: "-01-01", 7: "-01", 10: ""}[len(day)])
        if day > d["asOf"] or day < d["periods"][0]["start"]:
            raise ValueError(f"Outside edition: {k}")
        e["period"] = [p["id"] for p in d["periods"] if p["start"] <= day][-1]
        if not 1 <= e["kind"] <= len(d["kinds"]) or not e["sources"]:
            raise ValueError(f"Missing sources or category: {k}")
        if not topic_ids(e) or not e.get("what"):
            raise ValueError(f"Missing event or impact: {k}")
        for field, link_key in (("now", "topics"), ("future", "potentialTopics")):
            topics = e.get(link_key, [])
            if (field in e) != bool(topics):
                raise ValueError(f"{field} and {link_key} must agree for {k}")
            if len(set(topics)) != len(topics) or not all(1 <= t <= len(d["themes"]) for t in topics):
                raise ValueError(f"Invalid {link_key}: {k}")
        for r in e["sources"]:
            pair(r["label"])
            u = urlsplit(r["url"])
            if u.scheme != "https" or not u.netloc or re.search(r'[\s<>]', r["url"]):
                raise ValueError(f"Invalid source: {k} {r}")
    for n, t in enumerate(d["themes"], 1):
        for paragraph in t["now"]:
            cited = re.findall(r"\[[^\]\n]+\]\(#([a-z0-9-]+)\)", paragraph)
            if sorted(cited) != sorted(t["refs"]):
                raise ValueError(f"Check the inline citations in {t['id']}")
        relevant = {e["id"] for e in d["events"] if n in e["topics"]}
        if n != t["number"] or not t["refs"] or not set(t["refs"]) <= relevant:
            raise ValueError(f"Invalid citations in {t['id']}")
    return d


bookmarks = load(SRC / "bookmarks.json")
data = read_data()
themes, periods, events = data["themes"], data["periods"], data["events"]
sources = {r["url"] for e in events for r in e["sources"]}
by_id = {e["id"]: e for e in events}
groups = {p["id"]: [e for e in events if e["period"] == p["id"]] for p in periods}
years = events[0]["date"][:4] + "–" + data["asOf"][:4]
part1 = ["AI 发展大事记", "AI timeline"]
part2 = ["AI 如何影响人类社会？", "How does AI affect society?"]


def a(name):
    return f'<a name="{name}"></a>\n\n'


def md(title, url):
    return f"[{title}]({url})"


def join(links):
    return " · ".join(links)


def filename(t):
    return f"{t['number']:02}-{t['id']}.md"


def refs(e, l):
    return join(md(r["label"][l], r["url"].replace("(", "%28").replace(")", "%29")) for r in e["sources"])


def table(columns, rows):
    def row(r):
        return "| " + " | ".join(r) + " |"
    return "\n".join([row(columns), row([":---"] * len(columns))] + [row(r) for r in rows])


def home():
    lines = ["# 人工智能大事记 · AI & Human Society",
             "**" + join([md("中文全文", "zh-CN.md"), md("English edition", "en.md"),
                            md("按时间读 · Timeline", "#timeline"), md("按问题读 · Questions", "#questions"),
                            md("下载离线版 · Offline reader", OFFLINE)]) + "**",
             f"{years}　｜　{len(events)} 件大事 · {len(themes)} 个问题 · {len(sources)} 个来源链接　｜　截至 {data['cutoff'][0]}",
             *data["intro"], a("timeline") + "## 01　AI 发展大事记 · AI timeline",
             table(["时期 · Period", "中文版", "English", "条目 · Events"],
                   ([p["span"], md(p["title"][0], "zh-CN.md#" + p["id"]),
                     md(p["title"][1], "en.md#" + p["id"]), str(len(groups[p["id"]]))] for p in periods)),
             "[客服助手](zh-CN.md#support)在 2020 年试用，覆盖 5,172 名员工的研究到 2025 年才发表。年表把后续证据补在原事件下。最后两个时期以 2025 年 5 月 19 日为阅读分界。",
             "A [support assistant](en.md#support) was piloted in 2020. The study of 5,172 agents appeared in 2025. Later evidence is recorded with the original event. The final period starts on 19 May 2025.",
             a("questions") + "## 02　AI 如何影响人类社会？ · How does AI affect society?",
             table(["序号", "从问题读起", "Start with a question"],
                   ([f"{t['number']:02}"] + [md(t["title"][l], f"book/{LANGS[l]}/{filename(t)}") for l in (0, 1)] for t in themes)),
             "年表以已经发生的影响为主。标有“待观察”的事件，在该领域还缺少结果证据。下载离线版后，用浏览器打开即可检索两种语言。",
             f"Explore {len(events)} milestones and {len(themes)} questions through {data['cutoff'][1]}. Entries marked “Pending evidence” describe effects on that topic that remain unverified. Open the downloaded HTML in a browser to search both languages.",
             md("维护与来源说明 · Editorial notes", "src/README.md")]
    save("README.md", "\n\n".join(lines))


def chapter(l, t, separate=False):
    lang = LANGS[l]
    base = f"../../{lang}.md" if separate else ""
    head = "#" if separate else "###"
    anchor = t["id"]
    lines = []
    if separate:
        lines.append(join([md(["问题目录", "Questions"][l], "../../README.md#questions"),
                           md(["中文全文", "Full edition"][l], base + "#" + anchor),
                           md(["English", "简体中文"][l], f"../{LANGS[1-l]}/{filename(t)}")]))
    if not separate and anchor == "health":
        lines.append(a("science").rstrip())
    lines.extend([a(anchor) + f"{head} {t['number']:02} · {t['title'][l]}",
                  "> **" + ["核心结论", "Conclusion"][l] + "**　" + t["answer"][l],
                  "**" + ["已经发生的影响", "Observed effects"][l] + "**　"
                  + t["now"][l].replace("](#", "](" + base + "#"),
                  "**" + ["未来可能的影响", "Potential effects"][l] + "**　" + t["future"][l]])
    related = [e for e in events if t["number"] in topic_ids(e)]
    lines.append(f"{head}# " + ["相关历史事件", "Related milestones"][l] + f" · {len(related)}")
    if any(t["number"] not in e["topics"] for e in related):
        lines.append(data["pendingNote"][l])

    def row(e):
        bookmark = a(e["id"]).strip() if separate else ""
        title = md(e["title"][l], base + "#" + e["id"])
        if t["number"] not in e["topics"]:
            title += " · *" + data["pending"][l] + "*"
        return [bookmark + stamp(e, l), title]

    lines.append(table([["时间", "Date"][l], ["事件与史料", "Events and sources"][l]],
                       (row(e) for e in related)))
    if separate:
        idx = t["number"]
        links = [md(["返回目录", "Contents"][l], "../../README.md#questions")]
        if idx > 1:
            links.insert(0, md("← " + themes[idx-2]["short"][l], filename(themes[idx-2])))
        if idx < len(themes):
            links.append(md(themes[idx]["short"][l] + " →", filename(themes[idx])))
        lines.append(join(links) + "　·　" + data["cutoff"][l])
    else:
        lines.append(md(["返回问题目录 ↑", "Back to questions ↑"][l], "#themes"))
    return "\n\n".join(lines)


def entry(l, e):
    kind = data["kinds"][e["kind"]-1][l]
    prefix = a("afterword") if e["id"] == "iea-power" else ""
    lines = [prefix + a(e["id"]) + f"#### {stamp(e, l)}　{e['title'][l]}",
             f"*{kind}*　{e['what'][l]}"]
    if "now" in e:
        lines.append("**" + ["已经发生的影响", "Observed effects"][l] + "**　" + e["now"][l])
    if "future" in e:
        lines.append("**" + ["潜在影响", "Potential effects"][l] + "**　" + e["future"][l])
    links = []
    for n in topic_ids(e):
        topic = themes[n-1]
        title = topic["short"][l]
        if n not in e["topics"]:
            title += ["（待观察）", " (pending evidence)"][l]
        links.append(md(title, "#" + topic["id"]))
    lines.append("**" + ["影响领域", "Topics"][l] + "**　" + join(links))
    lines.append("**" + ["来源", "Sources"][l] + "**　" + refs(e, l))
    return "\n\n".join(lines)


def previous_links(l):
    """Leave a compact route from the old chapter paths to their current editions."""
    lang = LANGS[l]
    current = {filename(t) for t in themes}
    for n, old in enumerate(bookmarks, 1):
        path = f"{n:02}-{old['id']}.md"
        if path in current:
            continue
        t = next(t for t in themes if t["id"] == old["id"])
        lines = [a(t["id"]) + "# " + md(t["title"][l], filename(t)),
                 join([md(["打开新版章节", "Read the updated chapter"][l], filename(t)),
                       md(["全部问题", "All questions"][l], "../../README.md#questions")])]
        for k in old["events"]:
            lines.append(a(k) + md(by_id[k]["title"][l], f"../../{lang}.md#{k}"))
        save(f"book/{lang}/{path}", "\n\n".join(lines))


def edition(l):
    lang = LANGS[l]
    nav = join([md(["项目首页", "Home"][l], "README.md"), md(part1[l], "#timeline"),
                md(part2[l], "#themes"), md(["English", "简体中文"][l], LANGS[1-l] + ".md"),
                md(["下载离线版", "Offline reader"][l], OFFLINE)])
    lines = [f"# {data['title'][l]} · {years}", nav,
             [f"**{len(events)} 件大事 · {len(themes)} 个问题**　截至 {data['cutoff'][0]}",
              f"**{len(events)} milestones · {len(themes)} questions**　Through {data['cutoff'][1]}"][l],
             data["intro"][l], data["method"][l], a("timeline") + "## 01　" + part1[l],
             table([["时间", "Period"][l], ["历史阶段", "Chapter"][l]],
                   ([p["span"], md(p["title"][l], "#" + p["id"])] for p in periods))]
    for p in periods:
        lines.extend([a(p["id"]) + f"### {p['span']}　{p['title'][l]}", p["intro"][l]])
        for e in groups[p["id"]]:
            lines.append(entry(l, e))
        lines.append(nav)
    lines.extend([a("themes") + a("questions") + "## 02　" + part2[l],
                  table([["序号", "No."][l], ["问题", "Question"][l]],
                        ([f"{t['number']:02}", md(t["title"][l], "#" + t["id"])] for t in themes))])
    for t in themes:
        lines.append(chapter(l, t))
        save(f"book/{lang}/{filename(t)}", chapter(l, t, separate=True))
    previous_links(l)
    save(f"{lang}.md", "\n\n".join(lines))


def build():
    home()
    for l in (0, 1):
        edition(l)
    html = (SRC / "reader.html").read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    save("index.html", html.replace("__TIMELINE_DATA__", payload))
    print(f"{len(events)} events, {len(periods)} periods, {len(themes)} topics, {len(sources)} source URLs")


if __name__ == "__main__":
    build()
