import json
import unittest
from pathlib import Path

from tools.noema_language_agreement import compare_decoders
from tools.noema_language_trials import build_trials

ROOT = Path(__file__).parents[2]
PILOT = json.loads((ROOT / "experiments/language/noema-language-pilot-0.1.json").read_text(encoding="utf-8"))
BASELINES = json.loads((ROOT / "experiments/language/noema-language-baselines-0.1.json").read_text(encoding="utf-8"))

class CrossDecoderAgreementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        packets, key_rows, _ = build_trials(PILOT, BASELINES, repeats=1, seed=41)
        cls.gold = {row["trial_id"]: row["gold"] for row in key_rows}
        cls.packets = packets

    def capture(self, model_id, transform=None):
        rows = []
        for packet in self.packets:
            output = self.gold[packet["trial_id"]]
            if transform: output = transform(packet["trial_id"], output)
            rows.append({
                "trial_id": packet["trial_id"], "model_id": model_id,
                "model_version": "test-1", "prompt_version": "NOEMA-SEMANTIC-TARGET/0.1",
                "prompt_sha256": "a"*64, "decoding": {"temperature": 0},
                "timestamp_utc": "2026-12-15T20:00:00Z",
                "raw_output": json.dumps(output, ensure_ascii=False),
            })
        return rows

    def test_identical_decoders_have_full_agreement(self):
        result = compare_decoders({"decoder-a": self.capture("model-a"), "decoder-b": self.capture("model-b")})
        self.assertEqual(result["profile"], "NOEMA-CROSS-DECODER-AGREEMENT/0.1")
        self.assertEqual(result["pair_count"], 1)
        self.assertEqual(result["pairs"][0]["exact_agreement_rate"], 1.0)
        self.assertEqual(result["pairs"][0]["mean_field_f1"], 1.0)
        self.assertEqual(result["trial_count_per_decoder"], 24)

    def test_disagreement_is_reported_at_field_level(self):
        def alter(trial_id, source):
            output = json.loads(json.dumps(source))
            if trial_id == "T00001":
                output["records"][0]["act_id"] += "_variant"
            return output
        result = compare_decoders({"a": self.capture("model-a"), "b": self.capture("model-b", alter)})
        self.assertEqual(result["pairs"][0]["exact_matches"], 23)
        self.assertLess(result["pairs"][0]["mean_field_f1"], 1.0)
        row = next(r for r in result["trials"] if r["trial_id"] == "T00001")
        self.assertFalse(row["exact_match"])
        self.assertTrue(row["mismatched_fields"])

    def test_missing_trial_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "trial coverage differs"):
            compare_decoders({"a": self.capture("model-a"), "b": self.capture("model-b")[:-1]})

    def test_invalid_target_is_rejected(self):
        rows = self.capture("model-b")
        rows[0]["raw_output"] = json.dumps({"profile": "wrong"})
        with self.assertRaisesRegex(ValueError, "violates target schema"):
            compare_decoders({"a": self.capture("model-a"), "b": rows})

    def test_duplicate_model_identity_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "distinct model_id"):
            compare_decoders({"a": self.capture("same"), "b": self.capture("same")})

    def test_different_prompt_hash_within_capture_is_rejected(self):
        rows = self.capture("model-b")
        rows[0]["prompt_sha256"] = "b"*64
        with self.assertRaisesRegex(ValueError, "one capture must use exactly one prompt"):
            compare_decoders({"a": self.capture("model-a"), "b": rows})

    def test_cross_decoder_prompt_mismatch_is_rejected(self):
        rows = self.capture("model-b")
        for row in rows:
            row["prompt_sha256"] = "b"*64
        with self.assertRaisesRegex(ValueError, "same prompt version and SHA-256"):
            compare_decoders({"a": self.capture("model-a"), "b": rows})
    def test_single_decoder_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "at least two"):
            compare_decoders({"a": self.capture("model-a")})

if __name__ == "__main__":
    unittest.main()
