"""Tests for Run 002 batch scoring and explicit failure accounting."""
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from run002_capture import PROMPT_VERSION, TRIALS_PROFILE
from run002_batch_score import score_capture

RUN_DIR = Path(__file__).parent
GOLD_FILE = json.loads((RUN_DIR / "gold-targets-0.1.json").read_text(encoding="utf-8"))
GOLD = GOLD_FILE["cases"][0]["target"]
INSTRUCTION = "fixed test instruction"


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


class Run002BatchScoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.packets_path = self.root / "packets.jsonl"
        self.metadata_path = self.root / "metadata.json"
        self.answer_path = self.root / "answer-key.json"
        self.frozen_gold_path = self.root / "frozen-gold.json"
        self.responses_path = self.root / "responses.jsonl"
        self.packets = [
            {"trial_id": "T1", "instruction": INSTRUCTION, "message": "English"},
            {"trial_id": "T2", "instruction": INSTRUCTION, "message": "JSON"},
            {"trial_id": "T3", "instruction": INSTRUCTION, "message": "NOEMA"},
            {"trial_id": "T4", "instruction": INSTRUCTION, "message": "NOEMA missing"},
        ]
        self.key_rows = [
            {"trial_id": "T1", "case_id": "A1", "repetition": 1,
             "representation": "controlled_english", "gold": copy.deepcopy(GOLD)},
            {"trial_id": "T2", "case_id": "A1", "repetition": 1,
             "representation": "json_compact_canonical", "gold": copy.deepcopy(GOLD)},
            {"trial_id": "T3", "case_id": "A1", "repetition": 1,
             "representation": "noema_sx_0_2", "gold": copy.deepcopy(GOLD)},
            {"trial_id": "T4", "case_id": "A2", "repetition": 1,
             "representation": "noema_sx_0_2", "gold": copy.deepcopy(GOLD)},
        ]
        self.metadata = {
            "profile": TRIALS_PROFILE,
            "trial_count": len(self.packets),
            "instruction_sha256": hashlib.sha256(INSTRUCTION.encode()).hexdigest(),
            "packet_set_sha256": hashlib.sha256(
                "".join(canonical(packet) + "\n" for packet in self.packets).encode()
            ).hexdigest(),
            "frozen_gold_sha256": hashlib.sha256(canonical(GOLD_FILE).encode()).hexdigest(),
        }
        self.packets_path.write_text(
            "".join(canonical(packet) + "\n" for packet in self.packets), encoding="utf-8"
        )
        self.metadata_path.write_text(json.dumps(self.metadata), encoding="utf-8")
        self.answer_path.write_text(json.dumps({
            "metadata": self.metadata, "trials": self.key_rows
        }), encoding="utf-8")
        self.frozen_gold_path.write_text(json.dumps(GOLD_FILE), encoding="utf-8")
        self.responses = [
            self.response("T1", json.dumps(GOLD)),
            self.response("T2", "{not valid json"),
            self.response("T3", json.dumps({
                "profile": "NOEMA-RUN-002-SEMANTIC-TARGET/0.1",
                "participants": [], "records": []
            })),
        ]
        self.write_responses(self.responses)

    def tearDown(self):
        self.temp.cleanup()

    def response(self, trial_id, raw_output):
        packet = next(packet for packet in self.packets if packet["trial_id"] == trial_id)
        return {
            "trial_id": trial_id,
            "model_id": "provider/model",
            "model_version": None,
            "prompt_version": PROMPT_VERSION,
            "prompt_sha256": self.metadata["instruction_sha256"],
            "packet_sha256": hashlib.sha256(canonical(packet).encode()).hexdigest(),
            "decoding": {"interface": "web_ui", "settings_exposed": False},
            "timestamp_utc": "2026-12-18T12:00:00Z",
            "raw_output": raw_output,
        }

    def write_responses(self, rows):
        self.responses_path.write_text(
            "".join(json.dumps(row, separators=(",", ":")) + "\n" for row in rows),
            encoding="utf-8",
        )

    def score(self, allow_partial=False):
        return score_capture(
            self.packets_path, self.metadata_path, self.answer_path,
            self.frozen_gold_path, self.responses_path, allow_partial=allow_partial,
        )

    def test_batch_keeps_scored_malformed_and_invalid_trials(self):
        report = self.score(allow_partial=True)
        self.assertEqual(
            [row["status"] for row in report["trial_results"]],
            ["scored", "malformed_json", "invalid_target", "missing"],
        )
        self.assertTrue(report["trial_results"][0]["exact_match"])
        self.assertEqual(report["representation_summaries"]["controlled_english"]["scored"], 1)
        self.assertEqual(report["representation_summaries"]["json_compact_canonical"]["malformed_json"], 1)
        noema = report["representation_summaries"]["noema_sx_0_2"]
        self.assertEqual(noema["invalid_target"], 1)
        self.assertEqual(noema["missing"], 1)
        self.assertEqual(noema["scored"], 0)
        self.assertIsNone(noema["mean_f1_among_scored"])
        self.assertFalse(report["semantic_equivalence_established"])

    def test_partial_capture_requires_explicit_flag(self):
        with self.assertRaisesRegex(ValueError, "incomplete"):
            self.score(allow_partial=False)

    def test_answer_key_metadata_must_match_generator_metadata(self):
        altered = dict(self.metadata)
        altered["seed"] = 123
        self.answer_path.write_text(json.dumps({
            "metadata": altered, "trials": self.key_rows
        }), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "does not match"):
            self.score(allow_partial=True)

    def test_answer_key_gold_must_match_hash_verified_frozen_gold(self):
        altered_key = copy.deepcopy(self.key_rows)
        altered_key[0]["gold"]["records"][0]["item"] = "tampered"
        self.answer_path.write_text(json.dumps({
            "metadata": self.metadata, "trials": altered_key
        }), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "answer-key gold does not match frozen gold"):
            self.score(allow_partial=True)

    def test_nonstandard_json_nan_is_classified_as_malformed(self):
        rows = list(self.responses)
        rows[1] = self.response("T2", '{"value":NaN}')
        self.write_responses(rows)
        report = self.score(allow_partial=True)
        self.assertEqual(report["trial_results"][1]["status"], "malformed_json")


if __name__ == "__main__":
    unittest.main()
