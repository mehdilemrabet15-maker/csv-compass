"""Local, single-pass CSV profiling."""

import csv
from dataclasses import dataclass
from pathlib import Path


class ProfileError(ValueError):
    """Invalid input or an unreadable CSV file."""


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
    if (not isinstance(delimiter, str) or len(delimiter) != 1
            or delimiter in '\r\n"\0'):
        raise ProfileError("Expected one delimiter character other than CR, LF, NUL or double quote")
    rows = columns = empty = short = long = 0
    try:
        with open(path, encoding=encoding, newline="") as stream:
            reader = csv.reader(stream, delimiter=delimiter, strict=True)
            try:
                for record in reader:
                    if not record:
                        continue
                    if not columns:
                        columns = len(record)
                        continue
                    rows += 1
                    empty += record.count("")
                    if len(record) < columns:
                        short += 1
                    elif len(record) > columns:
                        long += 1
            except csv.Error as exc:
                raise ProfileError(f"CSV near physical line {reader.line_num}: {exc}") from exc
    except (UnicodeError, LookupError) as exc:
        raise ProfileError(f"Cannot decode using {encoding}: {exc}") from exc
    except OSError as exc:
        raise ProfileError(str(exc)) from exc
    return Profile(rows, columns, empty, short, long)

