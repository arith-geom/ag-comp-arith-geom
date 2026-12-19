"""Exercise the SEO checker on small generated sites independent of Jekyll."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import check_seo


class SeoTest(unittest.TestCase):
    def setUp(self):
        workspace = TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        root = Path(workspace.name)
        self.site = root / "_site"
        (self.site / "de").mkdir(parents=True)
        (root / "_data").mkdir()
        (root / "_data/navigation.yml").write_text("- url: /\n", encoding="utf-8")
        config = patch.multiple(check_seo, ROOT=root, SITE_DIR=self.site)
        config.start()
        self.addCleanup(config.stop)
        self.generate(check_seo.PUBLIC_ROOT)

    def generate(self, base):
        for lang, path in (("en", ""), ("de", "de/")):
            html = f"""
                <html lang="{lang}"><head><title>Test</title>
                <meta name="description" content="Test">
                <link rel="canonical" href="{base}{path}">
                <link rel="alternate" hreflang="en" href="{base}">
                <link rel="alternate" hreflang="de" href="{base}de/">
                <link rel="alternate" hreflang="x-default" href="{base}">
                <meta property="og:title" content="Test">
                <meta property="og:description" content="Test">
                <meta property="og:url" content="{base}{path}">
                <meta property="og:image" content="{base}logo.png">
                <script type="application/ld+json">{{"@type":"WebPage"}}</script>
                </head></html>
            """
            (self.site / path / "index.html").write_text(html, encoding="utf-8")
        (self.site / "sitemap.xml").write_text(
            f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            f"<url><loc>{base}</loc></url><url><loc>{base}de/</loc></url></urlset>",
            encoding="utf-8",
        )

        (self.site / "sitemap.txt").write_text(f"{base}\n{base}de/\n", encoding="utf-8")

    def test_incomplete_text_sitemap(self):
        (self.site / "sitemap.txt").write_text(check_seo.PUBLIC_ROOT, encoding="utf-8")
        self.check("expected the same URL list")

    def replace(self, path, before, after):
        file = self.site / path
        text = file.read_text(encoding="utf-8")
        self.assertIn(before, text)
        file.write_text(text.replace(before, after), encoding="utf-8")

    def check(self, problem=None):
        output = StringIO()
        with patch.object(check_seo, "validate_favicons"), redirect_stdout(output):
            result = check_seo.main()
        self.assertEqual(result, int(problem is not None), output.getvalue())
        if problem:
            self.assertIn(problem, output.getvalue())

    def test_reciprocal_pages(self):
        self.check()

    def test_consistent_but_incorrect_public_urls(self):
        for root in ("https://other.example/ag-comp-arith-geom/", "https://arith-geom.github.io/"):
            with self.subTest(root=root):
                self.generate(root)
                self.check("expected one canonical URL")

    def test_swapped_canonical(self):
        base = check_seo.PUBLIC_ROOT
        self.replace("index.html", f'canonical" href="{base}"', f'canonical" href="{base}de/"')
        self.check("expected one canonical URL")

    def test_missing_return_link(self):
        self.replace("de/index.html", 'hreflang="en"', 'data-lang="en"')
        self.check("non-reciprocal")

    def test_missing_sitemap_location(self):
        self.replace("sitemap.xml", "</urlset>", "<url><loc/></url></urlset>")
        self.check("non-empty loc")

    def test_broken_json_ld(self):
        self.replace("index.html", '"WebPage"', "invalid")
        self.check("invalid JSON-LD")


if __name__ == "__main__":
    unittest.main()
