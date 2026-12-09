import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class CommandLineTests(unittest.TestCase):
    def run_file(self, contents):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "sample.noema"
            source.write_text(contents, encoding="utf-8")
            package_root = Path(__file__).parents[1] / "src"
            env = {**os.environ, "PYTHONPATH": str(package_root)}
            return subprocess.run(
                [sys.executable, "-m", "noema", str(source)],
                text=True,
                capture_output=True,
                env=env,
                check=False,
            )

    def test_runs_source_file(self):
        result = self.run_file("let answer = 6 * 7\nprint answer\n")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "42\n")
        self.assertEqual(result.stderr, "")

    def test_reports_language_errors(self):
        result = self.run_file("print missing\n")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn("Unknown name: missing", result.stderr)


    def test_reports_malformed_string_without_python_traceback(self):
        result = self.run_file(r'print "\x"' + "\n")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn("Invalid string literal", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
