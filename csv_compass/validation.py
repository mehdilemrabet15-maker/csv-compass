"""Validate an ordered CSV header and stream individual issues."""

import json
import re
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from .reader import records


class SchemaError(ValueError):
    """Unreadable or invalid schema."""


@dataclass(frozen=True)
class Issue:
    line: int
    column: int | None
    name: str | None
    code: str
    message: str


def _date(value):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


_CHECKS = {
    "string": lambda value: True,
    "integer": re.compile(r"[+-]?[0-9]+").fullmatch,
    "number": re.compile(r"[+-]?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?").fullmatch,
    "boolean": lambda value: value in ("true", "false"),
    "date": _date,
}


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise SchemaError(f"Duplicate JSON key {ascii(key)}")
        result[key] = value
    return result


def _load(path):
    try:
        with open(path, encoding="utf-8-sig") as stream:
            data = json.load(stream, object_pairs_hook=_unique)
    except (OSError, ValueError, RecursionError) as exc:
        raise SchemaError(f"Schema: {exc}") from exc
    if (not isinstance(data, dict) or set(data) != {"columns"}
            or not isinstance(data["columns"], list) or not data["columns"]):
        raise SchemaError("Expected an object containing only a nonempty columns array")
    names = set()
    for index, spec in enumerate(data["columns"], 1):
        prefix = f"Schema column {index}"
        if not isinstance(spec, dict) or spec.keys() - {"name", "type", "required"}:
            raise SchemaError(f"{prefix}: expected an object with name, type and optional required")
        name = spec.get("name")
        if not isinstance(name, str) or not name.strip() or name in names:
            raise SchemaError(f"{prefix}: expected a unique nonblank name")
        names.add(name)
        kind = spec.get("type")
        if not isinstance(kind, str) or kind not in _CHECKS:
            raise SchemaError(f"{prefix}: type must be one of {', '.join(_CHECKS)}")
        if not isinstance(spec.get("required", False), bool):
            raise SchemaError(f"{prefix}: required must be a boolean")
    return data["columns"]


def validate(path: str | Path, schema: str | Path, *, encoding: str = "utf-8-sig",
             delimiter: str = ",") -> Iterator[Issue]:
    """Yield issues in file order. Stop on an incompatible header."""
    columns = _load(schema)
    names = [spec["name"] for spec in columns]
    header_seen = False
    for line, row in records(path, encoding, delimiter):
        if not header_seen:
            header_seen = True
            if row != names:
                for i, name in enumerate(names):
                    if i >= len(row) or row[i] != name:
                        yield Issue(line, i + 1, name, "header", "expected this header name")
                if len(row) > len(names):
                    yield Issue(line, len(names) + 1, None, "header", "unexpected extra columns")
                return
            continue
        if len(row) != len(columns):
            yield Issue(line, None, None, "width",
                        f"expected {len(columns)} fields, found {len(row)}")
        for i, spec in enumerate(columns):
            value = row[i] if i < len(row) else ""
            kind = spec["type"]
            if not value:
                if spec.get("required"):
                    yield Issue(line, i + 1, names[i], "required", "missing or empty value")
            elif not _CHECKS[kind](value):
                yield Issue(line, i + 1, names[i], "type", f"expected {kind}")
    if not header_seen:
        yield Issue(1, None, None, "header", "missing header")
