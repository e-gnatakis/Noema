"""Run with python tools/test_toolkit.py from a checkout or unpacked kit."""
import json
import subprocess
import sys
import unittest

import noema as kit
import local_acceptance as gate

PEER = """
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
const codec = await import(pathToFileURL(process.argv[2]));
const rows = JSON.parse(fs.readFileSync(0,'utf8'));
console.log(JSON.stringify(rows.map(raw => {
  try { return codec.decodeAndInspect(raw); }
  catch { return null; }
})));
"""


def cli(*args, data=b""):
    return subprocess.run([sys.executable, str(kit.ROOT / "tools/noema.py"), *args],
                          input=data, capture_output=True, timeout=30)


class Toolkit(unittest.TestCase):
    def test_vectors(self):
        plan, files = gate.fixture_set(kit.ROOT)
        counts = [0, 0]
        for profile in plan["native_profiles"]:
            rows = files[profile["vectors"]]["cases"]
            refs = files[profile.get("reference", profile["vectors"])]["cases"]
            reference = {row["name"]: row for row in refs}
            py, js = kit.codec(profile["profile"])
            peer = json.loads(subprocess.check_output(
                ["node", "--input-type=module", "-e", PEER, "test-peer", str(js)],
                input=kit.canonical([r["transcript"] for r in rows]), timeout=30))
            for row, actual in zip(rows, peer, strict=True):
                with self.subTest(profile=profile["profile"], case=row["name"]):
                    raw = row["transcript"]
                    ref = reference[row["name"]]
                    self.assertEqual(row["valid"], ref["valid"])
                    if not ref["valid"]:
                        self.assertIsNone(actual)
                        with self.assertRaises(ValueError):
                            py.decode_transcript(raw)
                        with self.assertRaises(ValueError):
                            kit.parse(raw, profile["profile"])
                        counts[0] += 1
                    else:
                        expected = {key: ref[key] for key in ("normalized", "state")}
                        self.assertEqual(kit.canonical(actual), kit.canonical(expected))
                        self.assertEqual(kit.canonical(kit.parse(raw, profile["profile"])[0]), kit.canonical(expected))
                        self.assertEqual(kit.encode(kit.canonical(ref["normalized"])), raw)
                        counts[1] += 1
        self.assertEqual(counts, [178, 73])

    def test_commands(self):
        demo = cli("demo")
        self.assertEqual(demo.returncode, 0, demo.stderr)
        result = json.loads(demo.stdout)
        self.assertTrue(result["python_node_match"])
        self.assertFalse(result["state"]["authorization_established"])
        wire = cli("encode", data=kit.canonical(result["normalized"])).stdout
        self.assertEqual(cli("verify", data=wire).stdout, demo.stdout)
        for command, key in [("decode", "normalized"), ("inspect", "state")]:
            self.assertEqual(json.loads(cli(command, data=wire+b"\n").stdout), result[key])

    def test_refusals(self):
        raw = (kit.ROOT / "tools/example.noema").read_bytes()
        for data in [raw+b"\n", b"\xff", raw.replace(b"/0.5", b"/9.9"),
                     b"x" * (kit.MAX_WIRE + 2), raw.replace(b"evidence e", b"evidence missing")]:
            proc = cli("verify", data=data)
            self.assertEqual((proc.returncode, proc.stdout), (2, b""))
        self.assertEqual(cli("decode", "--profile", "NOEMA-DISCOURSE/0.3", data=raw).returncode, 2)
        doc = cli("decode", data=raw).stdout
        for data in [b'{"profile":null,' + doc[1:], b'[]', b'{}']:
            self.assertEqual(cli("encode", data=data).returncode, 2)


if __name__ == "__main__":
    unittest.main()
