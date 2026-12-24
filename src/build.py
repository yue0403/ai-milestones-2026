"""Build both editions and the offline reader using only Python's standard library."""
import json
import re
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

import graphics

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
    # An outcome may be documented in one field and still unknown in another.
    return list(dict.fromkeys(e["topics"] + e.get("potentialTopics", [])))


def check_references(texts, allowed, context):
    cited = [sorted(re.findall(r"\[[^\]\n]+\]\(#([a-z0-9-]+)\)", text)) for text in texts]
    if (cited[0] != cited[1] or not set(cited[0]) <= allowed
            or any(text.count("](") != len(links) for text, links in zip(texts, cited))):
        raise ValueError(f"Check bilingual event references in {context}")


def read_data():
    d = load(SRC / "overview.json")
    d["events"] = sorted((e for p in sorted((SRC / "records").glob("*.json"))
                          for e in load(p)), key=chronological_key)
    d["features"] = load(SRC / "features.json")
    d["groups"] = list(graphics.groups())
    indexes = {item["id"]: item["number"] for item in d["themes"]}
    members = [key for group in d["groups"] for key in group["ids"]]
    if sorted(members) != sorted(indexes) or d["features"].keys() != indexes.keys():
        raise ValueError("Every topic needs one group and one reading example")
    records = {e["id"]: e for e in d["events"]}
    for key, example in d["features"].items():
        pair(example["q"])
        pair(example["a"])
        if indexes[key] not in records[example["event"]]["topics"]:
            raise ValueError(f"Example lacks an observed effect in {key}")
    evidence = d["evidence"]
    date.fromisoformat(evidence["reviewDate"])
    for field, value in evidence.items():
        if field in ("type", "access", "role"):
            for translation in value.values():
                pair(translation)
        elif field != "reviewDate":
            pair(value)
    ids = set()
    for item in d["themes"] + d["periods"] + d["events"]:
        key = item["id"]
        if key in ids or not re.fullmatch("[a-z][a-z0-9-]*", key):
            raise ValueError(f"Invalid or duplicate id: {key}")
        ids.add(key)
        for field in ("title", "short", "intro", "season", "what", "now", "future"):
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
        if len({r["url"] for r in e["sources"]}) != len(e["sources"]):
            raise ValueError(f"Duplicate URL: {k}")
        for r in e["sources"]:
            pair(r["label"])
            pair(r["note"])
            for key in ("type", "access", "role"):
                if r[key] not in evidence[key]:
                    raise ValueError(f"Unknown {key}: {k} {r[key]}")
            if r["url"].startswith("https://arxiv.org/") and not re.search(r"v[0-9]+$", r["url"]):
                raise ValueError(f"Pin the reviewed arXiv version for {k}")
            if "group" in r and not re.fullmatch(r"[a-z0-9-]+", r["group"]):
                raise ValueError(f"Bad work identifier: {k}")
            u = urlsplit(r["url"])
            if u.scheme != "https" or not u.netloc or re.search(r'[\s<>]', r["url"]):
                raise ValueError(f"Invalid source: {k} {r}")
        dates = []
        cited_urls = {r["url"] for r in e["sources"]}
        for step in e.get("trail", []):
            pair(step["text"])
            stamp = step["date"]
            if not re.fullmatch(r"\d{4}(-\d{2}(-\d{2})?)?", stamp):
                raise ValueError(f"Invalid evidence date for {k}")
            date.fromisoformat(stamp + {4: "-01-01", 7: "-01", 10: ""}[len(stamp)])
            if stamp > evidence["reviewDate"] or stamp[:4] < day[:4]:
                raise ValueError(f"Evidence outside the review window for {k}")
            if not step["refs"] or not set(step["refs"]) <= cited_urls:
                raise ValueError(f"Unlinked evidence in {k} at {stamp}")
            dates.append(stamp)
        if "trail" in e and (dates != sorted(set(dates)) or len(dates) < 2):
            raise ValueError(f"Check evidence timeline for {k}")
    for n, t in enumerate(d["themes"], 1):
        if t["number"] != n or not any(n in topic_ids(e) for e in d["events"]):
            raise ValueError(f"Invalid or unused topic: {t['id']}")
    event_ids = {e["id"] for e in d["events"]}
    check_references(d["intro"], event_ids, "intro")
    for e in d["events"]:
        for field in ("what", "now", "future"):
            if field in e:
                check_references(e[field], event_ids - {e["id"]}, f"{e['id']}, {field}")
    return d


bookmarks = load(SRC / "bookmarks.json")
data = read_data()
themes, periods, events = data["themes"], data["periods"], data["events"]
evidence = data["evidence"]
sources = {r["url"] for e in events for r in e["sources"]}
by_id = {e["id"]: e for e in events}
groups = {p["id"]: [e for e in events if e["period"] == p["id"]] for p in periods}
years = events[0]["date"][:4] + "–" + data["asOf"][:4]
timeline = ["AI 大事记", "AI Timeline"]
filters = ["按影响领域查阅", "Browse by impact"]


def a(name):
    return f'<a name="{name}"></a>\n\n'


def md(title, url):
    return f"[{title}]({url})"


def join(links):
    return " · ".join(links)


def filename(t):
    return f"{t['number']:02}-{t['id']}.md"


def evidence_flags(e):
    if "now" not in e:
        return []
    primary = [r for r in e["sources"] if r["role"] in ("effect", "both")
               and r["access"] in ("text", "abstract")]
    if not primary:
        return ["pending"]
    flags = []
    if all(r["type"] == "company" for r in primary):
        flags.append("corporate")
    elif all(r["type"] == "company" or r.get("participant") for r in primary):
        flags.append("involved")
    if all(r["access"] == "abstract" for r in primary):
        flags.append("limited")
    return flags


def refs(e, l):
    flags = [evidence[k][l] for k in evidence_flags(e)]
    summary = join([evidence["summary"][l] + f" ({len(e['sources'])})"] + flags)
    lines = [f"<details>\n<summary>{summary}</summary>"]
    groups = [r.get("group") for r in e["sources"]]
    for r in e["sources"]:
        label = md(r["label"][l], r["url"].replace("(", "%28").replace(")", "%29"))
        tags = [evidence[key][r[key]][l] for key in ("role", "type", "access")]
        if r.get("participant"):
            tags.append(evidence["participant"][l])
        if r.get("group") and groups.count(r["group"]) > 1:
            tags.append(evidence["shared"][l] + " " + str(1 + groups.index(r["group"])))
        lines.append(f"- {label}　{join(tags)}<br>\n  " + r["note"][l])
    return "\n\n".join(lines + ["</details>"])


def history(e, l):
    steps = e["trail"]
    by_url = {r["url"]: r for r in e["sources"]}
    span = steps[0]["date"][:4] + "–" + steps[-1]["date"][:4]
    lines = [f"<details>\n<summary>{evidence['trail'][l]} · {span}</summary>"]
    for step in steps:
        citations = join(md(by_url[url]["label"][l], url.replace("(", "%28").replace(")", "%29"))
                         for url in step["refs"])
        lines.append(f"- **{step['date']}**　{step['text'][l]}　{citations}")
    return "\n\n".join(lines + ["</details>"])


def table(columns, rows):
    def row(r):
        return "| " + " | ".join(r) + " |"
    return "\n".join([row(columns), row([":---"] * len(columns))] + [row(r) for r in rows])


def topic_path(l, t):
    return f"book/{LANGS[l]}/{filename(t)}"


by_topic = {t["id"]: t for t in themes}


def related_events(t):
    return [e for e in events if t["number"] in topic_ids(e)]


def guide(l):
    rows = []
    for group in data["groups"]:
        key = group["ids"][0]
        question = md(data["features"][key]["q"][l], topic_path(l, by_topic[key]))
        links = [md(by_topic[k]["short"][l], topic_path(l, by_topic[k])) for k in group["ids"]]
        rows.append([f"![](assets/{key}.svg)", "**" + question + "**", join(links)])
    return table(["", ["从一个问题读起", "Start with a question"][l], ["相关领域", "Explore topics"][l]], rows)


def questions(l):
    rows = []
    for t in themes:
        key = t["id"]
        anchor = (a("science").strip() if key == "health" else "") + a(key).strip()
        items = related_events(t)
        path = topic_path(l, t)
        rows.append([anchor + md(t["short"][l], path), md(data["features"][key]["q"][l], path),
                     str(len(items))])
    return table([["领域", "Topic"][l], ["你可能想问", "A question to explore"][l],
                  ["件数", "Events"][l]], rows)


def annual(l, items, topic=None):
    key = "years/" + topic["id"] if topic else "years"
    total = len(items)
    observed = sum(topic["number"] in e["topics"] if topic else "now" in e for e in items)
    prefix = "../../" if topic else ""
    status = (["在本领域", "in this topic"] if topic
              else ["在至少一个领域", "in at least one topic"])
    label = [f"每格代表一件大事，按发生年份排列。{observed} 件{status[0]}已有影响记录（绿色），另有 {total-observed} 件尚待观察（橙色）。",
             f"Each square marks one event by year. Green marks {observed} events with documented effects {status[1]}. Orange marks {total-observed} that still await evidence."][l]
    if observed == total:
        label = [f"每格代表一件大事，按发生年份排列。{total} 件均有本领域的影响记录。",
                 f"Each square marks one event by year. All {total} have documented effects in this topic."][l]
    alt = ["按年份排列的收录事件", "Entries by year"][l]
    return "!" + md(alt, f"{prefix}assets/{key}.svg") + "\n\n" + label


def evidence_example(l):
    alt = ["2020 年试用，2023 年初稿估计效率提高 14%，2024 年修订为 15%，2025 年期刊版沿用修订值。",
           "Pilot in 2020. A 2023 estimate of 14% was revised to 15% in 2024 and retained in the 2025 journal article."][l]
    caption = ["一家软件公司在 2020 年试用 AI 助手。研究人员在 2023 年估计，客服平均每小时多解决了 **14%** 的问题。调整样本后，同一研究将估计值修订为 **15%**。两个数字的差异来自研究修订，不能用来衡量逐年的效率变化。",
               "In 2020, a software firm tested an AI assistant. In 2023, researchers estimated that support staff resolved **14%** more issues per hour. After revising the sample, they updated that estimate to **15%**. These figures cannot tell us how productivity changed from year to year."][l]
    case = md(["查看研究与各版原文", "Read the study and its revisions"][l], LANGS[l] + ".md#support")
    return "!" + md(alt, "assets/support-" + LANGS[l] + ".svg") + "\n\n" + caption + " " + case


def visuals():
    save("assets/cover.svg", graphics.cover(data, years, len(sources)))
    for group in data["groups"]:
        save("assets/" + group["ids"][0] + ".svg", group["icon"])
    start, end = int(events[0]["date"][:4]), int(data["asOf"][:4])
    save("assets/years.svg", graphics.chronology(events, start, end))
    for t in themes:
        save("assets/years/" + t["id"] + ".svg",
             graphics.chronology(related_events(t), start, end, t["number"]))
    support = by_id["support"]
    dates = [support["date"][:4]] + [s["date"][:4] for s in support["trail"][:3]]
    if dates != ["2020", "2023", "2024", "2025"]:
        raise ValueError("Review the support study diagram against the new source dates")
    steps = [
        (dates[0], ("开始试用", "一家软件公司", "引入客服助手"), ("Pilot", "A software firm", "tests an AI assistant")),
        (dates[1], ("工作论文", "5,179 名客服", "效率提高 14%"), ("Working paper", "5,179 agents", "14% more issues/hr")),
        (dates[2], ("修订稿", "5,172 名客服", "效率提高 15%"), ("Revision", "5,172 agents", "15% more issues/hr")),
        (dates[3], ("期刊发表", "沿用 15% 的估计", "新手进步更明显"), ("Journal article", "Estimate stays at 15%", "Newer staff gain more")),
    ]
    for l, code in enumerate(LANGS):
        save(f"assets/support-{code}.svg", graphics.evidence_strip(steps, l))



def review_index():
    batch = load(SRC / "watch" / "review-2026-12-24.json")
    for key, row in batch.items():
        pair(row["notes"])
        if not set(row["added"]) <= {r["url"] for r in by_id[key]["sources"]}:
            raise ValueError("Unlinked review reference: " + key)
    for lang, code in enumerate(LANGS):
        lines = [["# 27 条企业披露的复核记录", "# Reviewing 27 company-based accounts"][lang],
                 join([md(["年表", "Timeline"][lang], "../" + code + ".md"),
                       md(["English", "中文"][lang], "review-" + LANGS[1-lang] + ".md"),
                       md(["采集与审核", "Collection and review"][lang], "watch/README.md")]),
                 ["2026-12-24　这 27 条原先只有企业资料支持影响。点击标题查看原条目和出处。新增研究有时测的是另一种结果，不能替企业数字作证。下表保留这次复核的判断。",
                  "24 December 2026. These 27 entries originally relied on companies alone for evidence of effects. Follow a title for the entry and citations. Additional research sometimes measures a different outcome and cannot verify company figures. This table records the review at that date."][lang]]
        for heading, keys in [
                (["仍只有企业披露", "Company accounts only"], [k for k in batch if not batch[k]["added"]]),
                (["新增材料有项目方参与", "Additional material involving project participants"],
                 [k for k in batch if k in ("firesat", "industrial-copilot")]),
                (["补入其他观察、实验或档案", "Other observations, experiments and records added"],
                 [k for k in batch if batch[k]["added"] and k not in ("firesat", "industrial-copilot")])]:
            rows = [[md(by_id[k]["title"][lang], f"../{code}.md#{k}"), batch[k]["notes"][lang]] for k in keys]
            lines += [f"## {heading[lang]} · {len(keys)}",
                      table([["事件", "Event"][lang], ["核实到哪一步，还缺什么", "Findings and open questions"][lang]], rows)]
        save(f"src/review-{code}.md", "\n\n".join(lines))


def home():
    tracked = sum(bool(e.get("trail")) for e in events)
    # In the overview each example must lead into its own language edition.
    intros = [text.replace("](#", f"]({lang}.md#") for lang, text in zip(LANGS, data["intro"])]
    lines = ["# !" + md(join(data["title"]), "assets/cover.svg"),
             "**" + join([md("中文大事记", "zh-CN.md"), md("English edition", "en.md"),
                            md("按问题查阅", "#questions"), md("按年代查阅", "#timeline"),
                            md("下载离线版 · Offline reader", OFFLINE)]) + "**",
             intros[0],
             '<details>\n<summary>English introduction</summary>\n\n' + intros[1] + '\n\n</details>',
             a("questions") + "## AI 如何影响我？",
             guide(0),
             join([md(f"查看全部 {len(themes)} 个问题", "zh-CN.md#themes"),
                   md(f"All {len(themes)} questions in English", "en.md#themes")]),
             '<details>\n<summary>Browse by topic in English</summary>\n\n' + guide(1) + '\n\n</details>',
             '## 几年后再看，AI 让客服效率提高了多少？', evidence_example(0),
             '<details>\n<summary>How the evidence changed over time</summary>\n\n' + evidence_example(1) + '\n\n</details>',
             a("timeline") + "## " + join(timeline),
             annual(0, events) + " 数量反映本项目的收录范围。",
             f"{years}　·　{len(events)} events　·　{len(themes)} topics　·　{len(sources)} source URLs　·　Through {data['cutoff'][1]}",
             table(["时期", "中文 · English", "件数"],
                   ([p["span"], md(p["title"][0], "zh-CN.md#" + p["id"]) + "<br>" +
                     md(p["title"][1], "en.md#" + p["id"]), str(len(groups[p["id"]]))] for p in periods)),
             "## 阅读与查证 · Reading and sources",
             f"离线版可按时期、领域和关键词筛选。选择“证据截至”年份，可回看 {tracked} 条事件的历年资料选编，比较当时已能查到什么。试读[客服助手与工作效率](zh-CN.md#support)、[仓库机器人与工伤](zh-CN.md#kiva)或[乳腺癌筛查](zh-CN.md#masai-detection)。“待观察”表示该领域仍缺少结果证据。",
             f"Filter the downloaded reader by period, topic and keyword. Choose an evidence year for a selection of dated sources across {tracked} entries. Try [AI assistants in customer support](en.md#support), [warehouse injuries](en.md#kiva) or [breast screening](en.md#masai-detection). “Pending evidence” marks an outcome still unverified in that field.",
             f"事件截至 {data['cutoff'][0]}。信源复核于 {evidence['reviewDate']}。每条事件下可展开核对说明。链接按网址去重，同一论文的摘要、工作稿和期刊版可能对应多个网址。",
             f"Sources reviewed on {evidence['reviewDate']}. Expand the notes under each event to see what was checked. Different URLs may refer to the same study.",
             join([md("编写与来源说明 · Editorial notes", "src/README.md"),
                   md("27 条复核记录", "src/review-zh-CN.md"), md("Review of 27 entries", "src/review-en.md"),
                   md("采集与追踪 · Monitor", "src/watch/README.md"), md("信源检查工具 · Source checker", "src/source_check.py")])]
    save("README.md", "\n\n".join(lines))


def topic_index(l, t):
    base = f"../../{LANGS[l]}.md"
    n = t["number"]
    related = related_events(t)
    feature = data["features"][t["id"]]
    read = md(["阅读原条目与来源", "Read the entry and sources"][l], base + "#" + feature["event"])
    lines = [a(t["id"]) + "# " + t["title"][l],
             join([md(["完整年表", "Full timeline"][l], base),
                   md(["其他领域", "Other topics"][l], base + "#themes"),
                   md(["English", "简体中文"][l], f"../{LANGS[1-l]}/{filename(t)}")]),
             "## " + feature["q"][l],
             "> " + feature["a"][l] + " " + read,
             ["## 相关大事记", "## Related milestones"][l] + f" · {len(related)}",
             annual(l, related, t)]

    def row(e):
        title = md(e["title"][l], base + "#" + e["id"])
        if n not in e["topics"]:
            title += " · *" + data["pending"][l] + "*"
        return [a(e["id"]).strip() + stamp(e, l), title]

    lines.append(table([["时间", "Date"][l], ["事件", "Event"][l]], (row(e) for e in related)))
    lines.append(md(filters[l], base + "#themes") + "　·　" + data["cutoff"][l])
    save(topic_path(l, t), "\n\n".join(lines))


def entry(l, e):
    kind = data["kinds"][e["kind"]-1][l]
    prefix = a("afterword") if e["id"] == "iea-power" else ""
    lines = [prefix + a(e["id"]) + f"### {stamp(e, l)}　{e['title'][l]}",
             f"*{kind}*　{e['what'][l]}"]
    if "now" in e:
        first, *comparison = e["now"][l].split("\n\n")
        lines.append("**" + ["已经发生的影响", "Observed effects"][l] + "**　" + first)
        for note in comparison:
            lines.append("**" + evidence["comparison"][l] + "**　" + note)
    if "future" in e:
        lines.append("**" + evidence["forecast"][l] + "**　" + e["future"][l])
    links = []
    for n in topic_ids(e):
        topic = themes[n-1]
        title = topic["short"][l]
        if n not in e["topics"]:
            title += ["（待观察）", " (pending evidence)"][l]
        links.append(md(title, topic_path(l, topic) + "#" + e["id"]))
    lines.append("**" + ["影响领域", "Topics"][l] + "**　" + join(links))
    if e.get("trail"):
        lines.append(history(e, l))
    lines.append(refs(e, l))
    return "\n\n".join(lines)


def previous_links(l):
    """Leave a compact route from old bookmarks to the current indexes."""
    lang = LANGS[l]
    current = {filename(t) for t in themes}
    for n, old in enumerate(bookmarks, 1):
        path = f"{n:02}-{old['id']}.md"
        if path in current:
            continue
        t = next(t for t in themes if t["id"] == old["id"])
        lines = [a(t["id"]) + "# " + md(t["title"][l], filename(t)),
                 join([md(["查看本领域的全部事件", "View all events in this topic"][l], filename(t)),
                       md(["所有影响领域", "All topics"][l], "../../README.md#questions")])]
        for k in old["events"]:
            lines.append(a(k) + md(by_id[k]["title"][l], f"../../{lang}.md#{k}"))
        save(f"book/{lang}/{path}", "\n\n".join(lines))


def edition(l):
    lang = LANGS[l]
    nav = join([md(["项目首页", "Home"][l], "README.md"), md(timeline[l], "#timeline"),
                md(filters[l], "#themes"), md(["English", "简体中文"][l], LANGS[1-l] + ".md"),
                md(["下载离线版", "Offline reader"][l], OFFLINE)])
    lines = [f"# {data['title'][l]} · {years}", nav,
             [f"**{len(events)} 件大事 · {len(themes)} 个影响领域**　截至 {data['cutoff'][0]}",
              f"**{len(events)} milestones · {len(themes)} areas of impact**　Through {data['cutoff'][1]}"][l],
             data["intro"][l], data["method"][l],
             a("themes") + a("questions") + "## " + filters[l],
             ["点击问题，先读一个有出处的回答，再沿年表追踪。数字按领域统计，同一事件可以涉及多个领域。",
              "Choose a question for a short answer, sources and a timeline. An event can appear in more than one topic."][l],
             questions(l),
             a("timeline") + "## " + timeline[l],
             annual(l, events),
             table([["时间", "Dates"][l], ["历史阶段", "Period"][l]],
                   ([p["span"], md(p["title"][l], "#" + p["id"])] for p in periods))]
    for p in periods:
        lines.extend([a(p["id"]) + f"## {p['span']}　{p['title'][l]}", p["intro"][l]])
        lines.extend(entry(l, e) for e in groups[p["id"]])
        lines.append(nav)
    for t in themes:
        topic_index(l, t)
    previous_links(l)
    save(f"{lang}.md", "\n\n".join(lines))


def build():
    visuals()
    home()
    review_index()
    for l in (0, 1):
        edition(l)
    html = (SRC / "reader.html").read_text(encoding="utf-8")
    html = html.replace("__PROJECT_TITLE__", escape(join(data["title"])))
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    save("index.html", html.replace("__TIMELINE_DATA__", payload))
    print(f"{len(events)} events, {len(periods)} periods, {len(themes)} topics, {len(sources)} source URLs")


if __name__ == "__main__":
    build()
