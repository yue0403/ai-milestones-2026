"""Check public references listed in the timeline. Does not grade or edit evidence."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import html
import ipaddress
import json
from pathlib import Path
import re
import socket
import sys
from threading import Lock
import time
from urllib.error import HTTPError
from urllib.parse import quote, unquote, urldefrag, urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request

ROOT = Path(__file__).resolve().parent
LIMIT = 96 * 1024
AGENT = "AI-Milestones-SourceCheck/1.0 (+https://github.com/yue0403/ai-milestones-2026)"
next_request = {}
paused = set()
lock = Lock()


class RateLimited(OSError):
    """A previous request in this run received HTTP 429."""


def guard(url):
    """Allow only regular public HTTPS references, including after redirects."""
    parts = urlsplit(url)
    if (parts.scheme != "https" or not parts.hostname or parts.username is not None
            or parts.port not in (None, 443) or any(c in url for c in "\r\n\\ ")):
        raise ValueError("Not a public HTTPS URL")
    host = parts.hostname
    for addr in socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM):
        ip = ipaddress.ip_address(addr[4][0])
        if not ip.is_global or ip.is_multicast:
            raise ValueError("Non-public address")
    with lock:
        if host in paused:
            raise RateLimited(host)
        now = time.monotonic()
        start = max(now, next_request.get(host, now))
        next_request[host] = start + 1.25
    time.sleep(max(0, start - now))
    with lock:
        if host in paused:
            raise RateLimited("Host asked us to slow down")


class PublicRedirect(HTTPRedirectHandler):
    max_redirections = 4

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        guard(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url, metadata=False):
    try:
        return request_page(url, metadata)
    except HTTPError as exc:
        if exc.code == 429:
            with lock:
                paused.add(urlsplit(exc.url).hostname)
        raise


def request_page(url, metadata=False):
    guard(url)
    headers = {"User-Agent": AGENT, "Accept-Encoding": "identity"}
    if not metadata:
        headers["Range"] = f"bytes=0-{LIMIT-1}"
    with build_opener(PublicRedirect).open(Request(url, headers=headers), timeout=14) as res:
        raw = res.read(1024 * 1024 if metadata else LIMIT)
        result = {"status": res.status, "destination": res.url, "mime": res.headers.get_content_type()}
        if metadata:
            return json.loads(raw)["message"]
        if res.status in (202, 203) or not raw:
            result["review"] = "check_response"
        if raw.startswith(b"%PDF-"):
            result["format"] = "pdf"
        elif "html" in result["mime"] or b"<html" in raw.lower():
            text = raw.decode(res.headers.get_content_charset() or "utf-8", "replace")
            m = re.search(r"<title\b[^>]*>(.*?)</title>", text, re.I | re.S)
            title = " ".join(html.unescape(m[1]).split())[:260] if m else ""
            result.update(format="html", title=title)
            if re.search(r"cookies must be enabled|please complete the security check|"
                         r"please enable cookies to continue", text[:4096], re.I):
                result["review"] = "possible_interstitial"
            if re.search(r"just a moment|access denied|captcha|checking your browser|"
                         r"not found|robot check|temporarily unavailable|verify you are human|"
                         r"request rejected|are you a robot|page unavailable|验证码|页面不存在", title, re.I):
                result["review"] = "possible_interstitial"
            elif not title:
                result["review"] = "no_title"
        elif result["mime"] == "text/plain":
            result["format"] = "text"
        else:
            result["review"] = "unexpected_format"
        return result


def publication_id(url):
    parts = urlsplit(url)
    path = unquote(parts.path)
    if parts.hostname == "doi.org":
        return path.lstrip("/")
    if parts.hostname == "link.springer.com" and path.startswith("/article/10."):
        return path[len("/article/"):]
    if parts.hostname == "www.nature.com" and re.fullmatch("/articles/[a-z0-9-]+", path):
        return "10.1038/" + path.split("/")[-1]
    return None


def crossref(doi, row):
    try:
        msg = fetch("https://api.crossref.org/works/" + quote(doi, safe="/"), True)
        if msg.get("DOI", "").lower() != doi.lower():
            row["crossref_error"] = "DOI mismatch"
            return
        if msg.get("updated-by") or msg.get("update-to"):
            row["check_publication_history"] = True
        row["crossref"] = {k: msg[k] for k in
            ("title", "published-online", "published-print", "update-to", "updated-by", "relation") if k in msg}
    except HTTPError as exc:
        row["crossref_error"] = f"HTTP {exc.code}"
    except (OSError, ValueError, KeyError, TypeError, LookupError) as exc:
        row["crossref_error"] = type(exc).__name__


def check(job):
    url, ids, use_crossref = job
    row = {"url": url, "events": ids}
    try:
        row.update(fetch(urldefrag(url)[0]))
    except HTTPError as exc:
        row.update(status=exc.code, review="rate_limited" if exc.code == 429 else "http_error")
    except (OSError, ValueError, LookupError) as exc:
        row.update(review=type(exc).__name__)
    parts = urlsplit(url)
    doi = publication_id(url)
    if doi:
        row["doi"] = doi
        if use_crossref:
            crossref(doi, row)
    elif parts.hostname == "arxiv.org":
        m = re.search(r"/(?:pdf|abs|html)/((?:[a-z.-]+/\d{7}|\d{4}\.\d+))(v\d+)?", parts.path)
        if m:
            row["arxiv"] = m[1]
            row["version"] = m[2] or "unpinned"
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--event", action="append", help="restrict to a listed event ID, repeatable")
    parser.add_argument("--crossref", action="store_true", help="also request Crossref metadata for DOI URLs")
    parser.add_argument("--workers", type=int, default=4, choices=range(1, 9))
    args = parser.parse_args()
    ids = set(args.event or [])
    urls = {}
    events = {e["id"]: e for f in sorted((ROOT / "records").glob("*.json"))
              for e in json.loads(f.read_text(encoding="utf-8"))}
    if ids - events.keys():
        parser.error("unknown event: " + ", ".join(sorted(ids - events.keys())))
    for key, event in events.items():
        if ids and key not in ids:
            continue
        for ref in event["sources"]:
            urls.setdefault(ref["url"], []).append(key)
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        rows = list(pool.map(check, [(url, ids, args.crossref) for url, ids in urls.items()]))
    print(json.dumps({"started_utc": stamp, "results": rows}, ensure_ascii=False, indent=2))
    print(f"{len(rows)} URLs, {sum('review' in r for r in rows)} to review. "
          f"{sum(bool(r.get('check_publication_history')) for r in rows)} with publication updates, "
          f"{sum('crossref_error' in r for r in rows)} metadata checks failed. "
          "A response is not evidence of a claim.", file=sys.stderr)


if __name__ == "__main__":
    main()
