#!/usr/bin/env python3
"""Report content worth reviewing. Never modify the CMS records or assets."""

from __future__ import annotations

import argparse
import http.client
import json
import re
import time
from datetime import date
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote

import yaml

from audit_assets import ROOT, inventory


def normalize_doi(value: str) -> str:
    return re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "", value.strip().casefold())


@lru_cache(maxsize=512)
def registry_record(doi: str) -> tuple[str, str]:
    """One request per distinct identifier per run. Never follow redirects."""
    datacite = doi.startswith("10.48550/")
    host, path = ("api.datacite.org", "/dois/") if datacite else ("api.crossref.org", "/works/")
    connection = http.client.HTTPSConnection(host, timeout=8)
    time.sleep(1)
    try:
        connection.request("GET", path + quote(doi), headers={
            "User-Agent": "arith-geom-editorial/1.0 (+https://arith-geom.github.io/ag-comp-arith-geom/)",
            "Accept": "application/json",
        })
        response = connection.getresponse()
        if response.status != 200:
            raise ValueError(f"{host} returned HTTP {response.status}")
        result = json.loads(response.read(2_000_000))
        if datacite:
            fields = result["data"]["attributes"]
            return fields["titles"][0]["title"], str(fields["publicationYear"])
        fields = result["message"]
        return fields["title"][0], str(fields["published"]["date-parts"][0][0])
    finally:
        connection.close()


def publication_notes(records: list[dict], today: date, verify: bool) -> list[str]:
    notes = []
    seen = {}
    for i, record in enumerate(records, 1):
        title = " ".join(str(record.get("title") or "").split())
        year = str(record.get("year", ""))
        authors = str(record.get("authors") or "").strip()
        mr = str(record.get("mr_number") or "").strip()
        doi = normalize_doi(str(record.get("doi") or ""))
        issues = []
        if not title or title.casefold().startswith("published version"):
            issues.append("missing or placeholder title")
        if not re.fullmatch(r"\d{4}", year) or not 1000 <= int(year) <= today.year + 1:
            issues.append(f"check year {year!r}")
        if mr and not re.fullmatch(r"(?:MR\s*)?[0-9]{1,7}", mr, re.I):
            issues.append(f"check MathSciNet number {mr}")
        if not record.get("author_list") and (
            not authors or re.search(r"joint with|published version|\b(?:19|20)\d\d\b", authors, re.I)
        ):
            issues.append("verify full authorship")
        if record.get("status") == "Journal Article" and not record.get("journal_details"):
            issues.append("missing journal details")
        if doi:
            if not re.fullmatch(r"10\.[0-9]{4,9}/\S+", doi):
                issues.append("check DOI format")
            elif doi in seen:
                issues.append(f"same DOI as publication {seen[doi]}")
            else:
                seen[doi] = i
                if verify:
                    try:
                        name, published = registry_record(doi)
                        if re.sub(r"\W", "", str(name).casefold()) != re.sub(r"\W", "", title.casefold()):
                            issues.append(f"registry title {str(name)[:180]!r}")
                        if year != published:
                            issues.append(f"registry year {published}, recorded {year}")
                    except (OSError, http.client.HTTPException, ValueError, KeyError, IndexError, TypeError) as exc:
                        issues.append(f"DOI {doi} unverified ({exc})")
        if issues:
            notes.append(f"[{i}] {title[:80]} — " + ", ".join(issues))
    return notes


def teaching_notes(years: list[dict], today: date) -> list[str]:
    notes = []
    latest = 0
    for year in years:
        number = int(year["year"])
        if number == 9999:  # Historical placeholder, not a scheduled semester.
            continue
        for term in year.get("semesters") or []:
            for course in term.get("courses") or []:
                latest = max(latest, number)
                label = f"{term['semester']} {number} — {course['title']}"
                resources = (course.get("links") or []) + (course.get("pdfs") or [])
                if any(not (item.get("url") or item.get("file")) for item in resources):
                    notes.append(f"{label} — resource without a destination")
                elif not resources and not (course.get("body") or course.get("description")):
                    notes.append(f"{label} — metadata only")
    if not latest:
        notes.insert(0, "No courses recorded.")
    elif latest < today.year - int(today.month < 4):
        notes.insert(0, f"Latest course year is {latest}. Check whether current courses are missing.")
    return notes


def asset_notes(assets: dict) -> list[str]:
    notes = [f"Check file signature: {name}" for name in assets["type_mismatches"]]
    for group in assets["duplicate_groups"]:
        if group[0]["size"]:
            notes.append("Identical files: " + ", ".join(item["path"] for item in group))
    return notes


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="write a plain text report instead of printing")
    parser.add_argument("--verify-dois", action="store_true", help="send DOIs to Crossref or DataCite")
    args = parser.parse_args()
    today = date.today()
    publications = yaml.safe_load((ROOT / "_data/publications.yml").read_text(encoding="utf-8"))
    teaching = yaml.safe_load((ROOT / "_data/teaching.yml").read_text(encoding="utf-8"))
    sections = {
        "_data/publications.yml (one-based entries)": publication_notes(publications["publications"], today, args.verify_dois),
        "_data/teaching.yml": teaching_notes(teaching["courses"], today),
        "Assets": asset_notes(inventory()),
    }
    lines = [
        f"Editorial review — {today}",
        "Confirm each finding against the original source. Duplicate files may have public links.",
        "DOI comparison requested (titles and years only)." if args.verify_dois else "Offline review. No DOI registry calls.",
    ]
    for title, notes in sections.items():
        lines.extend(["", f"{title} — {len(notes)} items", *notes])
    report = "\n".join(lines) + "\n"
    if args.output:
        args.output.write_text(report, encoding="utf-8")
    else:
        print(report, end="")


if __name__ == "__main__":
    main()
