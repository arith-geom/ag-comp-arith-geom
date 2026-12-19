#!/usr/bin/env python3
"""Unit tests for repository validation helpers."""

from __future__ import annotations

import unittest
from pathlib import PurePosixPath
from unittest.mock import patch

from validate import (
    Validator,
    has_safe_path_components,
    is_sensitive_query_parameter,
    resolve_repo_file,
)


class ValidationHelpersTest(unittest.TestCase):
    def test_upload_paths_require_safe_components(self) -> None:
        self.assertTrue(has_safe_path_components(PurePosixPath("course/notes-01.pdf")))
        self.assertFalse(has_safe_path_components(PurePosixPath("bad dir/notes.pdf")))
        self.assertFalse(has_safe_path_components(PurePosixPath("course/notes (final).pdf")))

    def test_repo_paths_reject_absolute_and_traversing_values(self) -> None:
        self.assertIsNotNone(resolve_repo_file(".pages.yml"))
        self.assertIsNone(resolve_repo_file("/etc/passwd"))
        self.assertIsNone(resolve_repo_file("../outside.yml"))
        self.assertIsNone(resolve_repo_file("_data\\contact.yml"))

    def test_secret_parameter_variants_are_detected(self) -> None:
        for name in (
            "key",
            "api_key",
            "apikey",
            "maps-key",
            "access_token",
            "client_secret",
            "private.token",
        ):
            with self.subTest(name=name):
                self.assertTrue(is_sensitive_query_parameter(name))

        for name in ("query", "language", "marker", "tokenize"):
            with self.subTest(name=name):
                self.assertFalse(is_sensitive_query_parameter(name))


class CmsContentTest(unittest.TestCase):
    def validate(self, section: str, data: dict) -> list[str]:
        validator = Validator()
        with patch.object(validator, "load_yaml", return_value=data):
            getattr(validator, f"validate_{section}")()
        return validator.errors

    def test_years_require_four_digits_and_allow_historical_formats(self) -> None:
        for year in ("2025", 2025, 9999, "", "   ", None, False, 25, "2024/25", 2024.0):
            with self.subTest(year=year):
                errors = self.validate(
                    "publications", {"publications": [{"title": "Article", "year": year}]}
                )
                errors += self.validate("teaching", {"courses": [{"year": year}]})
                if year in ("2025", 2025, 9999):
                    self.assertEqual(errors, [])
                else:
                    self.assertEqual(len(errors), 2)
                    self.assertTrue(all("[1].year:" in error for error in errors))

    def test_course_term_must_match_a_cms_option(self) -> None:
        data = {"courses": [{"year": 2024, "semesters": [{"semester": "spring"}]}]}
        self.assertIn(".semesters[1].semester:", self.validate("teaching", data)[0])

    def test_member_emails_are_optional_but_must_be_addresses_if_set(self) -> None:
        for email in (
            None, "", "person+lab@uni.example", "bad@email", "two @uni.example",
            "mailto:person@uni.example", "person@uni.example/path",
        ):
            with self.subTest(email=email):
                data = {"sections": [{"members": [{"name": "Dr Test", "email": email}]}]}
                errors = self.validate("members", data)
                if email in (None, "", "person+lab@uni.example"):
                    self.assertEqual(errors, [])
                else:
                    self.assertIn("members[1].email:", errors[0])

    def test_contact_reports_invalid_map_and_email_fields(self) -> None:
        errors = self.validate(
            "contact", {"address": [{"map_url": "https://[bad"}], "email": [{"address": "bad"}]}
        )
        self.assertTrue(any(".address[1].map_url:" in error for error in errors))
        self.assertTrue(any(".email[1].address:" in error for error in errors))

    def test_shortlink_slug_rules_and_duplicate_normalization(self) -> None:
        for slug in ("members", "/TEACHING/", "assets", "sitemap.xml", ".", "..", "a/b", "/"):
            with self.subTest(slug=slug):
                data = {"shortlinks": [{"slug": slug, "target": "/"}]}
                self.assertIn("shortlinks[1].slug:", self.validate("shortlinks", data)[0])
        links = [{"slug": " /Paper/ ", "target": "https://example.org"}]
        self.assertEqual(self.validate("shortlinks", {"shortlinks": links}), [])
        links.append({"slug": "paper", "target": "/members/"})
        self.assertIn("duplicate", self.validate("shortlinks", {"shortlinks": links})[0])

    def test_bad_shortlink_targets_are_reported_without_aborting_validation(self) -> None:
        for target in (
            "//example.org", "/\\example.org", "/bad path", "/a\nb", "https://[bad",
            "https://example.org:70000", "javascript:void(0)", "https://:443",
        ):
            with self.subTest(target=target):
                data = {"shortlinks": [{"slug": "paper", "target": target}]}
                self.assertIn("shortlinks[1].target:", self.validate("shortlinks", data)[0])


if __name__ == "__main__":
    unittest.main()
