"""Portable acceptance tests using only synthetic local examples."""
import json
import subprocess
import sys
import unittest
from unittest.mock import patch

import noema


class Portable(unittest.TestCase):
    raw = (noema.ROOT / "tools/example.noema").read_text(encoding="utf-8").rstrip("\n")

    def test_all_profiles(self):
        for profile in noema.PROFILES:
            with self.subTest(profile=profile):
                wire = self.raw.replace(noema.PROFILES[-1], profile).replace("Trial", "Δοκιμή")
                out = noema.verify(wire, profile)
                self.assertTrue(out["python_node_match"])
                self.assertFalse(out["state"]["authorization_established"])
                self.assertEqual(noema.encode(noema.canonical(out["normalized"]), profile), wire)
                self.assertEqual(out["normalized"]["records"][-1]["certainty"], "uncertain")

    def test_lifecycle(self):
        wire = self.raw + "\n(claim d sender Lab reported s certain (fact calibrated sensor deny) (evidence e))"
        wire += "\n(conflict k receiver c d)"
        self.assertEqual(noema.verify(wire)["state"]["conflict_states"]["k"], "live")
        wire += "\n(correct fix sender Lab c d (evidence e))"
        state = noema.verify(wire)["state"]
        self.assertEqual(state["conflict_states"]["k"], "historical")
        self.assertEqual(state["claim_states"], {"c": "superseded", "d": "active"})
        self.assertEqual(state["successors"], {"c": "d"})

    def test_profile_and_syntax(self):
        with self.assertRaises(ValueError):
            noema.parse(self.raw, noema.PROFILES[0])
        for raw in [self.raw.replace("evidence e", "evidence unknown"),
                    self.raw.replace("0.5", "0.6"), self.raw.replace("receiver", "sender")]:
            with self.assertRaises(ValueError):
                noema.parse(raw)
        for doc in ['{"profile":[]}', '{"profile":"a","profile":"b"}']:
            with self.assertRaises(ValueError):
                noema.encode(doc)

    def test_capabilities(self):
        cmd = [sys.executable, str(noema.ROOT / "tools/noema.py")]
        caps = json.loads(subprocess.check_output(cmd + ["capabilities"]))
        self.assertEqual(caps["profiles"], list(noema.PROFILES))
        self.assertEqual(caps["toolkit"], noema.VERSION)
        for option in ("--prof", "--pro"):
            failure = subprocess.run(cmd + [option, noema.PROFILES[-1], "demo"], capture_output=True)
            self.assertEqual((failure.returncode, failure.stdout), (2, b""))

    def test_peer_failures(self):
        with patch("shutil.which", return_value=None), self.assertRaises(RuntimeError):
            noema.verify(self.raw)
        with patch("shutil.which", return_value="node"), patch("subprocess.check_output") as version:
            for data in (b"v20.0.0", b"unavailable"):
                version.return_value = data
                with self.assertRaises(RuntimeError):
                    noema.verify(self.raw)
            version.return_value = b"v22.1.0"
            with patch("subprocess.run") as peer:
                peer.return_value.returncode = 0
                for data in (b'{}', b'bad json', b'{"a":1,"a":2}'):
                    peer.return_value.stdout = data
                    with self.assertRaises(RuntimeError):
                        noema.verify(self.raw)
                peer.side_effect = subprocess.TimeoutExpired("node", 15)
                with self.assertRaises(RuntimeError):
                    noema.verify(self.raw)


if __name__ == "__main__":
    unittest.main()
