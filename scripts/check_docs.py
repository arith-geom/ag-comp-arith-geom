#!/usr/bin/env python3
"""Check local links in the repository guides and screenshots in the built gallery."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

import yaml
from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "_site"
# Inline links, image links and reference definitions used by the guides.
LINK = re.compile(r"(?:\]\(\s*|^\s*\[[^\]]+\]:\s*)(<[^>]+>|[^\s)]+)")


def check_links(document: Path) -> list[str]:
    errors = []
    fence = None
    for number, line in enumerate(document.read_text(encoding="utf-8").splitlines(), 1):
        if fence:
            if line.strip().startswith(fence):
                fence = None
            continue
        if line.lstrip().startswith(("```", "~~~")):
            fence = line.lstrip()[:3]
            continue
        for match in LINK.finditer(line):
            target = match.group(1).strip("<>")
            url = urlsplit(target)
            if url.scheme or url.netloc or not url.path:
                continue
            path = unquote(url.path)
            base = ROOT if path.startswith("/") else document.parent
            resolved = (base / path.lstrip("/")).resolve()
            if not resolved.is_relative_to(ROOT) or not resolved.exists():
                errors.append(f"{document.relative_to(ROOT)}:{number}: broken link {target!r}")
    return errors


def check_gallery() -> list[str]:
    gallery = SITE / "docs/cms-gallery/index.html"
    if not gallery.is_file():
        return [f"{gallery.relative_to(ROOT)}: missing gallery; build the site first"]

    config = yaml.safe_load((ROOT / "_config.yml").read_text(encoding="utf-8"))
    baseurl = (config.get("baseurl") or "").rstrip("/")
    soup = BeautifulSoup(gallery.read_text(encoding="utf-8"), "html.parser")
    images = soup.select("article img")
    if not images:
        return ["CMS gallery: no screenshots rendered"]

    errors = []
    screenshots = "assets/img/cms-screenshots/"
    expected = {file.name for file in (ROOT / screenshots).glob("*.png")}
    for image in images:
        src = image.get("src", "")
        url = urlsplit(src)
        path = unquote(url.path)
        if url.scheme or url.netloc or not path.startswith(f"{baseurl}/{screenshots}"):
            errors.append(f"CMS gallery: expected a project-relative screenshot URL, got {src!r}")
            continue
        asset = (SITE / path.removeprefix(f"{baseurl}/")).resolve()
        expected.discard(asset.name)
        if not asset.is_relative_to(SITE) or not asset.is_file():
            errors.append(f"CMS gallery: missing published screenshot {src!r}")
    if expected:
        errors.append(f"CMS gallery: screenshots not shown: {', '.join(sorted(expected))}")
    return errors


def main() -> int:
    errors = []
    for document in [ROOT / "README.md", *sorted((ROOT / "docs").rglob("*.md"))]:
        errors.extend(check_links(document))
    errors.extend(check_gallery())
    for error in errors:
        print(f"[ERROR] {error}")
    if errors:
        return 1
    print("Documentation links and CMS gallery passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
