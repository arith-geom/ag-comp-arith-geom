#!/usr/bin/env python3
"""Validate generated search and social metadata without modifying content."""

from __future__ import annotations

import json
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse

import yaml
from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parents[1]
SITE_DIR = ROOT / "_site"
# Independent of Jekyll's configuration so a wrong host or project prefix fails
# even when the canonical URLs, Open Graph and the sitemap all agree.
PUBLIC_ROOT = "https://arith-geom.github.io/ag-comp-arith-geom/"
SITEMAP_NAMESPACE = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def public_url(output: Path) -> str:
    path = output.relative_to(SITE_DIR)
    if path.name == "index.html":
        return PUBLIC_ROOT + path.as_posix().removesuffix("index.html")
    return PUBLIC_ROOT + path.as_posix()


def validate_alternates(
    pages: dict[str, dict[str, str]], navigation: set[str], errors: list[str]
) -> None:
    for url in navigation - pages.keys():
        errors.append(f"{url}: missing indexable navigation page")
    for url, links in pages.items():
        german = url.startswith(PUBLIC_ROOT + "de/")
        language = "de" if german else "en"
        if links.get(language) != url:
            errors.append(f"{url}: missing self-referencing {language} alternate")
        if not links.get("en") or links.get("x-default") != links.get("en"):
            errors.append(f"{url}: x-default must point to the English version")
        if url in navigation and "de" not in links:
            errors.append(f"{url}: missing German navigation alternate")
        for code, target in links.items():
            if code not in {"en", "de", "x-default"}:
                errors.append(f"{url}: unexpected hreflang {code!r}")
            elif code != "x-default":
                expected = "de" if target.startswith(PUBLIC_ROOT + "de/") else "en"
                if code != expected or pages.get(target) != links:
                    errors.append(f"{url}: invalid or non-reciprocal {code} alternate {target}")


def nonempty_attribute(element, attribute: str) -> bool:
    return element is not None and bool(str(element.get(attribute, "")).strip())


def png_dimensions(path: Path) -> tuple[int, int] | None:
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", data[16:24])


def validate_favicons(errors: list[str]) -> None:
    homepage = SITE_DIR / "index.html"
    try:
        soup = BeautifulSoup(homepage.read_text(encoding="utf-8"), "html.parser")
    except (OSError, UnicodeError) as error:
        errors.append(f"_site/index.html: cannot validate favicons: {error}")
        return

    icon_hrefs = {
        str(link.get("href", "")).strip()
        for link in soup.select('link[rel~="icon"]')
    }
    for suffix in (
        "/favicon.ico",
        "/assets/img/favicon.svg",
        "/assets/img/favicon-96x96.png",
    ):
        if not any(urlparse(href).path.endswith(suffix) for href in icon_hrefs):
            errors.append(f"_site/index.html: missing favicon link ending in {suffix}")

    touch_icon = soup.select_one('link[rel~="apple-touch-icon"]')
    if not nonempty_attribute(touch_icon, "href") or not urlparse(
        str(touch_icon.get("href", ""))
    ).path.endswith("/assets/img/apple-touch-icon.png"):
        errors.append("_site/index.html: missing Apple touch icon")

    ico_path = SITE_DIR / "favicon.ico"
    try:
        ico = ico_path.read_bytes()
    except OSError as error:
        errors.append(f"_site/favicon.ico: cannot be read: {error}")
    else:
        if len(ico) < 6:
            errors.append("_site/favicon.ico: invalid icon header")
        else:
            reserved, image_type, count = struct.unpack("<HHH", ico[:6])
            if (reserved, image_type) != (0, 1) or count < 1 or len(ico) < 6 + 16 * count:
                errors.append("_site/favicon.ico: expected a valid multi-size ICO file")
            else:
                dimensions = [
                    (
                        ico[6 + index * 16] or 256,
                        ico[7 + index * 16] or 256,
                    )
                    for index in range(count)
                ]
                if not any(width == height and width >= 48 for width, height in dimensions):
                    errors.append("_site/favicon.ico: requires a square 48px-or-larger icon")

    for relative, expected_size in (
        ("assets/img/favicon-96x96.png", 96),
        ("assets/img/apple-touch-icon.png", 180),
    ):
        dimensions = png_dimensions(SITE_DIR / relative)
        if dimensions != (expected_size, expected_size):
            errors.append(
                f"_site/{relative}: expected a {expected_size}x{expected_size} PNG"
            )

    svg_path = SITE_DIR / "assets" / "img" / "favicon.svg"
    try:
        svg = ET.parse(svg_path).getroot()
        view_box = [float(value) for value in svg.attrib.get("viewBox", "").split()]
    except (ET.ParseError, OSError, ValueError) as error:
        errors.append(f"_site/assets/img/favicon.svg: cannot parse SVG: {error}")
    else:
        if len(view_box) != 4 or view_box[2] != view_box[3] or view_box[2] < 48:
            errors.append(
                "_site/assets/img/favicon.svg: expected a square viewBox of at least 48px"
            )


def main() -> int:
    errors: list[str] = []
    canonical_urls: dict[str, Path] = {}
    alternates: dict[str, dict[str, str]] = {}

    for path in sorted(SITE_DIR.rglob("*.html")):
        relative = path.relative_to(ROOT)
        soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
        if soup.html is None:
            continue

        robots = soup.select_one('meta[name="robots"]')
        if robots and "noindex" in robots.get("content", "").lower():
            continue

        title = soup.title.get_text(strip=True) if soup.title else ""
        if not title:
            errors.append(f"{relative}: missing document title")

        description = soup.select_one('meta[name="description"]')
        if not nonempty_attribute(description, "content"):
            errors.append(f"{relative}: missing meta description")

        expected_url = public_url(path)
        expected_lang = "de" if expected_url.startswith(PUBLIC_ROOT + "de/") else "en"
        if soup.html.get("lang") != expected_lang:
            errors.append(f"{relative}: expected html lang={expected_lang}")
        links = alternates[expected_url] = {}
        for tag in soup.select('link[rel~="alternate"][hreflang]'):
            language = str(tag["hreflang"]).lower()
            if language in links:
                errors.append(f"{relative}: duplicate hreflang {language}")
            links[language] = str(tag.get("href", "")).strip()

        canonical = soup.select_one('link[rel~="canonical"]')
        if not nonempty_attribute(canonical, "href"):
            errors.append(f"{relative}: missing canonical URL")
        else:
            url = canonical["href"].strip()
            if len(soup.select('link[rel~="canonical"]')) != 1 or url != expected_url:
                errors.append(f"{relative}: expected one canonical URL {expected_url}, got {url}")
            if url in canonical_urls:
                errors.append(
                    f"{relative}: duplicate canonical URL also used by {canonical_urls[url]}: {url}"
                )
            canonical_urls[url] = relative

        for selector, attribute, label in (
            ('meta[property="og:title"]', "content", "Open Graph title"),
            ('meta[property="og:description"]', "content", "Open Graph description"),
            ('meta[property="og:url"]', "content", "Open Graph URL"),
            ('meta[property="og:image"]', "content", "Open Graph image"),
        ):
            if not nonempty_attribute(soup.select_one(selector), attribute):
                errors.append(f"{relative}: missing {label}")

        graph_url = soup.select_one('meta[property="og:url"]')
        if graph_url and graph_url.get("content") != expected_url:
            errors.append(f"{relative}: expected Open Graph URL {expected_url}")

        scripts = soup.select('script[type="application/ld+json"]')
        if not scripts:
            errors.append(f"{relative}: missing JSON-LD")
        for script in scripts:
            try:
                data = json.loads(script.get_text())
            except json.JSONDecodeError as error:
                errors.append(f"{relative}: invalid JSON-LD: {error}")
            else:
                if not isinstance(data, (dict, list)) or not data:
                    errors.append(f"{relative}: expected JSON-LD object or array")

    navigation = yaml.safe_load((ROOT / "_data/navigation.yml").read_text(encoding="utf-8"))
    validate_alternates(
        alternates, {PUBLIC_ROOT + entry["url"].lstrip("/") for entry in navigation}, errors
    )

    sitemap_path = SITE_DIR / "sitemap.xml"
    try:
        sitemap = ET.parse(sitemap_path)
    except (ET.ParseError, OSError) as error:
        errors.append(f"_site/sitemap.xml: cannot parse sitemap: {error}")
        sitemap_urls: list[str] = []
    else:
        sitemap_urls = []
        if sitemap.getroot().tag != "{" + SITEMAP_NAMESPACE["sm"] + "}urlset":
            errors.append("_site/sitemap.xml: expected a sitemap urlset")
        for entry in sitemap.findall("sm:url", SITEMAP_NAMESPACE):
            locations = entry.findall("sm:loc", SITEMAP_NAMESPACE)
            if len(locations) != 1 or not (locations[0].text or "").strip():
                errors.append("_site/sitemap.xml: expected one non-empty loc per URL")
                continue
            sitemap_urls.append(locations[0].text.strip())
        if len(sitemap_urls) != len(set(sitemap_urls)):
            errors.append("_site/sitemap.xml: contains duplicate URLs")

    try:
        text_urls = (SITE_DIR / "sitemap.txt").read_text(encoding="utf-8").splitlines()
        if not text_urls or text_urls != sitemap_urls:
            errors.append("_site/sitemap.txt: expected the same URL list as sitemap.xml")
    except (OSError, UnicodeError) as error:
        errors.append(f"_site/sitemap.txt: cannot read text sitemap: {error}")

    missing_from_sitemap = sorted(set(alternates) - set(sitemap_urls))
    for url in missing_from_sitemap:
        errors.append(f"_site/sitemap.xml: missing canonical URL {url}")

    unexpected_sitemap_urls = sorted(set(sitemap_urls) - set(alternates))
    for url in unexpected_sitemap_urls:
        errors.append(f"_site/sitemap.xml: non-canonical URL should be excluded: {url}")

    validate_favicons(errors)

    for error in errors:
        print(f"[ERROR] {error}")
    if errors:
        print(f"\nSEO validation failed with {len(errors)} error(s).")
        return 1

    print(
        f"SEO validation passed for {len(canonical_urls)} indexable pages and "
        f"{len(sitemap_urls)} sitemap URLs."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
