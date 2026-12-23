"""Check both published editions, internal bookmarks and embedded offline data."""
import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
pages = {p.resolve(): p.read_text(encoding="utf-8") for p in ROOT.rglob("*.md")}
anchors = {p: re.findall(r'<a name="([^"]+)"></a>', body) for p, body in pages.items()}
links = 0
for p, text in pages.items():
    assert len(anchors[p]) == len(set(anchors[p])), f"Duplicate anchors in {p}"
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
records = {e["id"]: e for f in (ROOT / "src/records").glob("*.json")
           for e in json.loads(f.read_text(encoding="utf-8"))}
assert len(data["events"]) == len(records)
for e in data["events"]:
    assert {k: v for k, v in e.items() if k != "period"} == records[e["id"]]
assert set(e["period"] for e in data["events"]) == {p["id"] for p in data["periods"]}
for l, lang in enumerate(("zh-CN", "en")):
    path = ROOT / f"{lang}.md"
    assert [s for s in anchors[path] if s in records] == [e["id"] for e in data["events"]]
    for event in data["events"]:
        section = pages[path].split(f'<a name="{event["id"]}"></a>', 1)[1].split('<a name=', 1)[0]
        assert event["what"][l] in section
        for field, label in (("now", ("已经发生的影响", "Observed effects")),
                             ("future", ("潜在影响", "Potential effects"))):
            assert (field in event) == (f"**{label[l]}**" in section), event["id"]
            if field in event:
                assert event[field][l] in section, event["id"]
    for theme in data["themes"]:
        n, k = theme["number"], theme["id"]
        f = ROOT / f"book/{lang}/{n:02}-{k}.md"
        related = [e for e in data["events"] if n in e["topics"] + e.get("potentialTopics", [])]
        assert anchors[f] == [k] + [e["id"] for e in related], f
        assert set(theme["refs"]) <= {e["id"] for e in related if n in e["topics"]}
        for excerpt in theme["now"][l].split("\n\n"):
            assert excerpt in pages[path]
            assert excerpt.replace("](#", f"](../../{lang}.md#") in pages[f]
        for e in related:
            row = pages[f].split(f'<a name="{e["id"]}"></a>', 1)[1].splitlines()[0]
            assert (data["pending"][l] in row) == (n not in e["topics"]), (f, e["id"])
    old = json.loads((ROOT / "src/bookmarks.json").read_text(encoding="utf-8"))
    for n, obj in enumerate(old, 1):
        f = ROOT / f"book/{lang}/{n:02}-{obj['id']}.md"
        assert set(obj["events"]) <= set(anchors[f])
assert anchors[ROOT / "zh-CN.md"] == anchors[ROOT / "en.md"]
print(f"{len(pages)} Markdown pages, {links} internal links, both languages and offline data verified.")
