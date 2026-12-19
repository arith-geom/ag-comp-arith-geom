#!/usr/bin/env python3
"""Validate CMS-managed data without rewriting it."""

from __future__ import annotations

import re
import sys
from pathlib import Path, PurePosixPath
from typing import Any
from urllib.parse import ParseResult, parse_qsl, urlparse

import yaml


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "_data"
UPLOADS_DIR = ROOT / "assets" / "uploads"
SAFE_FILENAME = re.compile(r"^[A-Za-z0-9._-]+$")
# Keep in sync with ShortlinkGenerator::RESERVED.
RESERVED_SHORTLINKS = {
    ".", "..", "assets", "docs", "contact", "home", "links", "members",
    "publications", "research", "teaching", "index.html", "favicon.ico",
    "robots.txt", "feed.xml", "sitemap.xml", "search-index.json", "404.html",
}
INVALID_URL_CHAR = re.compile(r"[\s\x00-\x1f\x7f-\x9f\\]")
EMAIL_ADDRESS = re.compile(r"[\w%+'-]+(?:\.[\w%+'-]+)*@[\w-]+(?:\.[\w-]+)+")
SENSITIVE_QUERY_PARAMETER = re.compile(
    r"(?:^|[._-])(?:api[._-]?key|access[._-]?token|key|token|secret)(?:$|[._-])",
    re.IGNORECASE,
)
UPLOAD_EXTENSIONS = {".gif", ".jpeg", ".jpg", ".pdf", ".png", ".svg", ".webp"}
LEGACY_UPLOAD_MISMATCHES = {"assets/uploads/Boeckle.pdf"}


def has_safe_path_components(path: PurePosixPath) -> bool:
    return bool(path.parts) and all(SAFE_FILENAME.fullmatch(part) for part in path.parts)


def resolve_repo_file(value: str) -> Path | None:
    if not value or "\\" in value:
        return None
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts:
        return None
    root = ROOT.resolve()
    candidate = (root / Path(*path.parts)).resolve()
    try:
        candidate.relative_to(root)
    except ValueError:
        return None
    return candidate


def parse_web_url(value: str) -> ParseResult | None:
    if INVALID_URL_CHAR.search(value):
        return None
    try:
        parsed = urlparse(value)
        if parsed.scheme in {"http", "https"} and parsed.hostname and parsed.port != 0:
            return parsed
    except ValueError:
        # Malformed IPv6 addresses and ports should produce field-level errors.
        pass
    return None


def is_sensitive_query_parameter(name: str) -> bool:
    normalized = name.casefold()
    compact = re.sub(r"[._-]", "", normalized)
    return compact in {
        "key",
        "apikey",
        "token",
        "accesstoken",
        "secret",
        "clientsecret",
    } or bool(SENSITIVE_QUERY_PARAMETER.search(normalized))


class Validator:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warning(self, message: str) -> None:
        self.warnings.append(message)

    def load_yaml(self, filename: str) -> Any:
        path = DATA_DIR / filename
        try:
            with path.open(encoding="utf-8") as stream:
                return yaml.safe_load(stream)
        except FileNotFoundError:
            self.error(f"{path.relative_to(ROOT)}: file not found")
        except (OSError, UnicodeError, yaml.YAMLError) as error:
            self.error(f"{path.relative_to(ROOT)}: cannot be read: {error}")
        return None

    def require_mapping(self, value: Any, location: str) -> dict[str, Any] | None:
        if not isinstance(value, dict):
            self.error(f"{location}: expected an object")
            return None
        return value

    def require_list(self, value: Any, location: str) -> list[Any] | None:
        if not isinstance(value, list):
            self.error(f"{location}: expected a list")
            return None
        return value

    def require_text(self, value: Any, location: str) -> None:
        if not isinstance(value, str) or not value.strip():
            self.error(f"{location}: expected non-empty text")

    def require_year(self, value: Any, location: str) -> None:
        if not re.fullmatch(r"[1-9][0-9]{3}", str(value)):
            self.error(f"{location}: expected a four-digit year, e.g. 2025")

    def require_email(self, value: Any, location: str) -> None:
        if not isinstance(value, str) or not EMAIL_ADDRESS.fullmatch(value):
            self.error(f"{location}: expected an email address, e.g. name@uni.example")

    def validate_uploads(self) -> None:
        if not UPLOADS_DIR.is_dir():
            self.warning("assets/uploads: directory not found")
            return

        for path in sorted(UPLOADS_DIR.rglob("*")):
            if not path.is_file():
                continue
            relative = path.relative_to(ROOT)
            relative_name = relative.as_posix()
            upload_path = path.relative_to(UPLOADS_DIR)
            if not has_safe_path_components(PurePosixPath(upload_path.as_posix())):
                self.error(f"{relative}: path contains unsafe characters")
            if path.suffix.casefold() not in UPLOAD_EXTENSIONS:
                self.error(f"{relative}: unsupported upload type {path.suffix or '(none)'}")
            try:
                size = path.stat().st_size
            except OSError as error:
                self.warning(f"{relative}: cannot read file size: {error}")
                continue
            if size == 0:
                self.error(f"{relative}: uploaded file is empty")
                continue
            size_mb = size / (1024 * 1024)
            if size_mb > 5:
                self.error(f"{relative}: upload exceeds the 5 MB limit ({size_mb:.2f} MB)")

            if path.suffix.casefold() == ".pdf":
                try:
                    with path.open("rb") as stream:
                        is_pdf = stream.read(5) == b"%PDF-"
                except OSError as error:
                    self.warning(f"{relative}: cannot inspect file type: {error}")
                    continue
                if not is_pdf and relative_name in LEGACY_UPLOAD_MISMATCHES:
                    self.warning(
                        f"{relative}: legacy file is not a PDF; replace it through a "
                        "content-reviewed asset change"
                    )
                elif not is_pdf:
                    self.error(f"{relative}: file content does not match its .pdf extension")

    def validate_pages_cms(self) -> None:
        config_path = ROOT / ".pages.yml"
        try:
            with config_path.open(encoding="utf-8") as stream:
                config = yaml.safe_load(stream)
        except (OSError, UnicodeError, yaml.YAMLError) as error:
            self.error(f".pages.yml: cannot be read: {error}")
            return

        config = self.require_mapping(config, ".pages.yml")
        if config is None:
            return

        content = self.require_list(config.get("content"), ".pages.yml.content")
        if content is not None:
            names: set[str] = set()
            for index, raw_item in enumerate(content, start=1):
                location = f".pages.yml.content[{index}]"
                item = self.require_mapping(raw_item, location)
                if item is None:
                    continue
                name = item.get("name")
                self.require_text(name, f"{location}.name")
                if isinstance(name, str):
                    if name in names:
                        self.error(f"{location}.name: duplicate content name {name!r}")
                    names.add(name)
                path = item.get("path")
                self.require_text(path, f"{location}.path")
                if isinstance(path, str):
                    repo_file = resolve_repo_file(path)
                    if repo_file is None:
                        self.error(f"{location}.path: expected a safe repository-relative path")
                    elif not repo_file.is_file():
                        self.error(f"{location}.path: file does not exist: {path}")
                if item.get("type") == "file":
                    operations = self.require_mapping(
                        item.get("operations"), f"{location}.operations"
                    )
                    if operations is not None:
                        for operation in ("create", "rename", "delete"):
                            if operations.get(operation) is not False:
                                self.error(
                                    f"{location}.operations.{operation}: expected false "
                                    "for a protected singleton file"
                                )

        actions = self.require_list(config.get("actions", []), ".pages.yml.actions")
        if actions is not None:
            for index, raw_action in enumerate(actions, start=1):
                location = f".pages.yml.actions[{index}]"
                action = self.require_mapping(raw_action, location)
                if action is None:
                    continue
                workflow = action.get("workflow")
                self.require_text(workflow, f"{location}.workflow")
                if not isinstance(workflow, str):
                    continue
                workflow_name = Path(workflow)
                if workflow_name.name != workflow or workflow_name.suffix not in {
                    ".yml",
                    ".yaml",
                }:
                    self.error(f"{location}.workflow: expected a workflow filename")
                    continue
                workflow_path = ROOT / ".github" / "workflows" / workflow
                if not workflow_path.is_file():
                    self.error(f"{location}.workflow: file does not exist: {workflow}")

    def validate_members(self) -> None:
        data = self.require_mapping(self.load_yaml("members.yml"), "_data/members.yml")
        if data is None:
            return
        sections = self.require_list(data.get("sections"), "_data/members.yml.sections")
        if sections is None:
            return

        names: set[str] = set()
        for section_index, raw_section in enumerate(sections, start=1):
            location = f"_data/members.yml.sections[{section_index}]"
            section = self.require_mapping(raw_section, location)
            if section is None:
                continue
            members = self.require_list(section.get("members", []), f"{location}.members")
            if members is None:
                continue
            for member_index, raw_member in enumerate(members, start=1):
                member_location = f"{location}.members[{member_index}]"
                member = self.require_mapping(raw_member, member_location)
                if member is None:
                    continue
                name = member.get("name")
                self.require_text(name, f"{member_location}.name")
                if member.get("email") not in (None, ""):
                    self.require_email(member["email"], f"{member_location}.email")
                if isinstance(name, str) and name.strip():
                    normalized = name.casefold().strip()
                    if normalized in names:
                        self.error(f"{member_location}.name: duplicate member name {name!r}")
                    names.add(normalized)

    def validate_publications(self) -> None:
        data = self.require_mapping(self.load_yaml("publications.yml"), "_data/publications.yml")
        if data is None:
            return
        publications = self.require_list(
            data.get("publications"), "_data/publications.yml.publications"
        )
        if publications is None:
            return

        titles: set[str] = set()
        for index, raw_publication in enumerate(publications, start=1):
            location = f"_data/publications.yml.publications[{index}]"
            publication = self.require_mapping(raw_publication, location)
            if publication is None:
                continue
            title = publication.get("title")
            self.require_text(title, f"{location}.title")
            self.require_year(publication.get("year"), f"{location}.year")
            if isinstance(title, str) and title.strip():
                normalized = title.casefold().strip()
                if normalized in titles:
                    self.error(f"{location}.title: duplicate publication title {title!r}")
                titles.add(normalized)

    def validate_teaching(self) -> None:
        data = self.require_mapping(self.load_yaml("teaching.yml"), "_data/teaching.yml")
        if data is None:
            return
        years = self.require_list(data.get("courses"), "_data/teaching.yml.courses")
        if years is None:
            return

        for year_index, raw_year in enumerate(years, start=1):
            year_location = f"_data/teaching.yml.courses[{year_index}]"
            year = self.require_mapping(raw_year, year_location)
            if year is None:
                continue
            self.require_year(year.get("year"), f"{year_location}.year")
            semesters = self.require_list(year.get("semesters", []), f"{year_location}.semesters")
            if semesters is None:
                continue
            for semester_index, raw_semester in enumerate(semesters, start=1):
                semester_location = f"{year_location}.semesters[{semester_index}]"
                semester = self.require_mapping(raw_semester, semester_location)
                if semester is None:
                    continue
                if semester.get("semester") not in ("Winter", "Summer"):
                    self.error(f"{semester_location}.semester: expected Winter or Summer")
                courses = self.require_list(
                    semester.get("courses", []), f"{semester_location}.courses"
                )
                if courses is None:
                    continue
                titles: set[str] = set()
                for course_index, raw_course in enumerate(courses, start=1):
                    course_location = f"{semester_location}.courses[{course_index}]"
                    course = self.require_mapping(raw_course, course_location)
                    if course is None:
                        continue
                    title = course.get("title")
                    self.require_text(title, f"{course_location}.title")
                    if isinstance(title, str) and title.strip():
                        normalized = title.casefold().strip()
                        if normalized in titles:
                            self.error(
                                f"{course_location}.title: duplicate course title {title!r} "
                                "within the same semester"
                            )
                        titles.add(normalized)

    def validate_shortlinks(self) -> None:
        loaded = self.load_yaml("shortlinks.yml")
        if loaded is None:
            # Pages CMS represents an empty optional collection as an empty file.
            return
        data = self.require_mapping(loaded, "_data/shortlinks.yml")
        if data is None:
            return
        links = self.require_list(data.get("shortlinks"), "_data/shortlinks.yml.shortlinks")
        if links is None:
            return

        slugs: set[str] = set()
        for index, raw_link in enumerate(links, start=1):
            location = f"_data/shortlinks.yml.shortlinks[{index}]"
            link = self.require_mapping(raw_link, location)
            if link is None:
                continue
            slug = link.get("slug")
            self.require_text(slug, f"{location}.slug")
            target = link.get("target")
            self.require_text(target, f"{location}.target")
            if isinstance(slug, str) and slug.strip():
                segment = slug.strip().strip("/")
                normalized = segment.lower()
                if not SAFE_FILENAME.fullmatch(segment):
                    self.error(f"{location}.slug: expected one URL-safe path segment")
                elif normalized in RESERVED_SHORTLINKS:
                    self.error(f"{location}.slug: {slug!r} is reserved by the site")
                elif normalized in slugs:
                    self.error(f"{location}.slug: duplicate shortlink slug {slug!r}")
                slugs.add(normalized)
            if isinstance(target, str) and target.strip():
                value = target.strip()
                is_internal = (
                    value.startswith("/") and not value.startswith("//")
                    and not INVALID_URL_CHAR.search(value)
                )
                if not is_internal and parse_web_url(value) is None:
                    self.error(
                        f"{location}.target: expected a root-relative path or HTTP(S) URL"
                    )

    def validate_contact(self) -> None:
        data = self.require_mapping(self.load_yaml("contact.yml"), "_data/contact.yml")
        if data is None:
            return
        details = self.require_list(data.get("contact_details", []), "_data/contact.yml.contact_details")
        for index, record in enumerate(details or [], start=1):
            location = f"_data/contact.yml.contact_details[{index}]"
            detail = self.require_mapping(record, location)
            if detail is not None and detail.get("group_email"):
                self.require_email(detail["group_email"], f"{location}.group_email")
        emails = self.require_list(data.get("email", []), "_data/contact.yml.email")
        for index, raw_email in enumerate(emails or [], start=1):
            location = f"_data/contact.yml.email[{index}]"
            email = self.require_mapping(raw_email, location)
            if email is not None:
                self.require_email(email.get("address"), f"{location}.address")
        addresses = self.require_list(data.get("address"), "_data/contact.yml.address")
        if addresses is None:
            return
        for index, raw_address in enumerate(addresses, start=1):
            location = f"_data/contact.yml.address[{index}]"
            address = self.require_mapping(raw_address, location)
            if address is None:
                continue
            map_url = address.get("map_url")
            self.require_text(map_url, f"{location}.map_url")
            if not isinstance(map_url, str) or not map_url.strip():
                continue
            parsed = parse_web_url(map_url.strip())
            if parsed is None or parsed.scheme != "https":
                self.error(f"{location}.map_url: expected an HTTPS URL")
                continue
            sensitive_parameters = {
                name
                for name, _value in parse_qsl(parsed.query, keep_blank_values=True)
                if is_sensitive_query_parameter(name)
            }
            if sensitive_parameters:
                names = ", ".join(sorted(sensitive_parameters))
                self.error(f"{location}.map_url: must not contain secret parameter(s): {names}")

    def run(self) -> int:
        self.validate_pages_cms()
        self.validate_uploads()
        self.validate_members()
        self.validate_publications()
        self.validate_teaching()
        self.validate_shortlinks()
        self.validate_contact()

        for message in self.warnings:
            print(f"[WARNING] {message}")
        for message in self.errors:
            print(f"[ERROR] {message}")

        if self.errors:
            print(f"\nValidation failed with {len(self.errors)} error(s).")
            return 1
        print(f"Validation passed with {len(self.warnings)} warning(s).")
        return 0


if __name__ == "__main__":
    sys.exit(Validator().run())
