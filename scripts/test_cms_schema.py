#!/usr/bin/env python3
"""Regression tests for the Pages CMS data contract."""

import unittest

from check_cms_schema import check_fields


class CmsSchemaTest(unittest.TestCase):
    def setUp(self) -> None:
        self.fields = [{
            "name": "terms",
            "type": "object",
            "list": {"collapsible": {}},
            "fields": [{
                "name": "season",
                "type": "select",
                "options": {"values": ["Summer", "Winter"]},
                "required": True,
            }],
        }]

    def check_terms(self, terms):
        return check_fields(self.fields, [("courses.yml", {"terms": terms})], ".pages.yml.teaching")

    def test_nested_keys_select_values_and_blank_fields(self):
        errors = self.check_terms([
            {"season": "Summer"},
            {"season": "Fall", "typo": True},
            {"season": "  "},
        ])
        self.assertEqual(len(errors), 3)
        self.assertIn("courses.yml.terms[2].typo", errors[0])
        self.assertTrue(any("courses.yml.terms[2].season: 'Fall'" in e for e in errors))
        self.assertTrue(any("courses.yml.terms[3].season: required" in e for e in errors))

    def test_empty_list_still_checks_definitions(self):
        self.assertEqual(self.check_terms([]), [])
        season = self.fields[0]["fields"][0]
        season["default"] = "Fall"
        self.fields[0]["fields"].append(season.copy())
        errors = self.check_terms([])
        self.assertTrue(any("duplicate field" in e for e in errors))
        self.assertTrue(any("default must be" in e for e in errors))

    def test_wrong_nesting(self):
        self.assertIn("expected a list", self.check_terms({"season": "Summer"})[0])
        self.assertIn("expected an object", self.check_terms(["Summer"])[0])
        self.assertIn("expected a single", self.check_terms([{"season": []}])[0])

    def test_reject_obsolete_cms_properties_even_without_records(self):
        for options in ({"type": "list"}, {"field": {"type": "string"}}, {"hint": "Help"}):
            field = {"name": "research_interests", "type": "text", **options}
            self.assertIn("obsolete CMS syntax", check_fields([field], [], "members")[0])
        field = {"name": "research_interests", "type": "text", "description": "Topics"}
        self.assertEqual(check_fields([field], [("member", {"research_interests": "Geometry"})], "members"), [])


if __name__ == "__main__":
    unittest.main()
