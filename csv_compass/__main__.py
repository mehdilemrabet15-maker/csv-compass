"""Command-line interface for CSV Compass."""

import argparse
import json
from dataclasses import asdict

from . import profile, validate


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Profile or validate a local CSV with a header.")
    parser.add_argument("--schema", help="validate against a JSON schema instead of profiling")
    parser.add_argument("path", help="CSV file")
    parser.add_argument("--encoding", default="utf-8-sig", help="default: utf-8-sig")
    parser.add_argument("--delimiter", default=",", help=r"one character or \t (default: comma)")
    parser.add_argument("--format", choices=("text", "json"), default="text",
                        help="validation JSON emits one object per issue and a summary")
    args = parser.parse_args(argv)
    delimiter = "\t" if args.delimiter == r"\t" else args.delimiter
    try:
        if args.schema is not None:
            count = 0
            for issue in validate(args.path, args.schema, encoding=args.encoding,
                                  delimiter=delimiter):
                count += 1
                if args.format == "json":
                    print(json.dumps(asdict(issue)))
                else:
                    location = f"line {issue.line}"
                    if issue.column is not None:
                        location += f", column {issue.column} ({ascii(issue.name)})"
                    print(f"{location}: {issue.code}: {issue.message}")
            print(json.dumps({"errors": count}) if args.format == "json" else f"Errors: {count}")
            return int(count > 0)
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
