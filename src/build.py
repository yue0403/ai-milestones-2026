"""Rebuild the bilingual GitHub guide and the offline edition with Python 3.9+."""
import json
import re
from pathlib import Path

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
DATA = json.loads((SRC / "guide.json").read_text(encoding="utf-8"))
LANGS = ("zh-CN", "en")
LABELS = ("简体中文", "English")
THEMES = DATA["themes"]
EVENTS = DATA["events"]
TOPICS = {t["id"]: t for t in THEMES}
EVENT = {e["id"]: e for e in EVENTS}
FILES = {t["id"]: f"{n:02}-{t['id']}.md" for n, t in enumerate(THEMES, 1)}
NUMBER = {t["id"]: f"{n:02}" for n, t in enumerate(THEMES, 1)}
GROUPS = {k: [e for e in EVENTS if e["theme"] == k] for k in TOPICS}
READER = "https://github.com/yue0403/ai-milestones-2026/raw/refs/heads/main/index.html"


def validate():
    assert len(TOPICS) == len(THEMES) and len(EVENT) == len(EVENTS)
    assert not set(TOPICS).intersection(EVENT)
    assert all(GROUPS.values())
    years = [int(e["date"][:4]) for e in EVENTS]
    assert years == sorted(years)
    for item in THEMES + EVENTS:
        assert re.fullmatch(r"[a-z0-9-]+", item["id"])
        for key in ("title", "question"):
            assert all(item[key]) and len(item[key]) == 2
        assert item["question"][0].endswith("？") and item["question"][1].endswith("?")
    for e in EVENTS:
        assert e["theme"] in TOPICS
        assert e["sources"] and all(s["url"].startswith("https://") for s in e["sources"])
        assert all(k in EVENT and k != e["id"] for k in e["related"])
        for key in ("takeaway", "what", "now", "future", "kind"):
            assert len(e[key]) == 2 and all(e[key])


def anchor(key):
    return f'<a name="{key}"></a>'


def link(label, url):
    return f"[{label}]({url})"


def table(headers, rows):
    def row(values):
        return "| " + " | ".join(values) + " |"
    return "\n".join([row(headers), row([":---"] * len(headers)), *map(row, rows)])


def save(path, parts):
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n\n".join(parts).strip() + "\n", encoding="utf-8")


def citation(sources, i):
    return " · ".join(link(s["label"][i], s["url"]) for s in sources)


def book_path(t, i):
    return f"book/{LANGS[i]}/{FILES[t['id']]}"


def summary(i):
    n, m = len(THEMES), len(EVENTS)
    return (f"**{n} 个主题 · {m} 件大事**　截至 {DATA['cutoff'][0]}",
            f"**{n} chapters · {m} milestones** Through {DATA['cutoff'][1]}")[i]


def cover():
    count = len({s["url"] for e in EVENTS for s in e["sources"]} | {DATA["noteSource"]["url"]})
    cols = ["中文分章", "从你关心的事读起", "English chapters"]
    rows = []
    for t in THEMES:
        num = NUMBER[t["id"]]
        rows.append([link(f"{num}　{t['title'][0]}", book_path(t, 0)),
                     t["question"][0], link(t["title"][1], book_path(t, 1))])
    chronological = []
    for e in EVENTS:
        theme = TOPICS[e["theme"]]
        pair = [link(e["title"][i], book_path(theme, i) + "#" + e["id"]) for i in range(2)]
        chronological.append([e["date"], *pair, NUMBER[e["theme"]]])
    parts = [
        "# 人工智能大事记 · AI Milestones",
        "**[中文全文](zh-CN.md)　·　[English edition](en.md)　·　[年份索引 / Timeline](#timeline)　·　"
        + link("下载离线检索版 / Offline reader", READER) + "**",
        f"1956–2026　｜　{len(THEMES)} 个主题　·　{len(EVENTS)} 件大事　·　{count} 份来源　｜　截至 {DATA['cutoff'][0]}",
        DATA["intro"][0], DATA["intro"][1],
        anchor("questions"), "## AI 如何影响我们的生活？ · How does AI affect our lives?",
        table(cols, rows),
        "**后记 · Afterword**　[AI 用电增长，谁承担成本？](zh-CN.md#afterword) · "
        "[Who pays for AI’s electricity use?](en.md#afterword)",
        "## 怎么读 · Reading the guide",
        "每条先给简短回答，再列出关键事件、已经发生的影响、潜在长期影响和证据来源。点击“接着读”可以顺着问题跨章阅读。下载离线版后，用浏览器打开即可同时检索中英文、按问题或年份浏览。",
        f"Each entry gives a short answer, the milestone, documented effects, a conditional outlook and sources. "
        f"Follow the related questions across chapters or download the reader to search both languages offline. "
        f"The guide covers {len(EVENTS)} milestones through {DATA['cutoff'][1]}.",
        anchor("timeline"), "## 年份索引 · Timeline",
        table(["年份 · Year", "事件", "Milestone", "章 · Ch."], chronological),
        "[回到问题目录 · Back to questions](#questions)",
        "问题目录和分章阅读方式参考了 [《高性价比人生指南》](https://github.com/eternity4719/HowToLiveBetter)。"
        "The question-led layout draws on [HowToLiveBetter](https://github.com/eternity4719/HowToLiveBetter).",
        "[勘误与补充 · Corrections](https://github.com/yue0403/ai-milestones-2026/issues) · "
        "[维护说明 · Updating the guide](src/README.md)"
    ]
    save("README.md", parts)


def chapter(th, i, single):
    lang, other = LANGS[i], LANGS[1-i]
    topic = th["id"]
    number = NUMBER[topic]
    alt = f"../{other}/{FILES[topic]}" if single else f"{other}.md"
    home = "../../README.md#questions" if single else "#themes"
    back = link(("问题目录", "Contents")[i], home)
    language = link(LABELS[1-i], alt + "#" + topic)
    parts = []
    if single:
        parts.append(" · ".join([back, link(("中文全文", "Full edition")[i], f"../../{lang}.md#{topic}"), language]))
    parts += [anchor(topic), ("# " if single else "## ") + number + " · " + th["title"][i],
              "> " + th["answer"][i]]
    if single:
        parts += [(f"本章收录 {len(GROUPS[topic])} 件大事　·　截至 {DATA['cutoff'][0]}", f"{len(GROUPS[topic])} milestones · Through {DATA['cutoff'][1]}")[i]]
    group = GROUPS[topic]
    parts.append("\n".join("- " + link(e["question"][i], "#" + e["id"]) for e in group))
    for idx, e in enumerate(group, 1):
        def related(key):
            other_event = EVENT[key]
            other_topic = other_event["theme"]
            base = FILES[other_topic] if single and other_topic != topic else ""
            return link(other_event["question"][i], base + "#" + key)
        nav = " · ".join([link(LABELS[1-i], alt + "#" + e["id"]),
                          link(("回到本章", "Chapter top")[i], "#" + topic), back])
        parts += [
            anchor(e["id"]),
            ("## " if single else "### ") + f"{number}.{idx}　{e['question'][i]}",
            "**" + e["takeaway"][i] + "**",
            f"**{e['date']} · {e['title'][i]}**　{e['what'][i]}",
            ("**已经发生的影响**　", "**Observed impact** ")[i] + e["now"][i],
            ("**潜在长期影响**　", "**Long-term outlook** ")[i] + e["future"][i],
            ("**证据** · ", "**Evidence** · ")[i] + e["kind"][i] + "　" + citation(e["sources"], i),
            ("**接着读**　", "**Related questions** ")[i] + " · ".join(map(related, e["related"])),
            nav
        ]
    if single:
        j = THEMES.index(th)
        nav = []
        for offset, label in [(-1, ("上一章", "Previous")), (1, ("下一章", "Next"))]:
            if 0 <= j + offset < len(THEMES):
                t = THEMES[j + offset]
                nav.append(link(label[i] + " · " + t["title"][i], FILES[t["id"]]))
        if j == len(THEMES) - 1:
            nav.append(link(("后记 · 人工智能与能源", "Afterword · AI and energy")[i], f"../../{lang}.md#afterword"))
        parts += ["---", "　|　".join(nav)]
    return parts


def volume(i):
    toc = [[link(NUMBER[t["id"]] + " · " + t["title"][i], "#" + t["id"]),
            t["question"][i], link(("分章阅读", "Open chapter")[i], book_path(t, i))] for t in THEMES]
    parts = ["# " + DATA["title"][i] + " · 1956–2026",
             " · ".join([link(("按年份查阅", "Timeline")[i], "README.md#timeline"),
                          link(LABELS[1-i], LANGS[1-i] + ".md"),
                          link(("离线检索", "Offline reader")[i], READER)]),
             summary(i), DATA["intro"][i],
             anchor("themes"), ("## 从问题开始", "## Start with a question")[i],
             table((["章节", "读者关心的问题", "单章"], ["Chapter", "What readers ask", "Read"])[i], toc),
             link(("后记 · 人工智能与能源", "Afterword · AI and energy")[i], "#afterword"),
             ("**选取标准**　", "**Selection criteria** ")[i] + DATA["method"][i]]
    for th in THEMES:
        if th["id"] == "health":
            parts.append(anchor("science"))  # Retain the previous edition’s shared chapter bookmark.
        parts += chapter(th, i, False)
        save(book_path(th, i), chapter(th, i, True))
    parts += [anchor("afterword"), ("## 后记 · AI 用电增长，谁承担成本？", "## Afterword · Who pays for AI’s electricity use?")[i],
              DATA["note"][i], citation([DATA["noteSource"]], i),
              link(LABELS[1-i], LANGS[1-i] + ".md#afterword") + " · " + link(("问题目录", "Contents")[i], "#themes")]
    save(LANGS[i] + ".md", parts)


if __name__ == "__main__":
    validate()
    cover()
    for lang_index in range(2):
        volume(lang_index)
    template = (SRC / "reader.html").read_text(encoding="utf-8")
    assert template.count("__TIMELINE_DATA__") == 1
    payload = json.dumps(DATA, ensure_ascii=False, indent=2).replace("</", "<\\/")
    save("index.html", [template.replace("__TIMELINE_DATA__", payload)])
