"""Offline regressions for source intake and bilingual review targets."""
import unittest
from unittest.mock import patch

import build
import monitor as m


class IntakeTests(unittest.TestCase):
    def test_registry(self):
        self.assertEqual(set(m.LABELS), set(m.TOPICS))
        self.assertTrue(set(m.ALIASES) <= set(build.by_id))
        self.assertEqual(len(m.FEEDS), len({s["url"] for s in m.FEEDS}))
        for feed in m.FEEDS:
            self.assertIn(feed["role"], m.ROLES)
            self.assertEqual(m.canonical(feed["url"]), feed["url"])
        for row in build.load(m.WATCH / "decisions.json"):
            self.assertIn(row["status"], ("linked", "dismissed"))
            build.pair(row["reason"])
            if row["status"] == "linked":
                self.assertIn(row["event"], build.by_id)
        review = build.load(m.WATCH / "review-2026-12-24.json")
        self.assertTrue(set(review) <= set(m.ALIASES))

    def test_atom_and_rss(self):
        feed = {"url": "https://example.org/news"}
        atom = b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>A &amp; B</title><link href="/x"/><updated>2026-05-22T00:00:00Z</updated></entry></feed>'
        row, = m.parse(atom, feed)
        self.assertEqual((row["title"], row["url"], row["date"]), ("A & B", "https://example.org/x", "2026-05-22"))
        rss = b'<rss><item><title>AI</title><link>http://example.org/y</link><pubDate>Tue, 22 Dec 2026 01:00:00 +0000</pubDate></item></rss>'
        row, = m.parse(rss, feed)
        self.assertEqual((row["url"], row["date"]), ("https://example.org/y", "2026-12-22"))
        rdf = b'<rdf:RDF xmlns:rdf="urn:rdf" xmlns:dc="urn:dc"><item><title>Trial</title><link>https://test.org</link><dc:date>2026-11-01</dc:date></item></rdf:RDF>'
        self.assertEqual(m.parse(rdf, feed)[0]["date"], "2026-11-01")

    def test_index(self):
        html = '<a href="//www.cac.gov.cn/2026-09/01/c_1234.htm" title="人工智能新规"></a>'
        row, = m.parse(html.encode(), {"format": "cac"})
        self.assertEqual(row["date"], "2026-09-01")
        self.assertIn("人工智能", row["title"])

    def test_unusable_input(self):
        for bad in (b"<!DOCTYPE x><x/>", b"x" * (m.LIMIT + 1), b"\x00"):
            with self.assertRaises(ValueError):
                m.parse(bad, {})
        for bad in ("javascript:void(0)", "https://name@host/secret", "https://a/b c"):
            with self.assertRaises(ValueError):
                m.canonical(bad)
        with patch.object(m, "download", return_value=b"<rss/>"):
            status, rows = m.collect(m.FEEDS[0])
            self.assertIn("error", status)
            self.assertFalse(rows)

    def test_links_and_work_versions(self):
        self.assertEqual(m.identity("https://example.com/p/?utm_source=x#p"), m.identity("https://example.com/p"))
        self.assertEqual(m.identity("https://www.nature.com/articles/s41586-021-03819-2"),
                         m.identity("https://doi.org/10.1038/S41586-021-03819-2"))
        self.assertEqual(m.identity("https://arxiv.org/pdf/2304.11771v2.pdf"),
                         m.identity("https://arxiv.org/abs/2304.11771v2"))
        row = {"url": "https://arxiv.org/abs/2304.11771v2", "title": "Generative AI at Work"}
        self.assertIsNone(m.assess(row, m.FEEDS[0]))
        row["url"] = "https://arxiv.org/abs/2304.11771v99"
        later = m.assess(row, m.FEEDS[0])
        self.assertEqual(later["category"], "notice")
        self.assertIn("support", later["events"])

    def test_provisional_categories(self):
        def item(headline, role="journal"):
            row = dict(title=headline, url="https://example.org/a")
            return m.assess(row, {"name": role, "role": role})
        self.assertIsNone(item("Workers paid more for food"))
        self.assertEqual(item("Employment situation", "context")["category"], "context")
        self.assertEqual(item("AI classroom field trial")["category"], "new")
        self.assertEqual(item("AI robots in quantum error correction")["category"], "hold")
        self.assertEqual(item("Author Correction: AI in employment")["category"], "notice")
        trial = item("MASAI trial follow-up on cancer")
        self.assertEqual(trial["category"], "follow")
        self.assertEqual(trial["events"], ["masai-detection", "screening"])
        self.assertIn("health", trial["topics"])
        self.assertIn("gpt-4o", item("GPT-4o试点")["events"])
        self.assertNotIn("gpt-4", item("GPT-4o试点")["events"])
        self.assertNotIn("gpt-3", item("GPT-3.5 version")["events"])
        self.assertEqual(item("学生使用AI的研究发现")["category"], "new")
        leads = m.merge([trial, item("MASAI trial follow-up", "media")])
        self.assertEqual(len(leads), 1)
        self.assertEqual(set(leads[0]["roles"]), {"media", "journal"})

    def test_correction_deduplication(self):
        doi, notice = "10.1126/science.abp9364", "10.1126/science.adu8261"
        rows = [{"doi": doi, "crossref": {"updated-by": [{"DOI": notice}, {"DOI": notice.upper()}]}},
                {"doi": notice, "crossref": {"title": ["Correction"], "update-to": [{"DOI": doi}]}}]
        item, = m.publication_rows(rows)
        self.assertTrue(item["listed"])
        self.assertEqual(item["title"], "Correction")
        self.assertEqual(item["originals"], [doi])
        match, = m.merge([dict(item, sources=["Journal"], roles=["journal"]), item])
        self.assertEqual(match["sources"], ["Crossref", "Journal"])
        self.assertIn("x-feed", item["also_check"])
        self.assertIn("meta-feeds", item["events"])
        report = m.report(dict(day="2026-12-24", leads=[item], feeds=[], errors=[]))
        self.assertIn("zh-CN.md#x-feed", report)
        self.assertIn("en.md#meta-feeds", report)

    def test_screened(self):
        key = m.identity(build.load(m.WATCH / "decisions.json")[0]["url"])
        self.assertFalse(m.screened([dict(key=key, category="new")]))
        self.assertTrue(m.screened([dict(key=key, category="notice")]))


if __name__ == "__main__":
    unittest.main()
