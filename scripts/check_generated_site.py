#!/usr/bin/env python3
"""Check the deployment artifact and markup that generic link checks allow."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from urllib.parse import urlsplit

import yaml
from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parents[1]
SITE_DIR = ROOT / "_site"
DEVELOPMENT_PATHS = (
    "Gemfile", "Gemfile.lock", "Rakefile", "README.md", "SECURITY.md",
    "node_modules", "package.json", "package-lock.json", "playwright.config.js",
    "playwright-report", "test-results", "e2e", "requirements-dev.txt", "scripts",
)


def main() -> int:
    if not SITE_DIR.is_dir():
        print("[ERROR] _site does not exist; build the site first.")
        return 1

    errors: list[str] = []
    config = yaml.safe_load((ROOT / "_config.yml").read_text(encoding="utf-8"))
    baseurl = (config.get("baseurl") or "").rstrip("/")
    for name in DEVELOPMENT_PATHS:
        if (SITE_DIR / name).exists():
            errors.append(f"_site/{name}: development files must be excluded from deployment")
    for path in sorted((SITE_DIR / "docs").rglob("*.md")):
        errors.append(f"{path.relative_to(ROOT)}: raw documentation must stay in the repository")
    if not (SITE_DIR / "docs/cms-gallery/index.html").is_file():
        errors.append("_site/docs/cms-gallery/index.html: missing public screenshot gallery")

    for path in sorted(SITE_DIR.rglob("*.html")):
        relative = path.relative_to(ROOT)
        soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")

        if soup.html is None:
            continue

        is_redirect = soup.select_one('meta[http-equiv="refresh"]') is not None
        if not is_redirect and soup.select_one("main h1, [role='main'] h1") is None:
            errors.append(f"{relative}: main content is missing an h1")

        ids = [str(element["id"]) for element in soup.select("[id]")]
        duplicate_ids = sorted({value for value in ids if ids.count(value) > 1})
        for duplicate_id in duplicate_ids:
            errors.append(f"{relative}: duplicate id {duplicate_id!r}")

        for image in soup.find_all("img"):
            if not image.has_attr("alt"):
                errors.append(f"{relative}: image is missing alt text")

        for frame in soup.find_all("iframe"):
            if not str(frame.get("title", "")).strip():
                errors.append(f"{relative}: iframe is missing a title")

        for tag, attribute in (("a", "href"), ("img", "src"), ("script", "src")):
            for element in soup.find_all(tag):
                if element.has_attr(attribute) and not str(element[attribute]).strip():
                    errors.append(f"{relative}: empty {tag}[{attribute}]")
                if tag == "a" and baseurl:
                    href = str(element.get("href", "")).strip()
                    if href.startswith("/") and not href.startswith("//"):
                        route = urlsplit(href).path
                        if route != baseurl and not route.startswith(baseurl + "/"):
                            errors.append(f"{relative}: link {href!r} is missing project prefix {baseurl!r}")

    search_index_path = SITE_DIR / "search-index.json"
    try:
        search_entries = json.loads(search_index_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        errors.append(f"_site/search-index.json: cannot be read: {error}")
        search_entries = []
    if not isinstance(search_entries, list) or not search_entries:
        errors.append("_site/search-index.json: expected a non-empty list")
    else:
        for index, entry in enumerate(search_entries, start=1):
            location = f"_site/search-index.json[{index}]"
            if not isinstance(entry, dict):
                errors.append(f"{location}: expected an object")
                continue
            for field in ("title", "url", "type", "text"):
                if not isinstance(entry.get(field), str):
                    errors.append(f"{location}.{field}: expected text")
            url = entry.get("url")
            if isinstance(url, str) and (not url.startswith("/") or url.startswith("//")):
                errors.append(f"{location}.url: expected a root-relative URL")

    for error in errors:
        print(f"[ERROR] {error}")
    if errors:
        print(f"\nGenerated-site validation failed with {len(errors)} error(s).")
        return 1

    print("Generated-site validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
