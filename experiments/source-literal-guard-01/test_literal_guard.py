"""Actual frozen ATG #116 source literals and bounded refusal controls."""
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

import literal_guard as g

HERE = Path(__file__).resolve().parent
TASK_PIN = "b24851187ac9d06cac70ce78518ff06eebbcaf2d0069270c72f7684488150863"


class SourceLiteralGuardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw = (HERE / "atg116-task.json").read_bytes()
        if hashlib.sha256(raw).hexdigest() != TASK_PIN:
            raise RuntimeError("frozen task changed")
        cls.original = g.strict_load(raw)
        location = os.environ.get("NOEMA_LITERAL_SOURCE_DIR")
        if not location:
            raise RuntimeError("NOEMA_LITERAL_SOURCE_DIR needs exact ATG e2/e3 bytes")
        cls.paths = {k: Path(location) / k for k in ("e2", "e3")}
        cls.original_sources = {k: p.read_bytes() for k, p in cls.paths.items()}

    def setUp(self):
        self.task = copy.deepcopy(self.original)
        self.sources = dict(self.original_sources)

    def evaluate(self):
        answer = g.check_typed(**self.task, raw_sources=self.sources)
        self.assertIs(answer["truth_verified"], False)
        self.assertIs(answer["authorization_established"], False)
        self.assertIs(answer["source_identity_authenticated"], False)
        self.assertIs(answer["role_check"]["truth_verified"], False)
        self.assertIs(answer["role_check"]["authorization_established"], False)
        return answer

    def change_statement(self, record, field, value):
        next(r for r in self.task["append"] if r["id"] == record)["statement"][field] = value

    def repin(self, source, raw):
        self.sources[source] = raw
        spec = next(s for s in self.task["literal_contract"]["sources"] if s["role"] == source)
        spec["size_bytes"] = len(raw)
        spec["sha256"] = hashlib.sha256(raw).hexdigest()

    def test_actual_exact_baseline(self):
        answer = self.evaluate()
        self.assertTrue(answer["role_check"]["contract_valid"])
        self.assertEqual(answer["literal_status"], "MATCH")
        self.assertEqual(answer["errors"], [])
        self.assertEqual(answer["role_check"]["role_bindings"]["k1"], "k1")

    def test_same_role_wrong_polarity(self):
        self.change_statement("c3", "polarity", "affirm")
        answer = self.evaluate()
        self.assertTrue(answer["role_check"]["contract_valid"])
        self.assertEqual(answer["literal_status"], "REFUSE")
        self.assertEqual(answer["errors"], [
            {"code": "OUTPUT_LITERAL_MISMATCH", "claim_role": "c3", "source_role": "e2"}])

    def test_scope_status_confusion_role_refuses_first(self):
        self.change_statement("c4", "predicate", "classification-REJECTED")
        answer = self.evaluate()
        self.assertFalse(answer["role_check"]["contract_valid"])
        self.assertEqual(answer["literal_status"], "NOT_RUN")
        self.assertEqual(answer["errors"], [])

    def test_coarse_quotient_formula_source_mismatch(self):
        self.task["literal_contract"]["bindings"][0]["checks"][1]["value"] = "2+r"
        answer = self.evaluate()
        self.assertTrue(answer["role_check"]["contract_valid"])
        self.assertEqual(answer["literal_status"], "REFUSE")
        self.assertEqual(answer["errors"], [
            {"code": "SOURCE_LITERAL_MISMATCH", "claim_role": "c3", "source_role": "e2",
             "path": ["coarse_control", "original_squared_distance_formula"]}])

    def test_altered_raw_bytes_source_pin_refuses(self):
        self.sources["e3"] += b" "
        self.assertEqual(self.evaluate()["errors"], [{"code": "SOURCE_PIN_MISMATCH", "source_role": "e3"}])

    def test_missing_source(self):
        del self.sources["e2"]
        self.assertEqual(self.evaluate()["errors"], [{"code": "SOURCE_MISSING", "source_role": "e2"}])

    def test_duplicate_json_even_with_repin(self):
        raw = b'{"canonical_promotion_authorized":false,' + self.sources["e3"][1:]
        self.repin("e3", raw)
        self.assertEqual(self.evaluate()["errors"], [{"code": "SOURCE_PARSE_INVALID", "source_role": "e3"}])

    def test_stale_prior_and_role_pin_binding(self):
        self.task["role_contract"]["prior_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "role pin mismatch"):
            self.evaluate()
        self.task["literal_contract"]["role_contract_sha256"] = g.canonical_digest(self.task["role_contract"])
        answer = self.evaluate()
        self.assertFalse(answer["role_check"]["prior_binding_match"])
        self.assertEqual(answer["literal_status"], "NOT_RUN")

    def test_unexpected_and_invalid_source_role(self):
        self.sources["e5"] = b"{}"
        self.assertEqual(self.evaluate()["errors"], [{"code": "UNEXPECTED_SOURCE", "source_role": "e5"}])
        self.sources.pop("e5")
        # c5 refers to e3 only; using declared e2 is not allowed.
        self.task["literal_contract"]["bindings"][2]["source_role"] = "e2"
        with self.assertRaises(ValueError):
            self.evaluate()

    def test_exact_value_types_and_missing_path(self):
        check = self.task["literal_contract"]["bindings"][1]["checks"][1]
        check["value"]["lower"]["num"] = True  # True == 1 is not an exact JSON type match.
        answer = self.evaluate()
        self.assertEqual(answer["literal_status"], "REFUSE")
        self.assertEqual(answer["errors"][0]["code"], "SOURCE_LITERAL_MISMATCH")
        check["path"] = ["finite_exact", "nonexistent"]
        self.assertEqual(self.evaluate()["errors"][0]["code"], "SOURCE_LITERAL_MISMATCH")
        check["path"] = ["finite_exact", False]
        with self.assertRaises(ValueError):
            self.evaluate()

    def test_unsupported_json_number_and_wrong_url(self):
        self.repin("e3", b'{"extra":1.0,' + self.original_sources["e3"][1:])
        self.assertEqual(self.evaluate()["errors"], [{"code": "SOURCE_PARSE_INVALID", "source_role": "e3"}])
        self.task["literal_contract"]["sources"][0]["url"] = "https://example.org/not-bound"
        with self.assertRaises(ValueError):
            self.evaluate()

    def test_cli_actual_and_duplicate_task_key(self):
        argv = [sys.executable, "-B", str(HERE / "literal_guard.py"),
                "--source", "e2=" + str(self.paths["e2"]), "--source", "e3=" + str(self.paths["e3"])]
        raw = (HERE / "atg116-task.json").read_bytes()
        good = subprocess.run(argv, input=raw, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, check=False)
        self.assertEqual(good.returncode, 0, good.stderr)
        self.assertEqual(json.loads(good.stdout), self.evaluate())
        bad = subprocess.run(argv, input=b'{"prior":null,' + raw[1:],
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
        self.assertEqual(bad.returncode, 2)
        self.assertEqual(bad.stdout, b"")


if __name__ == "__main__":
    unittest.main()
