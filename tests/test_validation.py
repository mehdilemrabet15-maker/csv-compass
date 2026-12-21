import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from csv_compass import ProfileError, SchemaError, validate

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
SCHEMA = EXAMPLES / "shipments.schema.json"
HEADER = "shipment_id,dispatch_date,packages,weight_kg,insured\n"


class ValidationTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "input.csv"
        self.schema = self.path.with_suffix(".json")

    def issues(self, data):
        self.path.write_text(data, encoding="utf-8", newline="")
        return [(i.line, i.column, i.code) for i in validate(self.path, SCHEMA)]

    def test_examples(self):
        self.assertEqual(list(validate(EXAMPLES / "shipments.csv", SCHEMA)), [])
        self.assertEqual(self.issues((EXAMPLES / "shipments-invalid.csv").read_text()),
                         [(2, 2, "type"), (3, 3, "required"), (3, 5, "type"),
                          (4, None, "width"), (4, 5, "required")])

    def test_header(self):
        self.assertEqual(self.issues(""), [(1, None, "header")])
        self.assertEqual(self.issues(HEADER), [])
        self.assertEqual(self.issues("\n" + HEADER.replace("packages", "insured") + "bad\n"),
                         [(2, 3, "header")])
        self.assertEqual(self.issues(HEADER.replace(",insured", "")), [(1, 5, "header")])
        self.assertEqual(self.issues(HEADER.rstrip() + ",extra"), [(1, 6, "header")])

    def test_physical_lines(self):
        data = '\ufeff' + HEADER + '\n"ABC\nDEF",20240229,1.0,NaN,TRUE\n\n' + ",2024-02-29,-1,+1.2e-3,false,X"
        self.assertEqual(self.issues(data), [(3, 2, "type"), (3, 3, "type"),
                                            (3, 4, "type"), (3, 5, "type"),
                                            (6, None, "width"), (6, 1, "required")])

    def test_encoding_and_separator(self):
        data = HEADER + "é,2020-01-01,1,,true"
        self.path.write_bytes(data.replace(",", ";").encode("latin1"))
        self.assertEqual(list(validate(self.path, SCHEMA, delimiter=";", encoding="latin1")), [])
        with self.assertRaises(ProfileError):
            list(validate(self.path, SCHEMA))

    def test_invalid_schemas(self):
        self.path.touch()
        with self.assertRaises(SchemaError):
            list(validate(self.path, self.schema))
        col = {"name": "x", "type": "integer"}
        for bad in (None, {}, [], {"columns": []}, {"columns": [col, col]},
                    {"columns": [col], "typo": 1}, {"columns": [None]},
                    *({"columns": [dict(col, **change)]} for change in
                      [{"name": " "}, {"type": []}, {"type": "int"},
                       {"required": 1}, {"require": True}])):
            with self.subTest(bad=bad), self.assertRaises(SchemaError):
                self.schema.write_text(json.dumps(bad))
                list(validate(self.path, self.schema))
        for raw in (b"{", b'{"columns":[],"columns":[]}', b"\xff"):
            self.schema.write_bytes(raw)
            with self.assertRaises(SchemaError):
                list(validate(self.path, self.schema))

    def test_lazy_errors(self):
        self.path.write_text(HEADER + 'x,2023-02-29,2,,true\n"unfinished')
        issues = validate(self.path, SCHEMA)
        self.assertEqual(next(issues).name, "dispatch_date")
        with self.assertRaises(ProfileError):
            next(issues)

    def cli(self, path, *args):
        return subprocess.run([sys.executable, "-m", "csv_compass", str(path),
                               "--schema", str(SCHEMA), *args], capture_output=True, text=True)

    def test_cli(self):
        result = self.cli(EXAMPLES / "shipments.csv")
        self.assertEqual((result.returncode, result.stdout.strip()), (0, "Errors: 0"))
        result = self.cli(EXAMPLES / "shipments-invalid.csv", "--format", "json")
        self.assertEqual(result.returncode, 1)
        items = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual(items[-1], {"errors": 5})
        self.assertEqual(len(items), 6)
        self.assertEqual(items[0]["name"], "dispatch_date")
        self.assertNotIn("SHP-", result.stdout)

    def test_cli_incomplete(self):
        self.path.write_text(HEADER + 'x,2023-02-29,2,,true\n"unfinished')
        result = self.cli(self.path)
        self.assertEqual(result.returncode, 2)
        self.assertIn("line 2, column 2", result.stdout)
        self.assertNotIn("Errors:", result.stdout)
        self.assertIn("physical line 3", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
