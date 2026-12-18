"""Tests for Run 002 structural reconstruction scoring."""
import copy
import json
import unittest
from pathlib import Path

from run002_score import score_run002_reconstruction
from run002_semantic_target import validate_run002_target

GOLD = json.loads((Path(__file__).parent / "gold-target-candidates-draft.json").read_text(encoding="utf-8"))
CASES = {case["id"]: case["target"] for case in GOLD["cases"]}


class Run002ScoringTests(unittest.TestCase):
    def test_exact_reconstruction_scores_one(self):
        result = score_run002_reconstruction(CASES["A2"], copy.deepcopy(CASES["A2"]))
        self.assertTrue(result["exact_match"])
        self.assertEqual(result["precision"], 1.0)
        self.assertEqual(result["recall"], 1.0)
        self.assertEqual(result["f1"], 1.0)

    def test_truth_alternative_order_is_insensitive(self):
        gold = copy.deepcopy(CASES["E2"])
        prediction = copy.deepcopy(gold)
        prediction["records"][0]["truth_alternatives"].reverse()
        self.assertTrue(score_run002_reconstruction(gold, prediction)["exact_match"])

    def test_unknown_is_not_false(self):
        gold = copy.deepcopy(CASES["D1"])
        prediction = copy.deepcopy(gold)
        prediction["records"][1]["content"]["roles"]["value"] = "false"
        result = score_run002_reconstruction(gold, prediction)
        self.assertFalse(result["exact_match"])
        self.assertTrue(any(x["path"].endswith(".value") for x in result["mismatched_fields"]))

    def test_record_order_is_preserved(self):
        gold = copy.deepcopy(CASES["C2"])
        prediction = copy.deepcopy(gold)
        prediction["records"].reverse()
        self.assertFalse(score_run002_reconstruction(gold, prediction)["exact_match"])

    def test_complete_false_is_distinct_from_true(self):
        gold = copy.deepcopy(CASES["E1"])
        prediction = copy.deepcopy(gold)
        prediction["records"][0]["complete"] = True
        result = score_run002_reconstruction(gold, prediction)
        self.assertFalse(result["exact_match"])
        self.assertTrue(any(x["path"].endswith(".complete") for x in result["mismatched_fields"]))

    def test_invalid_prediction_is_rejected_before_scoring(self):
        prediction = copy.deepcopy(CASES["E2"])
        prediction["records"][0]["truth_alternatives"] = [True, 1]
        with self.assertRaisesRegex(ValueError, "distinct booleans"):
            score_run002_reconstruction(CASES["E2"], prediction)

    def test_missing_and_extra_fields_are_reported(self):
        gold = copy.deepcopy(CASES["A1"])
        prediction = copy.deepcopy(gold)
        prediction["records"][0]["content"]["cause"] = {
            "kind": "event_description",
            "satisfies": {"kind": "proposition", "predicate": "magnitude",
                          "roles": {"theme": "hf", "value": "unknown"}},
        }
        result = score_run002_reconstruction(gold, prediction)
        self.assertFalse(result["exact_match"])
        self.assertGreater(result["missing_fields"].__len__() + result["extra_fields"].__len__() + result["field_counts"]["mismatched"], 0)


if __name__ == "__main__":
    unittest.main()
