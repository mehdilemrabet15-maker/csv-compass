"""Shared streaming reader with physical record positions."""

import csv


class ProfileError(ValueError):
    """Invalid input or an unreadable CSV file."""


def records(path, encoding, delimiter):
    if (not isinstance(delimiter, str) or len(delimiter) != 1
            or delimiter in '\r\n"\0'):
        raise ProfileError("Expected one delimiter character other than CR, LF, NUL or double quote")
    try:
        with open(path, encoding=encoding, newline="") as stream:
            reader = csv.reader(stream, delimiter=delimiter, strict=True)
            try:
                while True:
                    start = reader.line_num + 1
                    row = next(reader, None)
                    if row is None:
                        return
                    if row:
                        yield start, row
            except csv.Error as exc:
                raise ProfileError(f"CSV near physical line {reader.line_num}: {exc}") from exc
    except (UnicodeError, LookupError) as exc:
        raise ProfileError(f"Cannot decode using {encoding}: {exc}") from exc
    except (OSError, ValueError) as exc:
        if isinstance(exc, ProfileError):
            raise
        raise ProfileError(str(exc)) from exc
