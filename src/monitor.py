"""Gather public leads and publication notices for editorial review. Never edit the timeline."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import gzip
from html import unescape
from html.parser import HTMLParser
from io import BytesIO
import json
from pathlib import Path
import re
import sys
import unicodedata
from urllib.error import HTTPError
from urllib.parse import parse_qsl, urlencode, urljoin, urlsplit, urlunsplit
from urllib.request import Request, build_opener
import xml.etree.ElementTree as ET

import build
import source_check as checks

WATCH = build.SRC / "watch"
FEEDS = build.load(WATCH / "feeds.json")
ALIASES = build.load(WATCH / "aliases.json")
TOPICS = build.load(WATCH / "topics.json")
LABELS = {t["id"]: t["short"] for t in build.themes}
ROLES = {"journal": "期刊 / Journal", "working": "工作稿 / Working paper", "survey": "调查 / Survey",
         "official": "官方 / Official", "company": "企业 / Company", "media": "媒体 / Media",
         "context": "背景 / Context", "notice": "出版记录 / Publication", "lead": "线索 / Lead"}
LABEL = {"notice": "复查更正或版本 · Check notice or version", "follow": "核对后续 · Possible follow-up",
         "new": "候选事件 · Possible new event", "hold": "暂存 · Hold", "context": "背景统计 · Context"}
LIMIT = 4 * 1024 * 1024
BASE = "https://github.com/yue0403/ai-milestones-2026/blob/main/"
AI = (r"AI|AIGC|artificial intelligence|machine learning|machine translation|deep learning|generative models?"
      r"|large language models?|chatbots?|LLMs?|robotics|algorithmic decision[s]?|facial recognition"
      r"|foundation models?|OpenAI|Gemini|Claude|DeepSeek|GPT[- ]?[0-9][a-z0-9.]*|AlphaFold|自动驾驶"
      r"|机器学习|人工智能|大模型|深度学习|生成式|智能体|人脸识别|机器人|算法推荐|智能助手|深度合成")
NOTICE = r"^(?:(?:author|publisher|editorial|editor.s) )?(?:correction|erratum|corrigendum|retracted|retraction|expression of concern)|更正|勘误|撤稿|撤回"
OUTCOME = (r"randomi[sz]ed|experiments?|trials?|surveys?|cohort|outcomes?|longitudinal|field stud(?:y|ies)"
           r"|regulation|laws?|ruling|enforcement|ban|recall|audit|follow-up|in effect|deployment|实证|随机"
           r"|调查|试点|研究发现|实验|测评|随访|施行|新规|通报|判决|发布|上线|部署|出台")


def pattern(expr):
    # An English acronym next to a Chinese character still counts, but "AI" inside "paid" does not.
    return re.compile(r"(?<![a-z0-9])(?:" + expr + r")(?![a-z0-9])", re.I)


def normal(text):
    return re.sub(r"[‐‑–—]", "-", unicodedata.normalize("NFKC", text)).casefold()


AI_RE, NOTICE_RE, OUTCOME_RE = map(pattern, (AI, NOTICE, OUTCOME))
MATCH = {key: pattern("|".join(re.escape(normal(v)) + (r"(?!\.\d)" if v[-1].isdigit() else "") for v in terms)) for key, terms in ALIASES.items()}
THEMES = {key: pattern(terms) for key, terms in TOPICS.items()}


def clean(text):
    return " ".join(unescape(re.sub("<[^<>]{0,2000}>", " ", text or "")).split())


def iso_day(text):
    text = text.strip()
    if not text:
        return None
    try:
        return date.fromisoformat(text[:10]).isoformat()
    except ValueError:
        try:
            return parsedate_to_datetime(text).date().isoformat()
        except (ValueError, TypeError, OverflowError):
            return None


def canonical(url):
    p = urlsplit(url.strip())
    if (p.scheme != "https" or not p.hostname or p.username is not None or p.port not in (None, 443)
            or re.search(r'[\s<>\\"]', url)):
        raise ValueError("Invalid HTTPS link")
    query = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True)
             if not k.lower().startswith("utm_") and (k, v) not in (("f", "rss"), ("ref", "rss"))]
    return urlunsplit(("https", p.hostname, p.path, urlencode(query), ""))


def identity(url):
    doi = checks.publication_id(url)
    if doi:
        return "doi:" + doi.casefold()
    href = canonical(url).rstrip("/")
    arxiv = re.fullmatch(r"https://arxiv.org/(?:pdf|abs|html)/((?:[a-z.-]+/\d{7}|\d{4}\.\d+)(?:v\d+)?)(?:\.pdf)?", href)
    return "arxiv:" + arxiv[1] if arxiv else href


def atom_item(item, base):
    fields = {}
    for child in item:
        name = child.tag.split("}")[-1].lower()
        value = "".join(child.itertext()).strip()
        if name == "link" and child.get("rel", "alternate") == "alternate":
            value = child.get("href", value)
        if value and name not in fields:
            fields[name] = value
    title = clean(fields.get("title"))
    url = urljoin(base, fields["link"]) if fields.get("link") else ""
    if url.startswith("http://" + urlsplit(base).netloc + "/"):
        url = "https://" + url[7:]
    if not title or not url:
        return None
    summary = clean(next((fields[k] for k in ("description", "summary", "encoded", "content") if k in fields), ""))
    # arXiv feeds often omit the version in the URL but give it explicitly in the announcement.
    arxiv = re.match(r"https://arxiv.org/abs/(\d{4}\.\d+)$", url)
    if arxiv and (m := re.match("arXiv:" + re.escape(arxiv[1]) + r"(v\d+)\b", summary)):
        url += m[1]
    day = next((iso_day(fields[k]) for k in ("pubdate", "date", "published", "updated") if k in fields), None)
    return dict(title=title[:500], url=url, date=day, summary=summary[:1800])


class Notices(HTMLParser):
    """Read dated article anchors on the CAC index. Do not follow them."""
    def __init__(self):
        super().__init__()
        self.items = []

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag != "a" or not attr.get("title") or not attr.get("href"):
            return
        url = urljoin("https://www.cac.gov.cn/", attr["href"])
        m = re.fullmatch(r"https://www.cac.gov.cn/(\d{4}-\d{2})/(\d{2})/c_\d+\.htm", url)
        if m:
            self.items.append(dict(title=clean(attr["title"]), url=url,
                                   date=iso_day(m[1] + "-" + m[2]), summary=""))


def parse(raw, feed):
    if raw.startswith(b"\x1f\x8b"):
        with gzip.GzipFile(fileobj=BytesIO(raw)) as stream:
            raw = stream.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("Oversize feed")
    if feed.get("format") == "cac":
        parser = Notices()
        parser.feed(raw.decode("utf-8"))
        return parser.items
    if b"\x00" in raw or re.search(b"<!DOCTYPE|<!ENTITY", raw, re.I):
        raise ValueError("Unsupported XML")
    root = ET.fromstring(raw)
    return [row for element in root.iter() if element.tag.split("}")[-1] in ("item", "entry")
            if (row := atom_item(element, feed["url"]))]


def download(feed):
    url = feed["url"]
    checks.guard(url)
    req = Request(url, headers={"User-Agent": checks.AGENT, "Accept-Encoding": "identity"})
    try:
        with build_opener(checks.PublicRedirect).open(req, timeout=15) as response:
            return response.read(LIMIT + 1)
    except HTTPError as exc:
        if exc.code == 429:
            with checks.lock:
                checks.paused.add(urlsplit(exc.url).hostname)
        raise


def collect(feed):
    status = {"source": feed["name"], "role": feed["role"], "read": 0}
    rows = []
    try:
        raw = parse(download(feed), feed)
        for row in raw:
            try:
                row["url"] = canonical(row["url"])
            except ValueError:
                status["invalid"] = status.get("invalid", 0) + 1
                continue
            rows.append(row)
        if not rows:
            raise ValueError("No usable items")
        status["read"] = len(rows)
    except (OSError, ValueError, LookupError, ET.ParseError, EOFError) as exc:
        status["error"] = f"HTTP {exc.code}" if isinstance(exc, HTTPError) else type(exc).__name__
    return status, rows


def dependencies():
    index = {}
    for event in build.events:
        for ref in event["sources"]:
            key = identity(ref["url"])
            index.setdefault(key, set()).add(event["id"])
    return index


CITED = dependencies()


def assess(row, feed):
    """Suggest leads from public metadata only. A hit is never a finding."""
    key = identity(row["url"])
    if key in CITED:
        return None
    title = normal(row["title"])
    text = title + " " + normal(row.get("summary", ""))
    matches = {k: hit[0] for k, expr in MATCH.items() if (hit := expr.search(text))}
    topics = [k for k, expr in THEMES.items() if expr.search(text)]
    role = feed["role"]
    prior = re.sub(r"v\d+$", "", key)
    versions = {eid for url, ids in CITED.items() if prior.startswith("arxiv:")
                and re.sub(r"v\d+$", "", url) == prior for eid in ids}
    if role == "context":
        category = "context"
    elif not (matches or versions or feed.get("specialist") or AI_RE.search(text) or role == "lead"):
        return None
    elif versions or NOTICE_RE.search(title):
        category = "notice"
    elif matches:
        category = "follow"
    elif OUTCOME_RE.search(text) or role in ("official", "survey"):
        category = "new"
    else:
        category = "hold"
    return dict(key=key, category=category, title=row["title"], url=row["url"], date=row.get("date"),
                sources=[feed["name"]], roles=[role], topics=topics, matches=matches,
                events=sorted(set(matches) | versions))


def publication_rows(results):
    """Crossref supplies either direction and sometimes multiple depositors for a notice."""
    notices = {}
    titles = {r["doi"].casefold(): r["crossref"].get("title", [""])[0]
              for r in results if r.get("doi") and r.get("crossref", {}).get("title")}
    for row in results:
        if not row.get("doi"):
            continue
        for field in ("updated-by", "update-to"):
            for item in row.get("crossref", {}).get(field, []):
                if not item.get("DOI"):
                    continue
                original, update = row["doi"].casefold(), item["DOI"].casefold()
                if field == "update-to":
                    original, update = update, original
                ids = CITED.get("doi:" + original, set()) | CITED.get("doi:" + update, set())
                if not ids:
                    continue
                # Include passages which compare this study even if they link to the entry, not the DOI.
                related = {e["id"] for e in build.events for k in ("what", "now", "future")
                           for s in e.get(k, []) for event in ids if "](#" + event + ")" in s}
                notices[original, update] = dict(
                    key="doi:" + update, category="notice", date=iso_day(
                        item.get("updated", {}).get("date-time", "")),
                    title=titles.get(update) or item.get('type', 'update'), originals=[original],
                    url="https://doi.org/" + update, sources=["Crossref"], roles=["notice"],
                    events=sorted(ids), also_check=sorted(related - ids), matches={}, topics=[],
                    listed="doi:" + update in CITED)
    return list(notices.values())


def check_dois():
    results = []
    for key in sorted(CITED):
        if key.startswith("doi:"):
            row = {"doi": key[4:]}
            checks.crossref(key[4:], row)
            results.append(row)
    return results


def screened(leads):
    # Only explicit, reviewed dispositions suppress an exact link. Do not suppress notices.
    closed = {identity(r["url"]) for r in build.load(WATCH / "decisions.json")
              if r["status"] in ("linked", "dismissed")}
    return [x for x in leads if x["key"] not in closed or x["category"] == "notice"]


def merge(leads):
    out = {}
    for item in leads:
        key = item["key"]
        if key not in out:
            out[key] = item
        else:
            saved = out[key]
            for k in ("sources", "roles", "topics", "events"):
                saved[k] = sorted(set(saved[k]) | set(item[k]))
            if "originals" in item:
                saved["originals"] = sorted(set(saved.get("originals", [])) | set(item["originals"]))
                saved["also_check"] = sorted((set(saved.get("also_check", [])) | set(item["also_check"])) - set(saved["events"]))
                saved["listed"] = item["listed"]
                saved["date"] = item.get("date") or saved["date"]
                saved["title"] = item["title"]
                if item.get("cached"):
                    saved["cached"] = item["cached"]
            saved["matches"].update(item["matches"])
            saved["category"] = min((saved["category"], item["category"]), key=list(LABEL).index)
    return sorted(out.values(), key=lambda x: (list(LABEL).index(x["category"]),
                  -(int(x["date"].replace("-", "")) if x["date"] else 0), x["key"]))


def safe(text):
    # Keep untrusted headlines inert in review files.
    return re.sub(r'([\\\[\]()*`#_|!~])', r'\\\1', clean(text).replace("<", "‹").replace(">", "›"))


def links(ids):
    return ", ".join(f"[{k}]({BASE}zh-CN.md#{k}) [EN]({BASE}en.md#{k})" for k in ids)


def report(packet):
    lines = ["# 待核线索 · Leads for review", "",
             "仅按题名、摘要和出版记录初筛。关联、日期和影响都要查原文。已登记的勘误仍须核对正文。",
             "Matches are provisional. Check the original date, scope and outcomes, even for listed notices.", "",
             f"{packet['day']} UTC · {len(packet['leads'])} 条 / leads · {len(packet['errors'])} 项读取失败 / failures"]
    for reason in packet["errors"]:
        lines.append("- " + safe(reason))
    for source in packet["feeds"]:
        if source.get("invalid"):
            lines.append(f"- {safe(source['source'])} · 跳过链接 / skipped links {source['invalid']}")
    for group, label in LABEL.items():
        items = [x for x in packet["leads"] if x["category"] == group]
        if not items:
            continue
        lines.extend(["", f"## {label} ({len(items)})", ""])
        for x in items:
            url = x["url"].replace("(", "%28").replace(")", "%29")
            info = [x["date"] or "日期待核 / Undated", safe(", ".join(x["sources"])),
                    " · ".join(ROLES[r] for r in x["roles"])]
            if x.get("originals"):
                info.append("原文 / Original " + ", ".join(f"[{safe(doi)}](https://doi.org/{doi.replace('(', '%28').replace(')', '%29')})" for doi in x["originals"]))
            if x.get("cached"):
                info.append("旧记录 / Cached " + x["cached"])
            if x.get("listed"):
                info.append("已登记 / Listed")
            if x["topics"]:
                info.append(", ".join("/".join(LABELS[k]) for k in x["topics"]))
            lines.append("- [" + safe(x["title"]) + "](" + url + ")　" + " · ".join(info))
            if x["events"]:
                lines.append("  - 核对 / Check " + links(x["events"]))
            if x.get("also_check"):
                lines.append("  - 关联段落 / Linked passages " + links(x["also_check"]))
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="review directory for leads.json and leads.md")
    parser.add_argument("--days", type=int, default=14)
    parser.add_argument("--input", type=Path, help="local JSON array of title, url and optional date, summary")
    parser.add_argument("--no-feeds", action="store_true")
    parser.add_argument("--previous", type=Path, help="reuse earlier notice leads when a DOI lookup fails")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--crossref", action="store_true", help="check publication notices for all supported DOIs")
    group.add_argument("--audit", type=Path, help="reuse source_check.py --crossref JSON")
    args = parser.parse_args()
    if args.days < 1 or args.days > 36500:
        parser.error("days must be between 1 and 36500")
    if args.no_feeds and not (args.input or args.crossref or args.audit):
        parser.error("no input selected")
    day = datetime.now(timezone.utc).date()
    cutoff = (day - timedelta(days=args.days - 1)).isoformat()
    leads, errors, stats = [], [], []
    feeds = [] if args.no_feeds else FEEDS
    with ThreadPoolExecutor(max_workers=4) as pool:
        for feed, (status, rows) in zip(feeds, pool.map(collect, feeds)):
            stats.append(status)
            if status.get("error"):
                errors.append(status["source"] + " " + status["error"])
            for row in rows:
                if row["date"] and not cutoff <= row["date"] <= day.isoformat():
                    continue
                lead = assess(row, feed)
                if lead:
                    leads.append(lead)
    if args.input:
        for row in build.load(args.input):
            row["url"] = canonical(row["url"])
            row["title"] = clean(row["title"])[:500]
            row["date"] = iso_day(row.get("date") or "")
            lead = assess(row, {"name": "Manual", "role": "lead"})
            if lead:
                leads.append(lead)
    audit = check_dois() if args.crossref else build.load(args.audit)["results"] if args.audit else []
    errors.extend(r["doi"] + " " + r["crossref_error"] for r in audit if r.get("crossref_error"))
    notices = publication_rows(audit)
    if args.previous:
        earlier = build.load(args.previous)
        failed = {r["doi"].lower() for r in audit if r.get("crossref_error")}
        live = {r["key"] for r in notices}
        for old in earlier["leads"]:
            if failed.intersection(old.get("originals", [])) and old["key"] not in live:
                old.setdefault("cached", earlier["day"])
                old["listed"] = identity(old["url"]) in CITED
                notices.append(old)
    leads.extend(notices)
    packet = dict(day=day.isoformat(), since=cutoff, feeds=stats, errors=errors,
                  doi_checks=sum("doi" in r and ("crossref" in r or "crossref_error" in r) for r in audit),
                  leads=screened(merge(leads)))
    args.out.mkdir(parents=True, exist_ok=True)
    if audit:
        (args.out / "audit.json").write_text(
            json.dumps({"day": day.isoformat(), "results": audit}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
    (args.out / "leads.json").write_text(json.dumps(packet, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (args.out / "leads.md").write_text(report(packet), encoding="utf-8")
    print(f"{len(feeds)} feeds, {packet['doi_checks']} DOI checks, {len(packet['leads'])} leads, {len(errors)} failures.")
    for issue in errors:
        print("Review needed: " + issue, file=sys.stderr)
    if args.crossref and audit and not any("crossref" in r for r in audit):
        sys.exit("All Crossref requests failed. Review errors in leads.json.")
    if feeds and not any(stat["read"] for stat in stats):
        sys.exit("All feeds unavailable. Review errors in leads.json.")


if __name__ == "__main__":
    main()
