#!/usr/bin/env python3
"""Enforce lightweight generated-page performance invariants."""

from __future__ import annotations

import sys
from pathlib import Path
from urllib.parse import unquote

import yaml
from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parents[1]
SITE_DIR = ROOT / "_site"
DEFAULT_IMAGE = "/assets/img/heidelberg-4963800_1920.jpg"


def load_page(relative: str) -> BeautifulSoup:
    return BeautifulSoup((SITE_DIR / relative / "index.html").read_text(encoding="utf-8"), "html.parser")


def check_hero(homepage: BeautifulSoup, config: dict, errors: list[str]) -> None:
    hero = homepage.select_one(".hero-header picture img.hero-image")
    if hero is None or hero.get("fetchpriority") != "high":
        errors.append("/: hero image must be high-priority and use a picture element")
        return

    image = (config.get("image") or "").strip() or DEFAULT_IMAGE
    alt = (config.get("image_alt") or "").strip()
    if not unquote(hero.get("src", "")).endswith(image):
        errors.append("/: hero image does not match Home Page → Hero Section → Image")
    if image == DEFAULT_IMAGE:
        webp = homepage.select_one('.hero-header source[type="image/webp"]')
        if webp is None or len(webp.get("srcset", "").split(",")) != 3:
            errors.append("/: default hero must provide three responsive WebP candidates")
        if not hero.get("alt", "").strip():
            errors.append("/: default hero must have descriptive alternative text")
    elif homepage.select_one(".hero-header picture source") or hero.has_attr("srcset"):
        errors.append("/: responsive sources must not override the custom hero image")

    if (alt or image != DEFAULT_IMAGE) and hero.get("alt") != alt:
        errors.append("/: hero alternative text must match the CMS, including an empty decorative alt")


def main() -> int:
    errors: list[str] = []

    for relative in ("", "contact", "links", "members"):
        soup = load_page(relative)
        if soup.select_one("#MathJax-script"):
            errors.append(f"/{relative}: MathJax should not load on this page")
        if soup.select('script[src*="mdb.umd.min.js"]'):
            errors.append(f"/{relative}: unused MDB JavaScript is still loaded")

    if load_page("teaching").select_one('link[href*="mdb.min.css"]'):
        errors.append("/teaching/: resource buttons should not require the full MDB stylesheet")

    for relative in ("publications", "research", "teaching", "research/galois-representations",
                     "research/drinfeld-modular-forms"):
        if not load_page(relative).select_one("#MathJax-script"):
            errors.append(f"/{relative}: MathJax is required but missing")

    homepage = load_page("")
    home = yaml.safe_load((ROOT / "_data/home.yml").read_text(encoding="utf-8"))
    check_hero(homepage, home["hero"], errors)

    footer_logo = homepage.select_one(".footer-logo-img")
    if footer_logo is None or footer_logo.get("loading") != "lazy":
        errors.append("/: footer logo must be lazy-loaded")

    # Uncompressed baseline: 61 KB of compiled styles and 12 KB of site scripts.
    size_limits = {
        "assets/vendor/site.css": 155_000,
        "assets/vendor/icons.woff2": 15_000,
        "assets/vendor/inter-latin-wght-normal.woff2": 55_000,
        "assets/css/main.css": 75_000,
        "assets/img/heidelberg-480.webp": 50_000,
        "assets/img/heidelberg-960.webp": 160_000,
        "assets/img/heidelberg-1440.webp": 360_000,
    }
    for relative, limit in size_limits.items():
        path = SITE_DIR / relative
        if not path.is_file():
            errors.append(f"_site/{relative}: asset is missing")
        elif path.stat().st_size > limit:
            errors.append(f"_site/{relative}: {path.stat().st_size} bytes exceeds the {limit}-byte budget")

    js_bytes = sum(path.stat().st_size for path in (SITE_DIR / "assets/js").rglob("*.js"))
    if not js_bytes or js_bytes > 20_000:
        errors.append(f"_site/assets/js: expected site scripts totaling at most 20000 bytes, got {js_bytes}")

    for error in errors:
        print(f"[ERROR] {error}")
    if errors:
        print(f"\nPerformance validation failed with {len(errors)} error(s).")
        return 1
    print("Performance validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
