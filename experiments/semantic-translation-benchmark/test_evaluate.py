import unittest

from evaluate import ALL_FIELDS, evaluate, load_dataset, score_case, validate_dataset


class BenchmarkEvaluatorTests(unittest.TestCase):
    def setUp(self):
        self.dataset = load_dataset()

    def test_dataset_has_six_unique_cases(self):
        self.assertEqual(len(self.dataset["cases"]), 6)
        validate_dataset(self.dataset)

    def test_perfect_gold_reconstruction_scores_one(self):
        predictions = {
            case["id"]: dict(case["gold"])
            for case in self.dataset["cases"]
        }
        result = evaluate(self.dataset, predictions)
        self.assertEqual(result["overall_field_accuracy"], 1.0)
        self.assertEqual(result["case_exact_match_rate"], 1.0)

    def test_missing_prediction_is_not_counted_as_success(self):
        result = evaluate(self.dataset, {})
        self.assertEqual(result["overall_field_accuracy"], 0.0)
        self.assertEqual(result["case_exact_match_rate"], 0.0)

    def test_extra_unsupported_claim_is_penalised(self):
        case = self.dataset["cases"][0]
        prediction = dict(case["gold"])
        prediction["unsupported_claims"] = ["agreement_guarantees_publication"]
        result = score_case(case["gold"], prediction)
        self.assertFalse(result["fields"]["unsupported_claims"]["exact"])
        self.assertEqual(result["fields"]["unsupported_claims"]["precision"], 0.0)

    def test_unknown_prediction_case_is_rejected(self):
        with self.assertRaises(ValueError):
            evaluate(self.dataset, {"not-a-case": {}})

    def test_gold_schema_rejects_missing_field(self):
        invalid = {
            "cases": [{
                "id": "bad",
                "gold": {field: None for field in ALL_FIELDS}
            }]
        }
        del invalid["cases"][0]["gold"]["scope"]
        with self.assertRaises(ValueError):
            validate_dataset(invalid)


if __name__ == "__main__":
    unittest.main()
