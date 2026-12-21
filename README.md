# CSV Compass

Profile a local CSV in one pass with Python 3.10 or newer. The library and CLI
use only the standard library. They make no network requests and write no
reports to disk. Use a local file path. The operating system may access a
network share or sync a cloud-backed folder independently.

## Quick start

From the project root, no installation is needed.

```sh
python -m csv_compass examples/orders.csv --format json
```

```json
{"rows": 4, "columns": 3, "empty_values": 1, "short_rows": 1, "long_rows": 1}
```

Order 2 has an empty city. Order 3 omits the total entirely. Order 4 has
an extra field. Each problem appears in a separate counter.

## Installation

To add the console command in an active virtual environment, run
`python -m pip install .` from the project root. Building requires
setuptools 77 or newer. Pip may download build tools. For an offline build
with those tools already available, use
`python -m pip install --no-index --no-build-isolation .`.

## CLI

```sh
csv-compass examples/regions.csv --delimiter ";"
csv-compass data.tsv --delimiter "\t" --encoding cp1252 --format json
csv-compass --help
```

Use `python -m csv_compass` in place of `csv-compass` from a checkout.
The default format is `text`. The default encoding is `utf-8-sig`, which
accepts UTF-8 with or without a byte order mark. The default delimiter is
a comma. Supply one character or the CLI shorthand `\t` for a tab.
Double quote, CR, LF and NUL are reserved.

Successful runs print a complete profile to stdout and exit 0, even for
uneven records. Invalid options, file errors, decoding failures and CSV
parser errors produce a diagnostic on stderr and exit 2 without a partial
report. Diagnostics can include paths or decoding details.

## Python API

```python
from dataclasses import asdict
from csv_compass import ProfileError, profile

try:
    report = profile("examples/regions.csv", delimiter=";", encoding="utf-8")
except ProfileError as error:
    print(error)
else:
    print(report.rows)
    print(asdict(report))
```

Pass a string or pathlib.Path and optional keyword arguments. For TSV use
`delimiter="\t"` (a single tab character in Python). The immutable
`Profile` has the same fields as the JSON object.

| Field | Meaning |
| --- | --- |
| rows | Data records, including uneven records, excluding the header |
| columns | Number of fields in the first nonblank record, the header |
| empty_values | Zero-length data fields, including quoted empties and extra fields |
| short_rows | Data records with fewer fields than the header |
| long_rows | Data records with more fields than the header |

Missing fields add no empty values. Spaces count as content. Blank lines
outside quoted fields are skipped. A quoted newline belongs to one record.
Empty files yield five zeros. A header alone sets only the column count.
Duplicate and empty header names count by position.

## Limits

CSV Compass assumes a header and uses Python's strict CSV reader with
double-quoted fields and doubled internal quotes. It does not infer dialects,
validate every CSV convention or detect a wrong delimiter. A wrong delimiter
can yield a plausible one-column report. Parser line numbers refer to physical
lines and may point to the end of a multiline record.

Memory depends on the largest record and input buffering. Python's
`csv.field_size_limit()` applies to each field. Extremely wide records
or long physical lines can still exhaust memory. Reports contain aggregate
counts only.

See [Contributing](CONTRIBUTING.md) for tests. Released under the [MIT license](LICENSE).
