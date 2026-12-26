"""Actual bytes-only subprocess adapter checks using public synthetic data."""
import base64
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest import mock

import local_artifact_sidecar as sidecar
import sidecar_stdin as adapter

HERE = Path(__file__).resolve().parent
CLI = [sys.executable, "-B", str(HERE / "sidecar_stdin.py")]
PIN = "5d1c8d8da54e87b8c0a4b792fdfaf58c688b6e8d37cdf605403fd000211d05da"
EXAMPLE = HERE / "synthetic-stdin-envelope.json"


def encoded(raw):
    return base64.b64encode(raw).decode("ascii")


def wire(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode()


class StdinTests(unittest.TestCase):
    def setUp(self):
        self.raw = EXAMPLE.read_bytes()
        self.obj = json.loads(self.raw)
        self.manifest = (HERE / "synthetic-manifest.json").read_bytes()
        self.assertEqual(hashlib.sha256(self.manifest).hexdigest(), PIN)

    def cli(self, raw, pin=PIN, extra=()):
        args = CLI + ([] if pin is None else ["--expected-manifest-sha256", pin]) + list(extra)
        return subprocess.run(args, input=raw, capture_output=True, timeout=30,
                              cwd=Path(sys.executable).resolve().parent)

    def malformed(self, raw, pin=PIN, extra=()):
        proc = self.cli(raw,pin,extra)
        self.assertEqual(proc.returncode,2)
        self.assertEqual(proc.stdout,b"")
        self.assertEqual(proc.stderr,b"Invalid local artifact stdin input\n")

    def test_external_cwd_exact_same_api_receipt(self):
        manifest, supplied = adapter.decode_envelope(self.raw,PIN)
        self.assertEqual(manifest,self.manifest)
        expected = sidecar.check_artifacts(manifest,PIN,supplied)
        proc = self.cli(self.raw)
        self.assertEqual(proc.returncode,0,proc.stderr)
        self.assertEqual(proc.stderr,b"")
        self.assertEqual(json.loads(proc.stdout),expected)
        self.assertEqual(expected["status"],"MATCH")
        self.assertEqual(expected["matched_artifact_count"],4)
        self.assertEqual(proc.stdout,wire(expected)+b"\n")

    def test_semantic_refuse_not_malformed(self):
        for transform in ("mutation","missing","extra"):
            obj = copy.deepcopy(self.obj)
            if transform == "mutation":
                value = base64.b64decode(obj["supplied"][0]["raw_base64"])
                obj["supplied"][0]["raw_base64"] = encoded(bytes([value[0]^1])+value[1:])
            elif transform == "missing":
                obj["supplied"].pop()
            else:
                obj["supplied"].append({**obj["supplied"][0],"role":"extra"})
            manifest,provided = adapter.decode_envelope(wire(obj),PIN)
            expected = sidecar.check_artifacts(manifest,PIN,provided)
            proc = self.cli(wire(obj))
            self.assertEqual(proc.returncode,2)
            self.assertEqual(proc.stderr,b"")
            self.assertEqual(json.loads(proc.stdout),expected)
            self.assertEqual(expected["status"],"REFUSE")
            self.assertEqual(expected["matched_artifact_count"],0)

    def test_binary_and_empty_opaque_byte_bodies(self):
        bodies = [b"\xff\x00\x80\n",b""]
        items = [{"kind":"local-artifact","role":"r"+str(i),"content_id":{
                  "algorithm":"sha256","digest":sidecar.digest(body),"size_bytes":len(body)}}
                 for i,body in enumerate(bodies)]
        manifest = wire({"profile":sidecar.PROFILE,"task_id":"opaque-test","artifacts":items})+b"\n"
        pin = sidecar.digest(manifest)
        envelope = {"manifest_base64":encoded(manifest),"supplied":[
                    {"role":a["role"],"content_id":a["content_id"],"raw_base64":encoded(body)}
                    for a,body in zip(items,bodies)]}
        decoded, provided = adapter.decode_envelope(wire(envelope),pin)
        self.assertEqual(decoded,manifest)
        self.assertEqual([a["raw_bytes"] for a in provided],bodies)
        proc = self.cli(wire(envelope),pin)
        self.assertEqual(proc.returncode,0,proc.stderr)
        self.assertEqual(json.loads(proc.stdout),sidecar.check_artifacts(manifest,pin,provided))

    def test_malformed_pin_and_untrusted_fields_no_receipt(self):
        self.malformed(self.raw,None)
        self.malformed(self.raw,"0"*64)
        self.malformed(self.raw,PIN.upper())
        self.malformed(self.raw,PIN,("--expected-manifest-sha256",PIN))
        self.malformed(self.raw,PIN,("--source","untrusted/path"))
        obj = copy.deepcopy(self.obj)
        obj["expected_manifest_sha256"] = PIN
        self.malformed(wire(obj))
        obj = copy.deepcopy(self.obj)
        obj["supplied"][0]["path"] = "/untrusted/path"
        self.malformed(wire(obj))
        obj = copy.deepcopy(self.obj)
        obj["supplied"].append(copy.deepcopy(obj["supplied"][0]))
        self.malformed(wire(obj))

    def test_strict_json_and_canonical_base64(self):
        for raw in (b"\xff",b"{",b'{"manifest_base64":null,'+self.raw[1:],
                    self.raw.replace(b'"size_bytes":17',b'"size_bytes":17,"size_bytes":17',1),
                    self.raw.replace(b'"size_bytes":17',b'"size_bytes":17.0',1),
                    self.raw.replace(b'"size_bytes":17',b'"size_bytes":NaN',1)):
            self.assertNotEqual(raw,self.raw)
            self.malformed(raw)
        for value in ("AB==","A===","YQ==\n","__==",True):
            obj = copy.deepcopy(self.obj)
            obj["supplied"][0]["raw_base64"] = value
            self.malformed(wire(obj))

    def test_predecode_limits_without_base64_allocation(self):
        obj = copy.deepcopy(self.obj)
        obj["manifest_base64"] = "A"*(adapter.encoded_limit(sidecar.MAX_MANIFEST_BYTES)+4)
        with mock.patch.object(adapter.base64,"b64decode",side_effect=AssertionError("decoded before bounds")):
            with self.assertRaises(ValueError):
                adapter.decode_envelope(wire(obj),PIN)
        obj = copy.deepcopy(self.obj)
        obj["supplied"][0]["raw_base64"] = "A"*(adapter.encoded_limit(sidecar.MAX_ARTIFACT_BYTES)+4)
        with mock.patch.object(adapter.base64,"b64decode",side_effect=AssertionError("decoded before bounds")):
            with self.assertRaises(ValueError):
                adapter.decode_envelope(wire(obj),PIN)
        # Each encoded entry is individually within the limit. The decoded
        # aggregate is 8 MiB + 16, yet the JSON itself is within stdin limit.
        individual = 524289
        obj = {"manifest_base64":self.obj["manifest_base64"],"supplied":[
               {"role":"r"+str(i),"content_id":{"algorithm":"sha256","digest":"0"*64,
                 "size_bytes":individual},"raw_base64":"A"*adapter.encoded_limit(individual)}
               for i in range(sidecar.MAX_ARTIFACTS)]}
        large = wire(obj)
        self.assertLessEqual(len(large),adapter.MAX_INPUT_BYTES)
        with mock.patch.object(adapter.base64,"b64decode",side_effect=AssertionError("decoded before bounds")):
            with self.assertRaisesRegex(ValueError,"supplied total byte limit"):
                adapter.decode_envelope(large,PIN)
        with self.assertRaisesRegex(ValueError,"stdin byte limit"):
            adapter.decode_envelope(b" "*(adapter.MAX_INPUT_BYTES+1),PIN)
        with self.assertRaises(ValueError):
            adapter.decode_envelope(b"["*5+b"]"*5,PIN)
        with self.assertRaises(ValueError):
            adapter.decode_envelope(b"["+b"0,"*513+b"0]",PIN)

    def test_additive_discovery_original_route_unchanged(self):
        folder = HERE.parent / "agent-gate-selection-01"
        routes = json.loads((folder/"routes.json").read_bytes())
        route = next(x for x in routes["routes"] if x["task_kind"]=="local_artifact_bytes")
        self.assertIsNone(route["cli"])
        self.assertFalse(hasattr(sidecar,"main"))
        registry = json.loads((folder/"stdio-adapters.json").read_bytes())
        self.assertEqual(registry["profile"],"NOEMA-AGENT-GATE-STDIN-ADAPTERS/0.1")
        self.assertEqual(len(registry["adapters"]),1)
        entry = registry["adapters"][0]
        self.assertEqual(entry["task_kind"],route["task_kind"])
        self.assertEqual(entry["script"],"experiments/local-artifact-sidecar-01/sidecar_stdin.py")
        self.assertEqual(entry["trusted_argument"],"--expected-manifest-sha256")
        self.assertEqual(entry["example"]["expected_manifest_sha256"],PIN)
        self.assertEqual(entry["result"]["format"],sidecar.RESULT)
        self.assertEqual(entry["result"]["statuses"]["MATCH"]["exit"],0)
        self.assertEqual(entry["result"]["statuses"]["REFUSE"]["exit"],2)


if __name__ == "__main__":
    unittest.main()
