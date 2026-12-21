# Contributing to CSV Compass

Use Python 3.10 or newer. From the root of the checkout, run

```sh
python -m unittest discover -s tests -v
python -m csv_compass examples/orders.csv --format json
python -m csv_compass examples/shipments.csv --schema examples/shipments.schema.json
python -m csv_compass examples/shipments-invalid.csv --schema examples/shipments.schema.json --format json
```

Expect four profiled records, then zero validation errors. The final command
should return 1 with five issue objects and a summary. When reporting a
problem, include the smallest synthetic CSV and schema that reproduce it,
the exact options, expected output and actual exit status. Preserve quoting,
blank lines and line endings when they affect the result.

## Reviewing changes

- Keep physical record tracking in `reader.py` shared by both modes.
- Test schema changes through the iterator and CLI, including malformed
  input, missing fields and errors after a multiline record.
- Check that diagnostics omit cell contents and that large inputs can
  be consumed without building lists of records or issues.
- Treat issue codes, JSON fields, counting rules and exit statuses as public
  interfaces. Document any compatibility impact in the changelog.

## Before tagging

Match the version in `pyproject.toml` to the changelog and proposed
`vMAJOR.MINOR.PATCH` tag. Review the diff for private files. Verify the
Windows and Linux test matrix on Python 3.10–3.14. In an isolated environment
with build tools available, verify the wheel and source distribution and
repeat the examples with the installed `csv-compass` command outside the
checkout. Record any unchecked steps in the release review.

Use small synthetic examples in issues and tests. Keep private data, real
file paths and sensitive diagnostics out of submissions.

For a bug fix, add a regression test that demonstrates the failure. Keep
runtime code standard-library only, preserve single-pass processing and
avoid network access. Update the README for changes to counting rules,
JSON keys, CLI flags or exit codes.

Describe the behavior change in your pull request and list the Python
versions and test commands you ran.
