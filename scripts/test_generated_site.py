#!/usr/bin/env python3
"""Regression cases for the published artifact, independent of a Jekyll build."""

import tempfile
import unittest
from pathlib import Path
from urllib.parse import urljoin

from check_generated_site import check_citations, check_links, check_search


class GeneratedSiteTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.site = Path(folder.name)
        self.pages = {
            "index.html": {"main"},
            "members/ada/index.html": {"papers & talks"},
            "teaching/2025/summer/course/index.html": set(),
            "publications/paper/index.html": set(),
            "de/index.html": set(),
        }
        for path in self.pages:
            dest = self.site / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text("<html></html>", encoding="utf-8")
        self.entries = [
            {"type": "Page", "title": "Home", "url": "/", "text": "", "de": {"url": "/de/"}},
            {"type": "Member", "title": "Ada", "url": "/members/ada/", "text": ""},
            {"type": "Teaching", "title": "Course", "url": "/teaching/2025/summer/course/", "text": ""},
            {"type": "Publication", "title": "Paper", "url": "/publications/paper/", "text": ""},
        ]

    def test_search_coverage_includes_each_kind_and_language(self):
        self.assertEqual(check_search(self.entries, self.pages, ["/"]), [])
        for i, entry in enumerate(self.entries):
            with self.subTest(entry=entry["url"]):
                issues = check_search(self.entries[:i] + self.entries[i + 1:], self.pages, ["/"])
                self.assertIn(entry["url"], " ".join(issues))

    def test_empty_or_nonexistent_search_records_are_invalid(self):
        for update in ({"title": " "}, {"url": "/missing/"}, {"url": "//other.example/"},
                       {"url": "/../"}, {"de": {"url": "/de/bad/"}},
                       {"de": {"title": " ", "url": "/de/"}}):
            with self.subTest(update=update):
                entries = self.entries + [dict(self.entries[0], **update)]
                self.assertTrue(check_search(entries, self.pages, ["/"]))

    def test_checks_local_fragments_including_encoded_cross_page_links(self):
        links = {link: "index.html" for link in (
            "#main", "/group/members/ada/?tab=1#papers%20%26%20talks",
            "https://elsewhere.example/page/#missing", "mailto:mail@example.org",
        )}
        self.assertEqual(self.links(links), [])
        for link in ("#absent", "/group/members/ada/#absent", "/group/missing.pdf"):
            with self.subTest(link=link):
                self.assertTrue(self.links({link: "index.html"}))

    def test_rejects_empty_and_mislabeled_linked_pdfs(self):
        links = {"/group/notes.pdf#page=11": "index.html"}
        for content in (b"", b"<html>Not a PDF</html>"):
            (self.site / "notes.pdf").write_bytes(content)
            self.assertTrue(self.links(links))
        (self.site / "notes.pdf").write_bytes(b"%PDF-1.6")
        self.assertEqual(self.links(links), [])

    def links(self, links):
        targets = {urljoin("https://example.org/group/" + page, href): page for href, page in links.items()}
        return check_links(self.site, self.pages, targets, "/group", "https://example.org")

    def test_publication_exports_must_be_linked_and_nonempty(self):
        page = self.site / "publications/paper/index.html"
        self.assertTrue(check_citations(page, set()))
        files = {"citation.bib": "@article{key, title={Title}}", "citation.ris": "TY  - JOUR\nER  -\n"}
        for name, contents in files.items():
            (page.parent / name).write_text(contents, encoding="utf-8")
        self.assertTrue(check_citations(page, set()))
        self.assertEqual(check_citations(page, set(files)), [])
        (page.parent / "citation.bib").write_bytes(b"")
        self.assertTrue(check_citations(page, set(files)))


if __name__ == "__main__":
    unittest.main()
