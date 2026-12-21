import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from csv_compass import Profile, ProfileError, profile


class ProfileTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "input.csv"

    def read(self, data, **options):
        self.path.write_bytes(data)
        return profile(self.path, **options)

    def test_empty(self):
        for data in (b"", b"\n\r\n", b"\xef\xbb\xbf"):
            self.assertEqual(self.read(data), Profile(0, 0, 0, 0, 0))

    def test_header_only(self):
        self.assertEqual(self.read(b"\na,a,\n"), Profile(0, 3, 0, 0, 0))

    def test_lengths_and_empty_fields(self):
        data = b'a,b\n1\n2,,\n"", \n\n'
        self.assertEqual(self.read(data), Profile(3, 2, 3, 1, 1))

    def test_multiline(self):
        data = b'\xef\xbb\xbf"a",b\r\n"one,\r\ntwo","a""b"\r\n'
        self.assertEqual(self.read(data), Profile(1, 2, 0, 0, 0))

    def test_encoding(self):
        data = b"a;b\n\xe9;"
        with self.assertRaises(ProfileError):
            self.read(data)
        self.assertEqual(self.read(data, encoding="latin1", delimiter=";"),
                         Profile(1, 2, 1, 0, 0))

    def test_errors(self):
        with self.assertRaises(ProfileError):
            profile(self.path)
        with self.assertRaisesRegex(ProfileError, "physical line 2"):
            self.read(b'a,b\n"unfinished')
        with self.assertRaises(ProfileError):
            self.read(b"a", encoding="unknown-codec")
        for delimiter in ("", "ab", "\n", '"', "\0"):
            with self.assertRaises(ProfileError):
                self.read(b"a", delimiter=delimiter)

    def test_many_records(self):
        with self.path.open("w") as output:
            output.write("a,b\n")
            for _ in range(100000):
                output.write("1,\n")
        self.assertEqual(profile(self.path), Profile(100000, 2, 100000, 0, 0))

    def cli(self, *args):
        return subprocess.run([sys.executable, "-m", "csv_compass", str(self.path), *args],
                              capture_output=True, text=True)

    def test_cli(self):
        self.path.write_bytes(b"a\tb\n\xe9\t")
        args = ("--delimiter", r"\t", "--encoding", "latin1")
        result = self.cli(*args, "--format", "json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), dict(rows=1, columns=2,
                         empty_values=1, short_rows=0, long_rows=0))
        self.assertIn("Empty values: 1", self.cli(*args).stdout)

    def test_cli_failure(self):
        result = self.cli()
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("error:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
