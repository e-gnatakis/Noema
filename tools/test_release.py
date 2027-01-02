"""Release boundaries, drift refusal and reproducibility from clean extraction."""
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

import build_toolkit as builder
import noema


class Release(unittest.TestCase):
    def test_scope(self):
        manifest = (builder.ROOT / builder.MANIFEST).read_bytes()
        self.assertIn(hashlib.sha256(manifest).hexdigest(),
                      (builder.ROOT / "LICENSING.md").read_text(encoding="utf-8"))
        release = json.loads(manifest)
        self.assertEqual(release["version"], noema.VERSION)
        files = set(release["sha256"])
        self.assertEqual(len(files), 20)
        self.assertFalse(any(f.endswith((".json", ".jsonl", ".csv")) for f in files))
        self.assertTrue({"LICENSES/Apache-2.0.txt", "LICENSES/CC-BY-4.0.txt",
                         "tools/TOOLKIT-LICENSE.md"} <= files)

    def test_extracted(self):
        payload = builder.bundle()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve() / "NOEMA"
            with ZipFile(io.BytesIO(payload)) as archive:
                self.assertEqual(len(set(archive.namelist())), 23)
                archive.extractall(tmp)
            self.assertEqual(builder.bundle(root), payload)
            subprocess.run([sys.executable, "tools/test_portable.py"], cwd=root,
                           check=True, timeout=90)
            (root / "tools/example.noema").write_bytes(b"modified")
            with self.assertRaises(ValueError):
                builder.bundle(root)


if __name__ == "__main__":
    unittest.main()
