"""Exercise the wheel's console script, not the package in the checkout."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"


class InstalledCLITests(unittest.TestCase):
    def test_examples(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        work = Path(folder.name).resolve()
        self.assertFalse(work.is_relative_to(ROOT), "Choose a temp directory outside the checkout")
        env = os.environ.copy()
        env.pop("PYTHONPATH", None)
        env.pop("PYTHONHOME", None)
        env["PYTHONIOENCODING"] = "utf-8"

        def run(*args, **kwargs):
            return subprocess.run(args, cwd=work, env=env, **kwargs)

        run(sys.executable, "-m", "pip", "wheel", "--no-index", "--no-build-isolation",
            "--no-deps", "--wheel-dir", work, ROOT, check=True)
        wheel, = work.glob("csv_compass-*.whl")
        run(sys.executable, "-m", "venv", work / "venv", check=True)
        if os.name == "nt":
            python = work / "venv" / "Scripts" / "python.exe"
            command = python.with_name("csv-compass.exe")
        else:
            python = work / "venv" / "bin" / "python"
            command = python.with_name("csv-compass")
        run(python, "-m", "pip", "install", "--no-index", "--no-deps", wheel, check=True)

        def cli(status, filename, *options):
            result = run(command, EXAMPLES / filename, *options, capture_output=True, encoding="utf-8")
            self.assertEqual(result.returncode, status, result.stderr)
            self.assertEqual(result.stderr, "")
            return result.stdout

        profile = cli(0, "orders.csv", "--format", "json")
        self.assertEqual(json.loads(profile), dict(rows=4, columns=3, empty_values=1,
                                                  short_rows=1, long_rows=1))
        schema = EXAMPLES / "shipments.schema.json"
        self.assertEqual(cli(0, "shipments.csv", "--schema", schema).strip(), "Errors: 0")
        output = cli(1, "shipments-invalid.csv", "--schema", schema, "--format", "json")
        self.assertNotIn("SHP-", output)
        *issues, summary = [json.loads(line) for line in output.splitlines()]
        self.assertEqual(summary, {"errors": 5})
        self.assertEqual([(i["line"], i["column"], i["code"]) for i in issues],
                         [(2, 2, "type"), (3, 3, "required"), (3, 5, "type"),
                          (4, None, "width"), (4, 5, "required")])


if __name__ == "__main__":
    unittest.main()
