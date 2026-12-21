# Contributing to CSV Compass

Use Python 3.10 or newer. From the root of the checkout, run

```sh
python -m unittest discover -s tests -v
python -m csv_compass examples/orders.csv --format json
```

Use small synthetic examples in issues and tests. Keep private data, real
file paths and sensitive diagnostics out of submissions.

For a bug fix, add a regression test that demonstrates the failure. Keep
runtime code standard-library only, preserve single-pass processing and
avoid network access. Update the README for changes to counting rules,
JSON keys, CLI flags or exit codes.

Describe the behavior change in your pull request and list the Python
versions and test commands you ran.
