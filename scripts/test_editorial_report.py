#!/usr/bin/env python3
"""Offline regression tests for advisory editorial checks."""

import unittest
from datetime import date
from unittest.mock import patch

from editorial_report import asset_notes, publication_notes, registry_record, teaching_notes

TODAY = date(2026, 12, 19)
PAPER = {"title": "A theorem", "authors": "A. Author", "year": 2020, "doi": "10.1234/ABC"}


class EditorialTests(unittest.TestCase):
    @patch("editorial_report.registry_record")
    def test_offline_flags_suspect_values_and_normalized_duplicates(self, lookup):
        other = dict(PAPER, year="9999", authors="Joint with A.", mr_number="342342342343",
                     doi="https://doi.org/10.1234/abc")
        notes = publication_notes([PAPER, other], TODAY, False)
        lookup.assert_not_called()
        self.assertEqual(len(notes), 1)
        for message in ("year", "authorship", "MathSciNet", "same DOI as publication 1"):
            self.assertIn(message, notes[0])

    @patch("editorial_report.registry_record")
    def test_registry_disagreements_are_advisory(self, lookup):
        lookup.return_value = ("Another title", "2021")
        notes = publication_notes([PAPER], TODAY, True)
        self.assertIn("Another title", notes[0])
        self.assertIn("2021", notes[0])
        lookup.side_effect = TimeoutError()
        self.assertIn("unverified", publication_notes([PAPER], TODAY, True)[0])
        lookup.reset_mock()
        publication_notes([dict(PAPER, doi="https://example.com/doi")], TODAY, True)
        lookup.assert_not_called()

    @patch("editorial_report.time.sleep")
    @patch("editorial_report.http.client.HTTPSConnection")
    def test_registry_hosts_rate_limit_cache_and_redirects(self, connection, sleep):
        registry_record.cache_clear()
        self.addCleanup(registry_record.cache_clear)
        response = connection.return_value.getresponse.return_value
        response.status = 200
        response.read.return_value = b'{"message":{"title":["Title"],"published":{"date-parts":[[2021]]}}}'
        for _ in range(2):
            self.assertEqual(registry_record("10.1234/abc"), ("Title", "2021"))
        connection.assert_called_once_with("api.crossref.org", timeout=8)
        sleep.assert_called_once_with(1)
        response.read.return_value = b'{"data":{"attributes":{"titles":[{"title":"Paper"}],"publicationYear":2020}}}'
        self.assertEqual(registry_record("10.48550/arxiv.1234"), ("Paper", "2020"))
        connection.assert_called_with("api.datacite.org", timeout=8)
        response.status = 302
        with self.assertRaisesRegex(ValueError, "302"):
            registry_record("10.1234/redirect")
        self.assertEqual(connection.call_count, 3)

    def test_empty_year_does_not_hide_stale_courses(self):
        term = {"semester": "Winter", "courses": [{"title": "Algebra"}, {"title": "Calculus", "pdfs": [{}]}]}
        years = [{"year": 2025, "semesters": [term]}, {"year": 9999}]
        notes = teaching_notes(years, TODAY)
        self.assertIn("Latest course year is 2025", notes[0])
        self.assertIn("metadata only", notes[1])
        self.assertIn("without a destination", notes[2])
        self.assertEqual(teaching_notes(years, date(2026, 3, 1)), notes[1:])

    def test_asset_findings_keep_paths(self):
        notes = asset_notes({"type_mismatches": ["empty.pdf"], "duplicate_groups": [
            [{"path": "a.png", "size": 25}, {"path": "b.png", "size": 25}]]})
        self.assertIn("empty.pdf", notes[0])
        self.assertIn("a.png, b.png", notes[1])


if __name__ == "__main__":
    unittest.main()
