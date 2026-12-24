"""Check both published editions, internal bookmarks and embedded offline data."""
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
pages = {p.resolve(): p.read_text(encoding="utf-8") for p in ROOT.rglob("*.md")}
anchors = {p: re.findall(r'<a name="([^"]+)"></a>', body) for p, body in pages.items()}
links = 0
for p, text in pages.items():
    assert len(anchors[p]) == len(set(anchors[p])), f"Duplicate anchors in {p}"
    # Literal Markdown examples in code spans are not links.
    text = re.sub(r"`[^`\n]+`", "", text)
    for target in re.findall(r'\]\(([^)]+)\)', text):
        url = urlsplit(target)
        if url.scheme or url.netloc:
            assert url.scheme == "https" and url.netloc, target
            continue
        dest = (p.parent / unquote(url.path)).resolve() if url.path else p
        assert dest.exists() and ROOT in dest.parents, (p, target)
        if url.fragment:
            assert unquote(url.fragment) in anchors[dest], (p, target)
        links += 1

html = (ROOT / "index.html").read_text(encoding="utf-8")
data, _ = json.JSONDecoder().raw_decode(html.split("const data = ", 1)[1])
assert "__TIMELINE_DATA__" not in html
overview = json.loads((ROOT / "src/overview.json").read_text(encoding="utf-8"))
assert overview == {k: v for k, v in data.items() if k not in {"events", "features", "groups"}}
assert data["features"] == json.loads((ROOT / "src/features.json").read_text(encoding="utf-8"))
assert sorted(k for g in data["groups"] for k in g["ids"]) == sorted(data["features"])
for g in data["groups"]:
    assert g["icon"] == (ROOT / "assets" / (g["ids"][0] + ".svg")).read_text(encoding="utf-8").strip()
assert f"<title>{escape(' · '.join(data['title']))}</title>" in html
assert all(set(t) == {"id", "short", "number", "title"} for t in data["themes"])
records = {e["id"]: e for f in (ROOT / "src/records").glob("*.json")
           for e in json.loads(f.read_text(encoding="utf-8"))}
assert len(data["events"]) == len(records)
for e in data["events"]:
    assert {k: v for k, v in e.items() if k != "period"} == records[e["id"]]
    assert any(r["role"] in ("both", "event") and r["access"] in ("text", "abstract")
               for r in e["sources"]), f"Missing evidence for event {e['id']}"
    if "now" in e:
        assert any(r["role"] in ("both", "effect") and r["access"] in ("text", "abstract")
                   for r in e["sources"]), f"Missing evidence for effects of {e['id']}"
        assert e["now"][0].count("\n\n") == e["now"][1].count("\n\n"), e["id"]
assert set(e["period"] for e in data["events"]) == {p["id"] for p in data["periods"]}
for graphic in (ROOT / "assets").rglob("*.svg"):
    assert ET.parse(graphic).getroot().tag == "{http://www.w3.org/2000/svg}svg"


def check_years(file, entries, topic=None):
    dots = ET.parse(ROOT / "assets" / file).findall(".//*[@data-event]")
    assert [dot.get("data-event") for dot in dots] == [e["id"] for e in entries]
    for dot, e in zip(dots, entries):
        observed = topic in e["topics"] if topic else "now" in e
        assert dot.get("fill") == ("#117868" if observed else "#c16b24")
        assert int(dot.get("x")) == 39 + 10 * (int(e["date"][:4]) - int(data["events"][0]["date"][:4]))


check_years("years.svg", data["events"])
for theme in data["themes"]:
    n = theme["number"]
    check_years(f"years/{theme['id']}.svg",
                [e for e in data["events"] if n in e["topics"] + e.get("potentialTopics", [])], n)
for l, lang in enumerate(("zh-CN", "en")):
    path = ROOT / f"{lang}.md"
    home = pages[ROOT / "README.md"]
    assert data["title"][l] in home and pages[path].startswith("# " + data["title"][l])
    assert data["intro"][l] in pages[path]
    assert data["intro"][l].replace("](#", f"]({lang}.md#") in home
    assert [s for s in anchors[path] if s in records] == [e["id"] for e in data["events"]]
    for event in data["events"]:
        section = pages[path].split(f'<a name="{event["id"]}"></a>', 1)[1].split('<a name=', 1)[0]
        assert event["what"][l] in section
        assert pages[path].count(event["what"][l]) == 1
        assert section.count("<details>") == section.count("</details>") == 1 + int("trail" in event)
        for step in event.get("trail", []):
            assert step["text"][l] in section and f"**{step['date']}**" in section, event["id"]
        for source in event["sources"]:
            assert source["note"][l] in section, event["id"]
            for field in ("type", "role", "access"):
                assert data["evidence"][field][source[field]][l] in section, event["id"]
            url = source["url"].replace("(", "%28").replace(")", "%29")
            assert f'[{source["label"][l]}]({url})' in section, (path, event["id"], url)
        for field, label in (("now", ("已经发生的影响", "Observed effects")),
                             ("future", data["evidence"]["forecast"])):
            assert (field in event) == (f"**{label[l]}**" in section), event["id"]
            if field in event:
                parts = event[field][l].split("\n\n")
                assert all(p in section for p in parts), event["id"]
                if field == "now":
                    assert section.count("**" + data["evidence"]["comparison"][l] + "**") == len(parts) - 1
    for theme in data["themes"]:
        n, k = theme["number"], theme["id"]
        f = ROOT / f"book/{lang}/{n:02}-{k}.md"
        related = [e for e in data["events"] if n in e["topics"] + e.get("potentialTopics", [])]
        assert anchors[f] == [k] + [e["id"] for e in related], f
        assert f"](book/{lang}/{f.name})" in pages[path]
        assert k in anchors[path] and theme["title"][l] in pages[f]
        example = data["features"][k]
        assert n in records[example["event"]]["topics"]
        assert example["q"][l] in pages[path] and example["q"][l] in pages[f]
        assert example["a"][l] in pages[f] and f"](book/{lang}/{f.name})" in home
        assert [key for key in re.findall(r"\]\(\.\./\.\./" + lang + r"\.md#([a-z0-9-]+)\)", pages[f])
                if key in records] == [example["event"]] + [e["id"] for e in related]
        for e in related:
            assert e["what"][l] not in pages[f], (f, e["id"])
            assert f'](book/{lang}/{f.name}#{e["id"]})' in pages[path]
            row = pages[f].split(f'<a name="{e["id"]}"></a>', 1)[1].splitlines()[0]
            assert f'[{e["title"][l]}](../../{lang}.md#{e["id"]})' in row, (f, e["id"])
            assert (data["pending"][l] in row) == (n not in e["topics"]), (f, e["id"])
    old = json.loads((ROOT / "src/bookmarks.json").read_text(encoding="utf-8"))
    for n, obj in enumerate(old, 1):
        f = ROOT / f"book/{lang}/{n:02}-{obj['id']}.md"
        assert set(obj["events"]) <= set(anchors[f])
assert anchors[ROOT / "zh-CN.md"] == anchors[ROOT / "en.md"]
print(f"{len(pages)} Markdown pages, {links} internal links, both languages and offline data verified.")
