import base64
import copy
import hashlib
import json
from pathlib import Path
import os
import unittest

import handoff

NOEMA = Path(__file__).resolve().parents[2]
LIBRARY = Path(os.environ["NOEMA_017_LIBRARY_CHECKOUT"]) if "NOEMA_017_LIBRARY_CHECKOUT" in os.environ else None

class PublicHandoffTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if LIBRARY is None:
            raise RuntimeError("NOEMA_017_LIBRARY_CHECKOUT must point to a clean pinned Library checkout")
        cls.raw, cls.expected = handoff.produce(LIBRARY)
        cls.envelope = json.loads(cls.raw)

    def test_exact_roundtrip_both_roles_and_scope(self):
        outcome, decoded = handoff.consume(NOEMA, self.raw)
        self.assertEqual(decoded, self.expected)
        self.assertEqual(outcome["status"], "MATCH")
        self.assertEqual(outcome["scope"]["match_status"], "EXACT_REFERENCE_MATCH")
        self.assertEqual(outcome["scope"]["archived_report_status"], "ARCHIVED_SCOPED_RESULT")
        self.assertEqual(outcome["scope"]["declared_reference"]["recorded_scope_sha256"], handoff.CONSUMER_SCOPE_SHA)
        self.assertEqual(outcome["scope"]["archived_report"]["recorded_scope_sha256"], handoff.PROVIDER_SCOPE_SHA)
        self.assertTrue(all(v is False for v in outcome["scope"]["authority"].values()))
        self.assertTrue(all(v is False for v in outcome["authority"].values()))

    def test_pinned_manifest_is_independent_of_envelope(self):
        mutated = copy.deepcopy(self.envelope)
        original = base64.b64decode(mutated["manifest_base64"])
        mutated["manifest_base64"] = base64.b64encode(original+b" ").decode()
        with self.assertRaises(handoff.Refused):
            handoff.consume(NOEMA, handoff.encode(mutated))

    def test_same_size_report_tamper(self):
        mutant = copy.deepcopy(self.envelope)
        blob = bytearray(base64.b64decode(mutant["supplied"][1]["raw_base64"]))
        blob[0] ^= 1
        mutant["supplied"][1]["raw_base64"] = base64.b64encode(blob).decode()
        with self.assertRaises(handoff.Refused):
            handoff.consume(NOEMA, handoff.encode(mutant))

    def test_source_reference_scope_flip(self):
        mutant = copy.deepcopy(self.envelope)
        original = base64.b64decode(mutant["supplied"][0]["raw_base64"])
        raw = original.replace(b'"scientific_truth_established": false', b'"scientific_truth_established": true ')
        self.assertNotEqual(raw, original)
        self.assertEqual(len(raw), len(original))
        mutant["supplied"][0]["raw_base64"] = base64.b64encode(raw).decode()
        with self.assertRaises(handoff.Refused):
            handoff.consume(NOEMA, handoff.encode(mutant))

    def test_roles_not_interchangeable(self):
        for mutation in ("omit", "swap", "extra"):
            mutant = copy.deepcopy(self.envelope)
            if mutation == "omit":
                mutant["supplied"].pop()
            elif mutation == "swap":
                a,b = mutant["supplied"]
                a["role"],b["role"] = b["role"],a["role"]
            else:
                extra = dict(mutant["supplied"][0], role="unexpected")
                mutant["supplied"].append(extra)
            with self.subTest(mutation=mutation), self.assertRaises(handoff.Refused):
                handoff.consume(NOEMA, handoff.encode(mutant))

    def test_duplicate_key_and_noncanonical_b64_refused(self):
        dup = self.raw.replace(b'"manifest_base64":', b'"manifest_base64":"", "manifest_base64":', 1)
        with self.assertRaises(handoff.Refused):
            handoff.consume(NOEMA, dup)
        mutant=copy.deepcopy(self.envelope)
        mutant["supplied"][0]["raw_base64"] += "\n"
        with self.assertRaises(handoff.Refused):
            handoff.consume(NOEMA, handoff.encode(mutant))

    def test_source_scope_semantic_guard(self):
        ref = json.loads(self.expected["library-reference"])
        for flag in handoff.LIBRARY_FALSE:
            mutant = copy.deepcopy(ref)
            mutant[flag] = True
            with self.subTest(flag=flag), self.assertRaises(handoff.Refused):
                handoff.scope_guard(mutant, self.expected["archived-report"])
        mutant = copy.deepcopy(ref)
        mutant["outgoing_declared_evidence"][0]["source_url"] = "https://example.invalid"
        with self.assertRaises(handoff.Refused):
            handoff.scope_guard(mutant, self.expected["archived-report"])
        mutant = copy.deepcopy(ref)
        mutant["outgoing_declared_evidence"][0]["declared_reference"]["recorded_scope"] += " altered"
        with self.assertRaises(handoff.Refused):
            handoff.scope_guard(mutant, self.expected["archived-report"])

    def test_repin_tamper_still_refused(self):
        mutant = copy.deepcopy(self.envelope)
        manifest = json.loads(base64.b64decode(mutant["manifest_base64"]))
        report = b"x"*manifest["artifacts"][1]["content_id"]["size_bytes"]
        digest = hashlib.sha256(report).hexdigest()
        manifest["artifacts"][1]["content_id"]["digest"] = digest
        mutant["manifest_base64"] = base64.b64encode(handoff.encode(manifest)).decode()
        mutant["supplied"][1]["content_id"]["digest"] = digest
        mutant["supplied"][1]["raw_base64"] = base64.b64encode(report).decode()
        with self.assertRaises(handoff.Refused):
            handoff.consume(NOEMA, handoff.encode(mutant))

if __name__ == "__main__":
    unittest.main()
