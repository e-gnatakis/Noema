"""Tests for the isolated Run 002 semantic-target profile."""
import copy
import json
import unittest
from pathlib import Path

from run002_semantic_target import PROFILE, validate_run002_target

ROOT = Path(__file__).resolve().parents[3]
GOLD_DRAFT = json.loads((Path(__file__).parent / "gold-target-candidates-draft.json").read_text(encoding="utf-8"))
FROZEN_GOLD = json.loads((Path(__file__).parent / "gold-targets-0.1.json").read_text(encoding="utf-8"))


class Run002GoldCandidateTests(unittest.TestCase):
    def test_frozen_gold_is_exactly_the_adjudicated_candidate_set(self):
        self.assertEqual(FROZEN_GOLD["status"], "frozen_maintainer_adjudication")
        self.assertEqual(FROZEN_GOLD["target_profile"], PROFILE)
        self.assertEqual(FROZEN_GOLD["case_count"], 10)
        self.assertEqual(len(FROZEN_GOLD["cases"]), 10)
        self.assertEqual(
            {case["id"]: case["target"] for case in FROZEN_GOLD["cases"]},
            {case["id"]: case["target"] for case in GOLD_DRAFT["cases"]},
        )
        for case in FROZEN_GOLD["cases"]:
            with self.subTest(case=case["id"]):
                self.assertTrue(validate_run002_target(case["target"])["valid"])

    def test_all_ten_draft_targets_validate(self):
        self.assertEqual(GOLD_DRAFT["status"], "draft_not_frozen")
        self.assertEqual(len(GOLD_DRAFT["cases"]), 10)
        for case in GOLD_DRAFT["cases"]:
            with self.subTest(case=case["id"]):
                result = validate_run002_target(case["target"])
                self.assertTrue(result["valid"])
                self.assertEqual(result["profile"], PROFILE)

    def test_act_ids_remain_null_when_not_source_supplied(self):
        for case in GOLD_DRAFT["cases"]:
            with self.subTest(case=case["id"]):
                self.assertTrue(all(record["act_id"] is None for record in case["target"]["records"]))

    def test_a_pair_distinguishes_event_from_observation(self):
        a1 = GOLD_DRAFT["cases"][0]["target"]["records"][0]["content"]["cause"]
        a2 = GOLD_DRAFT["cases"][1]["target"]["records"][0]["content"]["cause"]
        self.assertEqual(a1["kind"], "event_description")
        self.assertEqual(a2["kind"], "observation_act_description")
        self.assertEqual(a2["observer"], "a")

    def test_b_pair_preserves_independent_scope_attachments(self):
        b1 = GOLD_DRAFT["cases"][2]["target"]["records"][0]["content"]
        b2 = GOLD_DRAFT["cases"][3]["target"]["records"][0]["content"]
        self.assertEqual(b1["observed"]["satisfies"]["roles"]["scope"], "r2")
        self.assertEqual(b1["scope"], "r1")
        self.assertEqual(b2["observed"]["satisfies"]["roles"]["scope"], "r1")
        self.assertEqual(b2["scope"], "r2")

    def test_c_pair_distinguishes_item_reference_from_event_expression(self):
        c1 = GOLD_DRAFT["cases"][4]["target"]["records"][1]["content"]["roles"]["theme"]
        c2 = GOLD_DRAFT["cases"][5]["target"]["records"][1]["content"]["roles"]["theme"]
        self.assertEqual(c1, {"kind": "item_reference", "id": "i1"})
        self.assertEqual(c2["kind"], "event_description")

    def test_d_pair_distinguishes_unknown_from_quantity_for_same_item_reference(self):
        d1_records = GOLD_DRAFT["cases"][6]["target"]["records"]
        d2_records = GOLD_DRAFT["cases"][7]["target"]["records"]
        d1 = d1_records[1]["content"]["roles"]
        d2 = d2_records[1]["content"]["roles"]
        expected_theme = {"kind": "item_reference", "id": "i1"}
        self.assertEqual(d1_records[0]["content"]["roles"]["theme"], "rp_new")
        self.assertEqual(d2_records[0]["content"]["roles"]["theme"], "rp_new")
        self.assertEqual(d1["theme"], expected_theme)
        self.assertEqual(d2["theme"], expected_theme)
        self.assertEqual(d1["value"], "unknown")
        self.assertEqual(d2["value"], {"kind": "quantity", "value": 3, "unit": "units"})

    def test_e_pair_distinguishes_incomplete_assertion_from_open_truth(self):
        e1 = GOLD_DRAFT["cases"][8]["target"]["records"][0]
        e2 = GOLD_DRAFT["cases"][9]["target"]["records"][0]
        self.assertEqual(e1["type"], "assertion")
        self.assertIs(e1["complete"], False)
        self.assertEqual(e2["type"], "open_item")
        self.assertEqual(e2["truth_alternatives"], [True, False])
        self.assertIsNone(e2["preferred_alternative"])

    def test_e1_e2_share_the_same_explicit_ran_proposition(self):
        e1 = GOLD_DRAFT["cases"][8]["target"]["records"][0]
        e2 = GOLD_DRAFT["cases"][9]["target"]["records"][0]
        expected = {"kind": "proposition", "predicate": "ran",
                    "roles": {"experiment": "e", "run": "r2"}}
        self.assertEqual(e1["content"], expected)
        self.assertEqual(e2["content"], expected)
        self.assertEqual(e1["type"], "assertion")
        self.assertEqual(e2["type"], "open_item")

    def test_unknown_root_and_record_fields_rejected(self):
        target = copy.deepcopy(GOLD_DRAFT["cases"][0]["target"])
        target["extra"] = True
        with self.assertRaises(ValueError):
            validate_run002_target(target)
        target = copy.deepcopy(GOLD_DRAFT["cases"][0]["target"])
        target["records"][0]["extra"] = True
        with self.assertRaisesRegex(ValueError, "unsupported fields"):
            validate_run002_target(target)

    def test_item_ids_must_be_source_provided_nonempty_and_unique(self):
        target = copy.deepcopy(GOLD_DRAFT["cases"][0]["target"])
        target["records"][0]["item"] = ""
        with self.assertRaisesRegex(ValueError, "source-provided"):
            validate_run002_target(target)
        target = copy.deepcopy(GOLD_DRAFT["cases"][4]["target"])
        target["records"][1]["item"] = "i1"
        with self.assertRaisesRegex(ValueError, "duplicated"):
            validate_run002_target(target)

    def test_item_reference_must_resolve_to_a_previously_defined_item(self):
        target = copy.deepcopy(GOLD_DRAFT["cases"][4]["target"])
        target["records"].reverse()
        with self.assertRaisesRegex(ValueError, "undefined or forward item"):
            validate_run002_target(target)

    def test_duplicate_non_null_act_ids_rejected(self):
        target = copy.deepcopy(GOLD_DRAFT["cases"][4]["target"])
        target["records"][0]["act_id"] = "a1"
        target["records"][1]["act_id"] = "a1"
        with self.assertRaisesRegex(ValueError, "act_id is duplicated"):
            validate_run002_target(target)

    def test_incomplete_is_boolean_and_open_truth_alternatives_are_strict(self):
        target = copy.deepcopy(GOLD_DRAFT["cases"][8]["target"])
        target["records"][0]["complete"] = "false"
        with self.assertRaisesRegex(ValueError, "strict JSON boolean"):
            validate_run002_target(target)
        target = copy.deepcopy(GOLD_DRAFT["cases"][9]["target"])
        target["records"][0]["truth_alternatives"] = [True, 1]
        with self.assertRaisesRegex(ValueError, "distinct booleans"):
            validate_run002_target(target)

    def test_open_item_preferred_alternative_must_be_listed(self):
        target = copy.deepcopy(GOLD_DRAFT["cases"][9]["target"])
        target["records"][0]["preferred_alternative"] = None
        self.assertTrue(validate_run002_target(target)["valid"])
        target["records"][0]["preferred_alternative"] = "true"
        with self.assertRaisesRegex(ValueError, "listed boolean"):
            validate_run002_target(target)


if __name__ == "__main__":
    unittest.main()
