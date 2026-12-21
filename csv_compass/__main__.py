"""Command-line interface for CSV Compass."""

import argparse
import json
from dataclasses import asdict

from . import profile


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Profile a local CSV with a header.")
    parser.add_argument("path", help="CSV file")
    parser.add_argument("--encoding", default="utf-8-sig", help="default: utf-8-sig")
    parser.add_argument("--delimiter", default=",", help=r"one character or \t (default: comma)")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)
    delimiter = "\t" if args.delimiter == r"\t" else args.delimiter
    try:
        result = profile(args.path, encoding=args.encoding, delimiter=delimiter)
    except ValueError as exc:
        parser.error(str(exc))
    fields = asdict(result)
    if args.format == "json":
        print(json.dumps(fields))
    else:
        for key, value in fields.items():
            print(f"{key.replace('_', ' ').capitalize()}: {value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
