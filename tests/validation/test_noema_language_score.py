import unittest

from tools.noema_language_score import score_reconstruction


class LanguageReconstructionScoreTests(unittest.TestCase):
    def test_exact_reconstruction_scores_one(self):
        record = {
            "speaker": "a",
            "endorsement": False,
            "status_alternatives": ["pending_data", "contested"],
            "acts": [{"operation": "ask"}, {"operation": "reply"}],
        }
        result = score_reconstruction(record, record)
        self.assertTrue(result["exact_match"])
        self.assertEqual(result["precision"], 1.0)
        self.assertEqual(result["recall"], 1.0)
        self.assertEqual(result["f1"], 1.0)

    def test_explicit_alternatives_are_order_insensitive(self):
        gold = {"status_alternatives": ["pending_data", "contested"]}
        predicted = {"status_alternatives": ["contested", "pending_data"]}
        self.assertTrue(score_reconstruction(gold, predicted)["exact_match"])

    def test_unknown_is_not_false(self):
        result = score_reconstruction({"causal_value": "unknown"}, {"causal_value": False})
        self.assertFalse(result["exact_match"])
        self.assertEqual(result["field_counts"]["mismatched"], 1)
        self.assertEqual(result["mismatched_fields"][0]["path"], "$.causal_value")

    def test_missing_and_unsupported_fields_are_reported(self):
        gold = {"author": "a", "reporter": "b", "endorsement": False}
        predicted = {"author": "b", "reporter": "b", "extra_claim": True}
        result = score_reconstruction(gold, predicted)
        self.assertFalse(result["exact_match"])
        self.assertEqual(result["field_counts"]["missing"], 1)
        self.assertEqual(result["field_counts"]["extra"], 1)
        self.assertEqual(result["field_counts"]["mismatched"], 1)
        self.assertIn("$.endorsement", result["missing_fields"])
        self.assertIn("$.extra_claim", result["extra_fields"])
        self.assertEqual(result["mismatched_fields"][0]["path"], "$.author")

    def test_ordered_act_sequence_is_not_reordered(self):
        gold = {"acts": [{"operation": "ask"}, {"operation": "reply"}]}
        predicted = {"acts": [{"operation": "reply"}, {"operation": "ask"}]}
        result = score_reconstruction(gold, predicted)
        self.assertFalse(result["exact_match"])
        self.assertGreater(result["field_counts"]["mismatched"], 0)

    def test_boolean_and_integer_are_distinct_json_values(self):
        result = score_reconstruction({"complete": False}, {"complete": 0})
        self.assertFalse(result["exact_match"])
        self.assertEqual(result["field_counts"]["mismatched"], 1)


if __name__ == "__main__":
    unittest.main()
