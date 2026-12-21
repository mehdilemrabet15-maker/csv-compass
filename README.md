# CSV Compass

Profile or validate a local CSV in one pass with Python 3.10 or newer. The library and CLI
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

Without `--schema`, successful runs print a complete profile to stdout and exit 0, even for
uneven records. Invalid options, file errors, decoding failures and CSV
parser errors produce a diagnostic on stderr and exit 2 without a partial
report. Diagnostics can include paths or decoding details.

## Validate a shipment export

Use an explicit schema to check an export before importing it. Run both
commands from the checkout. The second example intentionally exits with 1.

```sh
python -m csv_compass examples/shipments.csv --schema examples/shipments.schema.json
python -m csv_compass examples/shipments-invalid.csv --schema examples/shipments.schema.json --format json
```

The [sample schema](examples/shipments.schema.json) uses CSV Compass's own
UTF-8 JSON format. For a two-column file with header `item,quantity`, save
the following as `inventory.schema.json`.

```json
{
  "columns": [
    {"name": "item", "type": "string", "required": true},
    {"name": "quantity", "type": "integer"}
  ]
}
```

The ordered array must contain at least one column. Give each column a
unique nonblank name and a type. Unknown properties and duplicate keys
are errors. Every header name must match exactly, including case, whitespace
and order. An incompatible header stops validation before any data checks.
A blank file fails at line 1. A matching header alone passes.

All fields must be present. A short or long row produces a `width` issue.
Expected positions are still checked, so a missing required field also
produces a `required` issue. The boolean flag `required` defaults to false
and controls whether an empty value is allowed. Spaces are preserved.

| Type | Accepted nonempty input |
| --- | --- |
| string | Any text, including whitespace |
| integer | ASCII digits with optional leading sign, including leading zeros |
| number | Signed or unsigned integer with optional decimal fraction and optional exponent, e.g. `-1.25e+3`. No NaN, infinity or thousands separators |
| boolean | Exactly `true` or `false` |
| date | Valid calendar date in `YYYY-MM-DD`, years 0001–9999 |

### Automation and diagnostics

Validation replaces the profile for that invocation. Encoding and delimiter
options apply to the CSV only. Text output lists each issue, then a total.
JSON validation output is **JSON Lines**. Parse each stdout line separately.
For example, the first issue in the invalid shipment file is

```json
{"line": 2, "column": 2, "name": "dispatch_date", "code": "type", "message": "expected date"}
```

Line numbers count physical lines from 1, including blank lines, and point
to the beginning of a record. Columns start at 1. Row-level issues use
null for column and name. Names come from the schema. Diagnostics omit
cell contents. Branch on `code` (header, width, required, type) and exit status.

| Validation exit | Meaning |
| --- | --- |
| 0 | Passed. Last JSON line is `{"errors": 0}` |
| 1 | Failed validation. Last line counts issues, possibly several per row |
| 2 | Usage, schema, I/O, decoding or parsing failure. Check stderr and discard any partial output. No final summary |

The invalid example produces five issues on three rows. Use a fresh output
file for reports and keep it separate from both input files.

## Python API

Iterate to completion to check the entire file. Opening files and checking
the schema happen during iteration. Catch errors around the loop.

```python
from csv_compass import ProfileError, SchemaError, validate

try:
    for issue in validate("examples/shipments-invalid.csv", "examples/shipments.schema.json"):
        print(issue.line, issue.column, issue.name, issue.code, issue.message)
except (SchemaError, ProfileError) as exc:
    raise SystemExit(str(exc))
```

`validate` yields immutable `Issue` objects. It accepts the same encoding
and delimiter keywords as `profile`. To collect aggregate counts separately,
run the profiler in a second pass.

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
or long physical lines can still exhaust memory. Validation keeps the schema
in memory and streams issues. Numeric checks validate syntax only. There
are no range, uniqueness, cross-row or general JSON Schema checks.

See [Contributing](CONTRIBUTING.md) for tests and the [changelog](CHANGELOG.md)
for release notes. Licensed under the [MIT license](LICENSE).
