"""Local, single-pass CSV profiling."""

from dataclasses import dataclass
from pathlib import Path

from .reader import ProfileError, records
from .validation import Issue, SchemaError, validate

__all__ = ["Profile", "ProfileError", "profile", "Issue", "SchemaError", "validate"]


@dataclass(frozen=True)
class Profile:
    rows: int
    columns: int
    empty_values: int
    short_rows: int
    long_rows: int


def profile(path: str | Path, *, encoding: str = "utf-8-sig",
            delimiter: str = ",") -> Profile:
    """Count data records against the width of the first nonblank record."""
    rows = columns = empty = short = long = 0
    for _, record in records(path, encoding, delimiter):
        if not columns:
            columns = len(record)
            continue
        rows += 1
        empty += record.count("")
        if len(record) < columns:
            short += 1
        elif len(record) > columns:
            long += 1
    return Profile(rows, columns, empty, short, long)

