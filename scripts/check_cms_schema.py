#!/usr/bin/env python3
"""Check the nested fields of CMS-managed YAML files without rewriting them."""

from __future__ import annotations

import sys
from typing import Any

import yaml

from validate import ROOT, resolve_repo_file

LEGACY_TEXT_LIST = ".pages.yml.members.sections.members.research_interests"


def check_fields(fields: Any, records: list[tuple[str, Any]], schema: str) -> list[str]:
    """Check each definition once, including fields inside currently empty lists."""
    if not isinstance(fields, list) or not fields:
        return [f"{schema}: expected a non-empty fields list"]

    errors = []
    definitions = {}
    for index, field in enumerate(fields, 1):
        name = field.get("name") if isinstance(field, dict) else None
        if not isinstance(name, str) or not name.strip():
            errors.append(f"{schema}.fields[{index}]: missing field name")
        elif name in definitions:
            errors.append(f"{schema}: duplicate field {name!r}")
        else:
            definitions[name] = field

    objects = []
    for path, record in records:
        if not isinstance(record, dict):
            errors.append(f"{path}: expected an object")
            continue
        objects.append((path, record))
        for name in record:
            if name not in definitions:
                errors.append(f"{path}.{name}: no matching field in {schema}")

    for name, field in definitions.items():
        location = f"{schema}.{name}"
        is_list = field.get("type") == "list"
        repeated = is_list or field.get("list") is True or isinstance(field.get("list"), dict)
        element = field.get("field") if is_list else field
        kind = element.get("type") if isinstance(element, dict) else None
        if not isinstance(kind, str) or not kind:
            errors.append(f"{location}: missing field type")
            continue
        if kind == "select":
            options = element.get("options")
            values = options.get("values") if isinstance(options, dict) else None
            if not isinstance(values, list) or not values:
                errors.append(f"{location}: expected a non-empty options.values list")
                continue
            if "default" in element and element["default"] not in values:
                errors.append(f"{location}: default must be one of {values!r}")

        entries = []
        for path, record in objects:
            key = f"{path}.{name}"
            value = record.get(name)
            if value is None or (repeated and value == []) or (isinstance(value, str) and not value.strip()):
                if field.get("required"):
                    errors.append(f"{key}: required field is empty")
                continue
            if repeated:
                # Older profiles store research interests in a single text field.
                if location == LEGACY_TEXT_LIST and isinstance(value, str):
                    value = [value]
                if not isinstance(value, list):
                    errors.append(f"{key}: expected a list")
                    continue
                entries.extend((f"{key}[{i}]", v) for i, v in enumerate(value, 1))
            else:
                entries.append((key, value))

        if kind == "object":
            errors.extend(check_fields(element.get("fields"), entries, location))
            continue
        for key, value in entries:
            if isinstance(value, (dict, list)) or value is None:
                errors.append(f"{key}: expected a single {kind} value")
            elif kind == "select" and value not in values:
                errors.append(f"{key}: {value!r} is not one of {values!r}")
    return errors


def main() -> int:
    errors = []
    try:
        config = yaml.safe_load((ROOT / ".pages.yml").read_text(encoding="utf-8"))
        content = config.get("content") if isinstance(config, dict) else None
        if not isinstance(content, list) or not content:
            raise ValueError(".pages.yml: expected a non-empty content list")
        for item in content:
            if not isinstance(item, dict) or item.get("type") != "file":
                raise ValueError(".pages.yml: expected file content definitions")
            path = item.get("path")
            source = resolve_repo_file(path) if isinstance(path, str) else None
            if source is None:
                raise ValueError(f".pages.yml: invalid data path {path!r}")
            record = yaml.safe_load(source.read_text(encoding="utf-8"))
            if path == "_data/shortlinks.yml" and record is None:
                record = {}
            schema = f".pages.yml.{item.get('name')}"
            errors.extend(check_fields(item.get("fields"), [(path, record)], schema))
    except (OSError, ValueError, yaml.YAMLError) as error:
        errors.append(str(error))

    for error in errors:
        print(f"[ERROR] {error}")
    if errors:
        return 1
    print("Pages CMS fields match the managed data.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
