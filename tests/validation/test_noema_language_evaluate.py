import json
import unittest

from tools.noema_language_evaluate import evaluate
from tools.noema_language_trials import build_trials
from pathlib import Path

ROOT = Path(__file__).parents[2]
PILOT = json.loads((ROOT / "experiments/language/noema-language-pilot-0.1.json").read_text(encoding="utf-8"))
BASELINES = json.loads((ROOT / "experiments/language/noema-language-baselines-0.1.json").read_text(encoding="utf-8"))


class BlindLanguageEvaluationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        packets, key_rows, metadata = build_trials(PILOT, BASELINES, repeats=1, seed=41)
        cls.answer_key = {"metadata": metadata, "trials": key_rows}
        cls.packets = packets

    def _predictions(self):
        rows = []
        for packet in self.packets:
            rows.append({
                "trial_id": packet["trial_id"],
                "model_id": "test-decoder",
                "model_version": "test-1",
                "prompt_version": "NOEMA-SEMANTIC-TARGET/0.1",
                "prompt_sha256": "a" * 64,
                "decoding": {"temperature": 0},
                "timestamp_utc": "2026-12-15T20:00:00Z",
                "raw_output": json.dumps(
                    next(row["gold"] for row in self.answer_key["trials"]
                         if row["trial_id"] == packet["trial_id"]),
                    ensure_ascii=False,
                ),
            })
        return rows

    def test_exact_predictions_score_and_aggregate_by_representation(self):
        result = evaluate(self.answer_key, self._predictions())
        self.assertEqual(result["prediction_count"], 24)
        self.assertTrue(result["coverage_complete"])
        self.assertEqual(len(result["summaries"]), 3)
        self.assertTrue(all(row["exact_matches"] == 8 for row in result["summaries"]))
        self.assertTrue(all(row["exact_match_rate"] == 1.0 for row in result["summaries"]))
        self.assertTrue(all(row["mean_f1"] == 1.0 for row in result["summaries"]))
        self.assertTrue(all("raw_output" in row for row in result["trials"]))

    def test_missing_prediction_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "missing predictions"):
            evaluate(self.answer_key, self._predictions()[:-1])

    def test_duplicate_prediction_is_rejected(self):
        rows = self._predictions()
        rows.append(dict(rows[0]))
        with self.assertRaisesRegex(ValueError, "duplicate prediction"):
            evaluate(self.answer_key, rows)

    def test_unknown_trial_is_rejected(self):
        rows = self._predictions()
        rows[0]["trial_id"] = "T99999"
        with self.assertRaisesRegex(ValueError, "unknown trial ID"):
            evaluate(self.answer_key, rows)

    def test_malformed_raw_output_is_rejected(self):
        rows = self._predictions()
        rows[0]["raw_output"] = "not-json"
        with self.assertRaisesRegex(ValueError, "not valid JSON"):
            evaluate(self.answer_key, rows)

    def test_different_decoding_settings_are_not_aggregated(self):
        rows = self._predictions()
        rows[0]["decoding"] = {"temperature": 1}
        result = evaluate(self.answer_key, rows)
        self.assertEqual(len(result["summaries"]), 4)
        self.assertEqual(sorted(row["trial_count"] for row in result["summaries"]), [1, 7, 8, 8])

    def test_prediction_metadata_and_schema_are_required(self):
        rows = self._predictions()
        del rows[0]["model_version"]
        with self.assertRaisesRegex(ValueError, "fields mismatch"):
            evaluate(self.answer_key, rows)
        rows = self._predictions()
        rows[0]["prompt_sha256"] = "short"
        with self.assertRaisesRegex(ValueError, "prompt_sha256"):
            evaluate(self.answer_key, rows)


if __name__ == "__main__":
    unittest.main()
