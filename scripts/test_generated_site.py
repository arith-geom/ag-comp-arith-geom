#!/usr/bin/env python3
"""Regression cases for the published artifact, independent of a Jekyll build."""

import tempfile
import unittest
from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from check_generated_site import (
    check_citations, check_links, check_search, check_translations, is_resource, language_switch,
)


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

    def test_language_switch_must_match_alternate(self):
        page = "https://example.org/group/members/ada/"
        target = "https://example.org/group/de/mitglieder/ada/"
        html = f'''<html lang="en"><link rel="alternate" hreflang="de" href="{target}">
                   <header class="header-main"><a class="language-switch" hreflang="de"
                   href="../../de/mitglieder/ada/">DE</a></header></html>'''
        errors = []
        self.assertEqual(language_switch(BeautifulSoup(html, "html.parser"), page, errors), target)
        self.assertFalse(errors)
        for bad in (html.replace("language-switch", "other"), html.replace(">DE<", ">EN<"),
                    html.replace("../../de/mitglieder/ada/", "../../de/")):
            with self.subTest(bad=bad):
                errors = []
                language_switch(BeautifulSoup(bad, "html.parser"), page, errors)
                self.assertTrue(errors)

    def test_translated_detail_links_resolve_to_identical_resources(self):
        root = "https://example.org/group/"
        en = root + "publications/paper/"
        de = root + "de/publikationen/paper/"
        switches = {en: de, de: en}
        resources = {
            en: {urljoin(en, href) for href in ("../../notes.PDF#page=5", "citation.ris",
                                               "//publisher.example/item", "../export?id=4")},
            de: {urljoin(de, href) for href in ("../../../notes.PDF#page=5", "/group/publications/paper/citation.ris",
                                               "https://publisher.example/item", "/group/publications/export?id=4")},
        }
        self.assertEqual(check_translations(switches, resources, root), [])
        self.assertFalse(is_resource(en, root, False))
        for link in resources[en]:
            with self.subTest(link=link):
                self.assertTrue(is_resource(link, root, "export?" in link))
                missing = {en: resources[en], de: resources[de] - {link}}
                self.assertIn(link, " ".join(check_translations(switches, missing, root)))
        self.assertTrue(check_translations({en: de}, resources, root))
        self.assertTrue(check_translations({en: en}, resources, root))

    def test_overviews_can_localize_catalogues_but_must_share_pdfs(self):
        root = "https://example.org/group/"
        en = root + "teaching/"
        de = root + "de/lehre/"
        switches = {en: de, de: en}
        resources = {en: {"https://university.example/en/"}, de: {"https://university.example/de/"}}
        self.assertEqual(check_translations(switches, resources, root), [])
        resources[de].add("https://university.example/notes.pdf")
        self.assertTrue(check_translations(switches, resources, root))


if __name__ == "__main__":
    unittest.main()
