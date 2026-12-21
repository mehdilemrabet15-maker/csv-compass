# Changelog

## 1.0.0 (unreleased)

Proposed tag `v1.0.0`. Requires Python 3.10 or newer.

- Validate CSV files with an ordered JSON column schema using `--schema`
  or the Python `validate` iterator.
- Check header names, row widths, required values and five field types.
  Stream diagnostics in text or JSON Lines with physical record positions.
- Distinguish failed validation (exit 1) from input and schema errors (exit 2).

Existing profiling commands and the five profile fields remain unchanged.
Validation is opt-in. Scripts consuming profile JSON can continue to parse
a single JSON object when the schema option is absent.
