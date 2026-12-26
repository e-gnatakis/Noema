"""Frozen wholly synthetic artifact manifest; no private files or metadata."""
import copy
import hashlib
import json
from pathlib import Path
import unittest

import local_artifact_sidecar as s

HERE = Path(__file__).resolve().parent
PIN = "5d1c8d8da54e87b8c0a4b792fdfaf58c688b6e8d37cdf605403fd000211d05da"
BODIES = {"note": b"# Synthetic note\n", "replay": b"print('fixture')\n",
          "gap-note": b"# Synthetic gap!\n", "gap-report": b'{"status":"OPEN"}\n'}


class SidecarTests(unittest.TestCase):
    def setUp(self):
        self.raw = (HERE / "synthetic-manifest.json").read_bytes()
        self.assertEqual(hashlib.sha256(self.raw).hexdigest(), PIN)
        self.manifest = json.loads(self.raw)
        self.supplied = [{"role": a["role"], "content_id": copy.deepcopy(a["content_id"]),
                          "raw_bytes": BODIES[a["role"]]}
                         for a in self.manifest["artifacts"]]

    def check(self, raw=None, pin=PIN, supplied=None):
        answer = s.check_artifacts(self.raw if raw is None else raw, pin,
                                   self.supplied if supplied is None else supplied)
        for field in ("truth_verified", "source_identity_authenticated",
                      "authorization_established", "public_visibility_established",
                      "canonical_promotion_authorized"):
            self.assertIs(answer[field], False)
        return answer

    def refuse(self, expected):
        answer = self.check()
        self.assertEqual(answer["status"], "REFUSE")
        self.assertIn(expected, answer["errors"])
        self.assertEqual(answer["matched_artifact_count"], 0)

    def repinned(self, manifest=None):
        raw = json.dumps(self.manifest if manifest is None else manifest).encode()
        return raw, s.digest(raw)

    def test_exact_frozen_manifest(self):
        result = self.check()
        self.assertEqual(result["status"], "MATCH")
        self.assertEqual(result["matched_artifact_count"], 4)
        self.assertEqual(result["errors"], [])

    def test_wrong_role(self):
        self.supplied[0]["role"] = "alien"
        answer = self.check()
        self.assertEqual(answer["errors"], ["UNEXPECTED_ROLE", "MISSING_ROLE"])
        self.assertEqual(answer["matched_artifact_count"], 0)

    def test_missing_extra_role(self):
        extra = copy.deepcopy(self.supplied[0])
        extra["role"] = "other"
        self.supplied.append(extra)
        self.refuse("UNEXPECTED_ROLE")
        self.supplied.pop()
        self.supplied.pop()
        self.refuse("MISSING_ROLE")

    def test_duplicate_role_declared_or_supplied(self):
        self.supplied.append(copy.deepcopy(self.supplied[0]))
        with self.assertRaisesRegex(ValueError, "duplicate supplied role"):
            self.check()
        self.manifest["artifacts"].append(copy.deepcopy(self.manifest["artifacts"][0]))
        raw, pin = self.repinned()
        with self.assertRaisesRegex(ValueError, "duplicate declared role"):
            self.check(raw, pin, supplied=[])

    def test_same_size_swap(self):
        a,b = self.supplied[:2]
        self.assertEqual(len(a["raw_bytes"]), len(b["raw_bytes"]))
        a["raw_bytes"], b["raw_bytes"] = b["raw_bytes"], a["raw_bytes"]
        answer = self.check()
        self.assertEqual(answer["errors"], ["BYTE_DIGEST_MISMATCH"]*2)
        a["content_id"], b["content_id"] = b["content_id"], a["content_id"]
        answer = self.check()
        self.assertEqual(answer["errors"], ["CONTENT_ID_MISMATCH"]*2)

    def test_length_mismatch(self):
        self.supplied[0]["raw_bytes"] += b" "
        self.refuse("BYTE_LENGTH_MISMATCH")

    def test_role_mapping_cannot_choose_own_pin(self):
        self.manifest["artifacts"][0]["role"] = "rewritten"
        raw,pin = self.repinned()
        self.assertNotEqual(pin, PIN)
        with self.assertRaisesRegex(ValueError, "manifest pin mismatch"):
            self.check(raw)

    def test_explicit_reuse_and_conflicting_size(self):
        reused = copy.deepcopy(self.manifest["artifacts"][0])
        reused["role"] = "note-copy"
        self.manifest["artifacts"].append(reused)
        raw,pin = self.repinned()
        self.assertEqual(self.check(raw,pin)["status"], "REFUSE")
        supplied = copy.deepcopy(self.supplied[0])
        supplied["role"] = "note-copy"
        self.supplied.append(supplied)
        self.assertEqual(self.check(raw,pin)["status"], "MATCH")
        reused["content_id"]["size_bytes"] += 1
        raw,pin = self.repinned()
        with self.assertRaisesRegex(ValueError, "conflicting content identity"):
            self.check(raw,pin)

    def test_closed_manifest_shape_and_types(self):
        for field,value in (("kind","https-reference"), ("role","/private/file"),
                            ("role","https://example.org"), ("path","/private/file"),
                            ("url","https://example.org")):
            with self.subTest(field=field,value=value):
                manifest = copy.deepcopy(self.manifest)
                manifest["artifacts"][0][field] = value
                raw,pin = self.repinned(manifest)
                with self.assertRaises(ValueError):
                    self.check(raw,pin)
        for field,value in (("algorithm","SHA256"), ("size_bytes",True),
                            ("size_bytes",-1), ("size_bytes",s.MAX_ARTIFACT_BYTES+1),
                            ("digest","F"*64), ("digest","sha256:abc")):
            with self.subTest(field=field,value=value):
                manifest = copy.deepcopy(self.manifest)
                manifest["artifacts"][0]["content_id"][field] = value
                raw,pin = self.repinned(manifest)
                with self.assertRaises(ValueError):
                    self.check(raw,pin)

    def test_duplicate_json_and_unsupported_number_even_if_repinned(self):
        for raw in (b'{"profile":null,'+self.raw[1:],
                    self.raw.replace(b'"algorithm": "sha256"',b'"algorithm":"sha256","algorithm":"sha256"',1),
                    self.raw.replace(b'"size_bytes": 17',b'"size_bytes": 17.0',1),
                    self.raw.replace(b'"size_bytes": 17',b'"size_bytes": NaN',1),
                    b'\xff'):
            with self.subTest(raw_len=len(raw)):
                with self.assertRaises(ValueError):
                    self.check(raw,s.digest(raw))

    def test_supplied_bytes_exact_type_and_no_path(self):
        self.supplied[0]["raw_bytes"] = bytearray(BODIES["note"])
        with self.assertRaises(ValueError):
            self.check()
        self.supplied[0]["raw_bytes"] = BODIES["note"]
        self.supplied[0]["path"] = "/private/file"
        with self.assertRaises(ValueError):
            self.check()

    def test_limit_controls(self):
        raw = b" "* (s.MAX_MANIFEST_BYTES + 1)
        with self.assertRaisesRegex(ValueError, "manifest byte limit"):
            self.check(raw,s.digest(raw))
        self.supplied[0]["raw_bytes"] = b"x"*(s.MAX_ARTIFACT_BYTES + 1)
        with self.assertRaisesRegex(ValueError, "supplied byte limit"):
            self.check()
        manifest = copy.deepcopy(self.manifest)
        a = manifest["artifacts"][0]
        manifest["artifacts"] = [{**copy.deepcopy(a), "role":f"r{i}",
                                  "content_id": {"algorithm":"sha256","digest":f"{i:064x}",
                                                 "size_bytes":s.MAX_ARTIFACT_BYTES}}
                                 for i in range(9)]
        raw,pin = self.repinned(manifest)
        with self.assertRaisesRegex(ValueError, "declared total byte limit"):
            self.check(raw,pin)

    def test_opaque_binary_bytes_are_not_executed_or_parsed(self):
        body = b'\x00\xff\xfe'
        self.manifest["artifacts"][0]["content_id"] = {
            "algorithm":"sha256","digest":s.digest(body),"size_bytes":len(body)}
        self.supplied[0]["content_id"] = copy.deepcopy(self.manifest["artifacts"][0]["content_id"])
        self.supplied[0]["raw_bytes"] = body
        raw,pin= self.repinned()
        self.assertEqual(self.check(raw,pin)["status"],"MATCH")


if __name__ == "__main__":
    unittest.main()
