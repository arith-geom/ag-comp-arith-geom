#!/usr/bin/env python3
"""Check the deployment artifact and markup that generic link checks allow."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

import yaml
from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parents[1]
SITE_DIR = ROOT / "_site"
DEVELOPMENT_PATHS = (
    "Gemfile", "Gemfile.lock", "Rakefile", "README.md", "SECURITY.md",
    "node_modules", "package.json", "package-lock.json", "playwright.config.js",
    "playwright-report", "test-results", "e2e", "requirements-dev.txt", "scripts",
)


def check_search(entries: object, pages: dict[str, set[str]], navigation: list[str]) -> list[str]:
    """Search URLs are relative to the project, before the browser adds its prefix."""
    index = "_site/search-index.json"
    if not isinstance(entries, list) or not entries:
        return [f"{index}: expected a non-empty list"]
    routes = {"/" + page.removesuffix("index.html") for page in pages}
    required = set(navigation)
    for route in routes:
        if route.startswith("/de/") or any(
            route.startswith(prefix) and route != prefix
            for prefix in ("/members/", "/teaching/", "/publications/")
        ):
            required.add(route)

    errors = []
    for i, entry in enumerate(entries, 1):
        label = f"{index}[{i}]"
        if not isinstance(entry, dict):
            errors.append(f"{label}: expected an object")
            continue
        for key in ("title", "type", "text"):
            value = entry.get(key)
            if not isinstance(value, str) or (key != "text" and not value.strip()):
                errors.append(f"{label}.{key}: expected {'text' if key == 'text' else 'nonblank text'}")
        for suffix, record in (("", entry), (".de", entry.get("de"))):
            if suffix and record is None:
                continue
            url = record.get("url") if isinstance(record, dict) else None
            if not isinstance(url, str) or url not in routes:
                errors.append(f"{label}{suffix}.url: no published page at {url!r}")
            else:
                required.discard(url)
            if suffix and isinstance(record, dict) and "title" in record:
                if not isinstance(record["title"], str) or not record["title"].strip():
                    errors.append(f"{label}{suffix}.title: expected nonblank text")
    errors.extend(f"{index}: missing page {route}" for route in sorted(required))
    return errors


def check_links(site: Path, pages: dict[str, set[str]], links: dict[str, str],
                baseurl: str, origin: str) -> list[str]:
    """Check each resolved link once, after all IDs and legacy named anchors are known."""
    errors = []
    host = urlsplit(origin).netloc
    for href, source in links.items():
        url = urlsplit(href)
        if url.scheme not in ("http", "https") or url.netloc != host:
            continue
        if url.path != baseurl and not url.path.startswith(baseurl + "/"):
            continue  # An absolute URL can point to another project on the same host.
        relative = unquote(url.path.removeprefix(baseurl)).lstrip("/")
        file = site / relative
        if "\x00" in relative or ".." in Path(relative).parts or "\\" in relative or not file.resolve().is_relative_to(site):
            errors.append(f"{source}: invalid internal path {href!r}")
            continue
        if file.is_dir():
            file /= "index.html"
        if not file.is_file() or not file.stat().st_size:
            errors.append(f"{source}: missing or empty destination {href!r}")
            continue
        if file.suffix.lower() == ".pdf":
            with file.open("rb") as stream:
                if stream.read(5) != b"%PDF-":
                    errors.append(f"{source}: invalid PDF {href!r}")
        fragment = unquote(url.fragment.split(":~:", 1)[0])
        if fragment and fragment.lower() != "top" and file.suffix == ".html":
            if fragment not in pages.get(file.relative_to(site).as_posix(), set()):
                errors.append(f"{source}: missing anchor in {href!r}")
    return errors


def check_citations(page: Path, linked: set[str]) -> list[str]:
    errors = []
    for name, marker in (("citation.bib", b"@"), ("citation.ris", b"TY  - ")):
        file = page.parent / name
        if name not in linked:
            errors.append(f"{page}: missing download link for {name}")
        if not file.is_file() or not file.read_bytes().startswith(marker):
            errors.append(f"{file}: missing or invalid citation export")
    return errors


def language_switch(soup: BeautifulSoup, url: str, errors: list[str]) -> str:
    """Check the visible header link against the language advertised to search engines."""
    language = "en" if soup.html.get("lang") == "de" else "de"
    switches = soup.select(".header-main a.language-switch[href]")
    if len(switches) != 1:
        errors.append(f"{url}: expected one language switch, found {len(switches)}")
        return ""
    switch = switches[0]
    alternate = soup.select_one(f'link[rel~="alternate"][hreflang="{language}"][href]')
    try:
        target = urljoin(url, switch["href"])
        expected = urljoin(url, alternate["href"]) if alternate else None
    except ValueError:
        errors.append(f"{url}: invalid language switch URL")
        return ""
    if (switch.get("hreflang") != language or switch.get_text(strip=True).lower() != language
            or target != expected):
        errors.append(f"{url}: language switch does not match {language} alternate")
    return target


def check_translations(switches: dict[str, str], resources: dict[str, set[str]], root: str) -> list[str]:
    errors = []
    for url, target in switches.items():
        if not target:
            continue  # The missing or malformed switch was already reported.
        if target == url or switches.get(target) != url:
            errors.append(f"{url}: missing reciprocal language switch at {target!r}")
            continue
        route = url.removeprefix(root).strip("/").split("/")
        if route[0] == "de":
            continue
        detail = len(route) > 1 and route[0] in {"members", "publications", "teaching", "research", "links"}
        for page, other in ((url, target), (target, url)):
            for missing in sorted(resources[other] - resources[page]):
                # Overview pages may link to language-specific university pages.
                if detail or is_download(missing, root):
                    errors.append(f"{page}: missing translated resource from {other}: {missing}")
    return errors


def is_download(target: str, root: str) -> bool:
    return (target.startswith(root + "assets/")
            or unquote(urlsplit(target).path).lower().endswith((".pdf", ".bib", ".ris")))


def is_resource(target: str, root: str, download: bool) -> bool:
    return download or not target.startswith(root) or is_download(target, root)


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

    pages = {}
    links = {}
    switches = {}
    resources = {}
    origin = config["url"].rstrip("/")
    root = f"{origin}{baseurl}/"
    for path in sorted(SITE_DIR.rglob("*.html")):
        relative = path.relative_to(ROOT)
        soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")

        if soup.html is None:
            continue

        is_redirect = soup.select_one('meta[http-equiv="refresh"]') is not None
        if not is_redirect and soup.select_one("main h1, [role='main'] h1") is None:
            errors.append(f"{relative}: main content is missing an h1")

        ids = [str(element["id"]) for element in soup.select("[id]")]
        source = path.relative_to(SITE_DIR).as_posix()
        pages[source] = set(ids) | {a["name"] for a in soup.select("a[name]")}
        duplicate_ids = sorted({value for value in ids if ids.count(value) > 1})
        for duplicate_id in duplicate_ids:
            errors.append(f"{relative}: duplicate id {duplicate_id!r}")

        for image in soup.find_all("img"):
            if not image.has_attr("alt"):
                errors.append(f"{relative}: image is missing alt text")

        for frame in soup.find_all("iframe"):
            if not str(frame.get("title", "")).strip():
                errors.append(f"{relative}: iframe is missing a title")

        source_url = root + source.removesuffix("index.html")
        directory = urljoin(source_url, ".")
        robots = soup.select_one('meta[name="robots"]')
        if not is_redirect and not (robots and "noindex" in robots.get("content", "").lower()):
            switches[source_url] = language_switch(soup, source_url, errors)
        resources[source_url] = set()
        downloads = set()
        for tag, attribute in (("a", "href"), ("img", "src"), ("script", "src"),
                               ("object", "data"), ("embed", "src"), ("iframe", "src")):
            for element in soup.find_all(tag):
                if not element.has_attr(attribute):
                    continue
                href = str(element[attribute]).strip()
                if not href:
                    errors.append(f"{relative}: empty {tag}[{attribute}]")
                    continue
                try:
                    target = urljoin(source_url, href)
                    route = urlsplit(target).path
                except ValueError:
                    errors.append(f"{relative}: invalid URL {href!r}")
                    continue
                if href.startswith("/") and not href.startswith("//"):
                    if route != baseurl and not route.startswith(baseurl + "/"):
                        errors.append(f"{relative}: link {href!r} is missing project prefix {baseurl!r}")
                links.setdefault(target, source)
                if tag in {"a", "object", "embed", "iframe"} and is_resource(
                    target, root, element.has_attr("download")
                ):
                    resources[source_url].add(target)
                if tag == "a" and target.startswith(directory):
                    downloads.add(target.removeprefix(directory).split("?", 1)[0])
        if path.match("publications/*/index.html") and not is_redirect:
            errors.extend(check_citations(path, downloads))

    errors.extend(check_translations(switches, resources, root))
    errors.extend(check_links(SITE_DIR, pages, links, baseurl, origin))
    search_index_path = SITE_DIR / "search-index.json"
    try:
        search_entries = json.loads(search_index_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        errors.append(f"_site/search-index.json: cannot be read: {error}")
        search_entries = []
    navigation = yaml.safe_load((ROOT / "_data/navigation.yml").read_text(encoding="utf-8"))
    errors.extend(check_search(search_entries, pages, [item["url"] for item in navigation]))

    for error in errors:
        print(f"[ERROR] {error}")
    if errors:
        print(f"\nGenerated-site validation failed with {len(errors)} error(s).")
        return 1

    print("Generated-site validation passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
