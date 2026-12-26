"""Actual historical/repaired ATG artifact transition and bounded controls."""
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

import premise_revalidation as p
import demo_task as demo

HERE = Path(__file__).resolve().parent


class PremiseRevalidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = demo.load_task()
        source_dir = os.environ.get("NOEMA_PREMISE_SOURCE_DIR")
        if not source_dir:
            raise RuntimeError("NOEMA_PREMISE_SOURCE_DIR needs exact ATG e2/e3 and old_e2/old_e3")
        cls.paths = {k: Path(source_dir) / k for k in ("e2", "e3", "old_e2", "old_e3")}
        cls.raw = {k: path.read_bytes() for k, path in cls.paths.items()}

    def setUp(self):
        self.task = copy.deepcopy(self.original)
        self.sources = {k: self.raw[k] for k in ("e2", "e3")}

    def evaluate(self):
        result = p.check_transition(**self.task, raw_sources=self.sources)
        self.assertIs(result["truth_verified"], False)
        self.assertIs(result["authorization_established"], False)
        self.assertIs(result["canonical_promotion_authorized"], False)
        self.assertIs(result["source_identity_authenticated"], False)
        return result

    def assert_refuse(self, code):
        result = self.evaluate()
        self.assertEqual(result["transition_status"], "REFUSE")
        self.assertEqual(result["errors"], [code])
        return result

    def make_open(self, state, blocker=None, expression=False):
        proposal = self.task["proposal"]
        proposal["validation_state"] = state
        proposal["result"] = None
        proposal["blocker"] = blocker
        if not expression:
            proposal["expression"] = None
        self.task["literal_task"] = None
        self.sources = {}

    def test_actual_historical_and_repaired_sources(self):
        old = self.task["prior"]["historical_artifacts"]
        new = self.task["contract"]["result_binding"]
        for key, digest in (
            ("old_e2", old["metadata_sha256"]), ("old_e3", old["report_sha256"]),
            ("e2", new["metadata_sha256"]), ("e3", new["report_sha256"])):
            self.assertEqual(p.g.digest(self.raw[key]), digest)
        old_meta = p.g.strict_load(self.raw["old_e2"])
        old_report = p.g.strict_load(self.raw["old_e3"])
        new_meta = p.g.strict_load(self.raw["e2"])
        new_report = p.g.strict_load(self.raw["e3"])
        self.assertEqual(old_meta["coarse_control"]["omitted_premises"], ["r^2=2", "r irrational"])
        self.assertEqual(old_report["finite_exact"]["coarse_squared_distance_interval"], [0, 4])
        self.assertEqual(old_report["source_metadata_sha256"], old["metadata_sha256"])
        self.assertEqual(new_report["source_metadata_sha256"], new["metadata_sha256"])
        self.assertEqual(new_meta["coarse_control"]["original_squared_distance_formula"],
                         self.task["proposal"]["expression"]["text"])
        self.assertEqual(new_report["finite_exact"]["coarse_squared_distance_interval"],
                         {"lower": {"den": 2, "num": 1}, "upper": {"den": 1, "num": 5}})
        self.assertEqual(new_report["finite_exact"]["coarse_unit_classification"], "INCONCLUSIVE")
        result = self.evaluate()
        self.assertEqual(result["transition_status"], "REVALIDATED_REPORTED")
        self.assertEqual(result["invalidated_premise_ids"], ["root-square"])
        self.assertEqual(result["recorded_validation_state"], "REVALIDATED")
        self.assertEqual(result["literal_result"]["literal_status"], "MATCH")

    def test_stale_expression_and_renamed_stale_expression_refused(self):
        self.task["proposal"]["expression"] = copy.deepcopy(self.task["prior"]["expression"])
        self.assert_refuse("INVALIDATED_OR_UNEXPECTED_EXPRESSION")
        self.task["proposal"]["expression"]["id"] = "new-looking-id"
        self.task["proposal"]["expression"]["requires"] = ["real-r", "bounded-r"]
        self.assert_refuse("INVALIDATED_OR_UNEXPECTED_EXPRESSION")

    def test_not_run_and_blocked_remain_open(self):
        self.make_open("NOT_RUN")
        r = self.evaluate()
        self.assertEqual(r["transition_status"], "OPEN")
        self.assertEqual(r["recorded_validation_state"], "NOT_RUN")
        self.assertIsNone(r["literal_result"])
        self.make_open("BLOCKED", "await exact repaired report", expression=True)
        self.task["proposal"]["expression"] = copy.deepcopy(self.task["contract"]["next_expression"])
        r = self.evaluate()
        self.assertEqual(r["transition_status"], "OPEN")
        self.assertEqual(r["recorded_validation_state"], "BLOCKED")
        self.assertEqual(r["declared_blocker"], "await exact repaired report")
        self.assertIsNone(r["literal_result"])

    def test_open_claim_with_stale_result_or_sources_refused(self):
        stale = copy.deepcopy(self.task["proposal"]["result"])
        self.make_open("NOT_RUN")
        self.task["proposal"]["result"] = stale
        self.assert_refuse("OPEN_STATE_INCONSISTENT")
        self.task["proposal"]["result"] = None
        self.sources["e2"] = self.raw["e2"]
        self.assert_refuse("OPEN_STATE_INCONSISTENT")
        self.sources = {}
        self.task["proposal"]["validation_state"] = "BLOCKED"
        self.assert_refuse("OPEN_STATE_INCONSISTENT")

    def test_stale_historical_result_and_metadata_refused(self):
        old = self.task["prior"]["historical_artifacts"]
        self.task["proposal"]["result"] = {"metadata_sha256": old["metadata_sha256"],
                                         "report_sha256": old["report_sha256"],
                                         "outcome": "INCONCLUSIVE"}
        self.assert_refuse("FRESH_RESULT_PIN_MISMATCH")
        self.task["proposal"]["result"] = copy.deepcopy(self.original["proposal"]["result"])
        self.sources["e2"], self.sources["e3"] = self.raw["old_e2"], self.raw["old_e3"]
        r = self.assert_refuse("LITERAL_SOURCE_GUARD_REFUSED")
        self.assertEqual([x["code"] for x in r["literal_result"]["errors"]],
                         ["SOURCE_PIN_MISMATCH", "SOURCE_PIN_MISMATCH"])

    def test_prior_pin_and_premise_set_mismatch(self):
        self.task["proposal"]["predecessor_sha256"] = "0"*64
        self.assert_refuse("PRIOR_STATE_MISMATCH")
        self.task["proposal"]["predecessor_sha256"] = self.task["contract"]["prior_state_sha256"]
        self.task["proposal"]["premises"][1]["value"] = [-1, 1]
        self.task["proposal"]["premise_set_sha256"] = p.g.canonical_digest(self.task["proposal"]["premises"])
        self.assert_refuse("PREMISE_TRANSITION_MISMATCH")

    def test_missing_and_rewritten_literal_task_refused(self):
        task = self.task["literal_task"]
        self.task["literal_task"] = None
        self.assert_refuse("LITERAL_TASK_REQUIRED")
        self.task["literal_task"] = task
        c4 = next(x for x in task["literal_contract"]["bindings"] if x["claim_role"] == "c4")
        c4["checks"] = [c for c in c4["checks"] if c["path"] != ["source_metadata_sha256"]]
        self.assert_refuse("LITERAL_TASK_PIN_MISMATCH")
        self.task["contract"]["literal_task_sha256"] = p.g.canonical_digest(task)
        self.assert_refuse("LITERAL_TASK_OBLIGATION_MISMATCH")

    def test_wrong_reported_scope_after_literal_task_repin(self):
        task = self.task["literal_task"]
        next(r for r in task["append"] if r["id"] == "c3")["statement"]["polarity"] = "affirm"
        self.task["contract"]["literal_task_sha256"] = p.g.canonical_digest(task)
        r = self.assert_refuse("LITERAL_SOURCE_GUARD_REFUSED")
        self.assertEqual(r["literal_result"]["literal_status"], "REFUSE")
        self.assertTrue(r["literal_result"]["role_check"]["contract_valid"])

    def test_metadata_link_wrong_even_with_two_repins(self):
        raw = p.g.strict_load(self.sources["e3"])
        raw["source_metadata_sha256"] = self.task["prior"]["historical_artifacts"]["metadata_sha256"]
        changed = json.dumps(raw, ensure_ascii=False, separators=(",", ":")).encode()
        self.sources["e3"] = changed
        altered = p.g.digest(changed)
        r = self.task["contract"]["result_binding"]
        r["report_sha256"] = altered
        self.task["proposal"]["result"]["report_sha256"] = altered
        task = self.task["literal_task"]
        report = next(x for x in task["literal_contract"]["sources"] if x["role"] == "e3")
        report["sha256"], report["size_bytes"] = altered, len(changed)
        self.task["contract"]["literal_task_sha256"] = p.g.canonical_digest(task)
        answer = self.assert_refuse("LITERAL_SOURCE_GUARD_REFUSED")
        self.assertTrue(any(x["path"] == ["source_metadata_sha256"]
                            for x in answer["literal_result"]["errors"]))

    def test_authority_always_refused(self):
        for k in ("truth_verified", "authorization_established", "canonical_promotion_authorized"):
            with self.subTest(field=k):
                self.task["proposal"][k] = True
                self.assert_refuse("AUTHORITY_CLAIM_REFUSED")
                self.task["proposal"][k] = False

    def test_contract_cannot_disguise_premise_or_expression_identity(self):
        c = self.task["contract"]
        c["next_premises"][0]["value"] = "complex r allowed"
        with self.assertRaisesRegex(ValueError, "retained premise meaning changed"):
            self.evaluate()
        c["next_premises"][0]["value"] = "r is real"
        c["next_expression"]["text"] = self.task["prior"]["expression"]["text"]
        c["next_expression"]["sha256"] = self.task["prior"]["expression"]["sha256"]
        with self.assertRaisesRegex(ValueError, "reuses invalidated expression"):
            self.evaluate()

    def test_cli_real_and_open_exit(self):
        argv = [sys.executable, "-B", str(HERE / "premise_revalidation.py")]
        raw = json.dumps(self.task, separators=(",", ":")).encode()
        run = subprocess.run(argv + ["--source", "e2="+str(self.paths["e2"]),
                             "--source", "e3="+str(self.paths["e3"])],
                             input=raw, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(json.loads(run.stdout), self.evaluate())
        self.make_open("NOT_RUN")
        raw = json.dumps(self.task, separators=(",", ":")).encode()
        run = subprocess.run(argv, input=raw, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
        self.assertEqual(run.returncode, 3, run.stderr)
        self.assertEqual(json.loads(run.stdout), self.evaluate())


if __name__ == "__main__":
    unittest.main()
