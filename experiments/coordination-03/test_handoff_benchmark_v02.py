import importlib
import sys
import unittest

class HandoffV02Tests(unittest.TestCase):
    def setUp(self):
        import handoff_benchmark_v02 as v
        self.v=v

    def test_setup_explicit_and_unseen_cases(self):
        for fmt in self.v.FORMATS:
            p=self.v.prompt("scope",fmt,1)
            self.assertIn("git-sha1",p)
            self.assertIn("sha256",p)
            self.assertIn("Do not repeat the hello",p)
            self.assertNotIn("B1",p)
        self.assertNotIn("build",self.v.CASES)
        self.assertEqual(len(self.v.make_manifest()["packets"]),18)

    def test_roundtrip(self):
        for c in self.v.CASES:
            for f in self.v.FORMATS:
                for t in (1,2):
                    raw=self.v.render(self.v.expected(c,t),f)
                    self.assertTrue(self.v.score(c,f,t,raw)["exact"],(c,f,t))

    def test_legacy_manifest_unchanged(self):
        import handoff_benchmark as old
        import json
        from pathlib import Path
        expected=json.loads((Path(old.__file__).parent/"heldout"/"manifest.json").read_text())
        self.assertEqual(old.make_manifest(),expected)
        self.assertEqual(set(old.CASES),{"build","scope","ambiguity"})
