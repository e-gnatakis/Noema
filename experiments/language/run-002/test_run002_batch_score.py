"""Tests for Run 002 batch scoring and explicit failure accounting."""
import copy
import hashlib
import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from run002_capture import PROMPT_VERSION, TRIALS_PROFILE
from run002_batch_score import score_capture
from run002_trials import build_trials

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
        corpus = json.loads((RUN_DIR / "representations-0.1.json").read_text())
        self.packets, self.key_rows, self.metadata = build_trials(
            corpus, GOLD_FILE, RUN_DIR, seed=20261217)
        self.ids = {}
        for rep in ("controlled_english", "json_compact_canonical", "noema_sx_0_2"):
            self.ids[rep] = next(row["trial_id"] for row in self.key_rows
                                 if row["case_id"] == "A1" and row["representation"] == rep)
        self.packets_path.write_text(
            "".join(canonical(packet) + "\n" for packet in self.packets), encoding="utf-8"
        )
        self.metadata_path.write_text(json.dumps(self.metadata), encoding="utf-8")
        self.answer_path.write_text(json.dumps({
            "metadata": self.metadata, "trials": self.key_rows
        }), encoding="utf-8")
        self.frozen_gold_path.write_text(json.dumps(GOLD_FILE), encoding="utf-8")
        self.responses = [
            self.response(self.ids["controlled_english"], json.dumps(GOLD)),
            self.response(self.ids["json_compact_canonical"], "{not valid json"),
            self.response(self.ids["noema_sx_0_2"], json.dumps({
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
        by_id = {row["trial_id"]: row for row in report["trial_results"]}
        self.assertEqual(report["expected_trials"], 30)
        self.assertEqual(sum(row["status"] == "missing" for row in by_id.values()), 27)
        self.assertEqual(by_id[self.ids["controlled_english"]]["status"], "scored")
        self.assertTrue(by_id[self.ids["controlled_english"]]["exact_match"])
        self.assertEqual(report["representation_summaries"]["controlled_english"]["scored"], 1)
        self.assertEqual(report["representation_summaries"]["json_compact_canonical"]["malformed_json"], 1)
        noema = report["representation_summaries"]["noema_sx_0_2"]
        self.assertEqual(noema["invalid_target"], 1)
        self.assertEqual(noema["missing"], 9)
        self.assertEqual(noema["scored"], 0)
        self.assertIsNone(noema["mean_f1_among_scored"])
        self.assertFalse(report["semantic_equivalence_established"])
        self.assertEqual(report["execution_conditions"], {
            "model_version": None, "decoding": {"interface": "web_ui", "settings_exposed": False}})
        self.assertEqual(report["execution_conditions_sha256"], hashlib.sha256(
            canonical(report["execution_conditions"]).encode()).hexdigest())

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
        next(row for row in altered_key if row["case_id"] == "A1")["gold"]["records"][0]["item"] = "tampered"
        self.answer_path.write_text(json.dumps({
            "metadata": self.metadata, "trials": altered_key
        }), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "answer-key gold does not match frozen gold"):
            self.score(allow_partial=True)

    def test_changed_checked_out_corpus_rejected_independent_of_metadata(self):
        corpus = json.loads((RUN_DIR / "representations-0.1.json").read_text())
        corpus["cases"][0]["english"] += " changed"
        (self.root / "representations-0.1.json").write_text(json.dumps(corpus))
        with patch("run002_batch_score.RUN_DIR", self.root):
            with self.assertRaisesRegex(ValueError, "independently pinned corpus"):
                self.score(allow_partial=True)

    def test_regenerated_nonofficial_seed_not_admitted(self):
        corpus = json.loads((RUN_DIR / "representations-0.1.json").read_text())
        packets, key, meta = build_trials(corpus, GOLD_FILE, RUN_DIR, seed=20261218)
        self.packets_path.write_text("".join(canonical(packet) + "\n" for packet in packets))
        self.metadata_path.write_text(json.dumps(meta))
        self.answer_path.write_text(json.dumps({"metadata": meta, "trials": key}))
        self.packets, self.metadata = packets, meta
        self.write_responses([self.response(packets[0]["trial_id"], "test refusal")])
        with self.assertRaisesRegex(ValueError, "nonofficial seed"):
            self.score(allow_partial=True)

    def test_changed_gold_with_regenerated_key_and_metadata_rejected(self):
        changed = copy.deepcopy(GOLD_FILE)
        target = next(x["target"] for x in changed["cases"] if x["id"] == "A1")
        target["records"][0]["content"]["cause"]["satisfies"]["roles"]["theme"] = "qa-changed"
        corpus = json.loads((RUN_DIR / "representations-0.1.json").read_text())
        packets, key, meta = build_trials(corpus, changed, RUN_DIR, seed=20261217)
        self.assertEqual(packets, self.packets)
        self.frozen_gold_path.write_text(json.dumps(changed))
        self.metadata_path.write_text(json.dumps(meta))
        self.answer_path.write_text(json.dumps({"metadata": meta, "trials": key}))
        with self.assertRaisesRegex(ValueError, "independently pinned frozen gold"):
            self.score(allow_partial=True)

    def test_duplicate_answer_key_and_gold_members_rejected(self):
        before = self.answer_path.read_text()
        self.answer_path.write_text('{"trials":[],' + before[1:])
        with self.assertRaisesRegex(ValueError, "duplicate JSON member"):
            self.score(allow_partial=True)
        self.answer_path.write_text(before)
        gold = self.frozen_gold_path.read_text()
        self.frozen_gold_path.write_text('{"status":"fake",' + gold[1:])
        with self.assertRaisesRegex(ValueError, "duplicate JSON member"):
            self.score(allow_partial=True)

    def test_duplicate_raw_output_member_classified_malformed_not_scored(self):
        rows = list(self.responses)
        rows[0] = self.response(self.ids["controlled_english"],
                                '{"profile":"wrong",' + json.dumps(GOLD)[1:])
        self.write_responses(rows)
        report = self.score(allow_partial=True)
        result = next(row for row in report["trial_results"]
                      if row["trial_id"] == self.ids["controlled_english"])
        self.assertEqual(result["status"], "malformed_json")
        self.assertIn("duplicate JSON member", result["error"])

    def test_swapped_valid_gold_cases_are_rejected(self):
        rows = copy.deepcopy(self.key_rows)
        left = rows[0]
        right = next(row for row in rows if row["representation"] == left["representation"]
                     and row["case_id"] != left["case_id"])
        for field in ("case_id", "gold"):
            left[field], right[field] = right[field], left[field]
        self.answer_path.write_text(json.dumps({"metadata": self.metadata, "trials": rows}))
        with self.assertRaisesRegex(ValueError, "trial mapping"):
            self.score(allow_partial=True)

    def test_swapped_representation_assignments_are_rejected(self):
        rows = copy.deepcopy(self.key_rows)
        left = rows[0]
        right = next(row for row in rows if row["case_id"] == left["case_id"]
                     and row["representation"] != left["representation"])
        left["representation"], right["representation"] = right["representation"], left["representation"]
        self.answer_path.write_text(json.dumps({"metadata": self.metadata, "trials": rows}))
        with self.assertRaisesRegex(ValueError, "trial mapping"):
            self.score(allow_partial=True)

    def test_forged_seed_in_both_metadata_copies_is_rejected(self):
        changed = dict(self.metadata, seed=self.metadata["seed"] + 1)
        self.metadata_path.write_text(json.dumps(changed))
        self.answer_path.write_text(json.dumps({"metadata": changed, "trials": self.key_rows}))
        with self.assertRaisesRegex(ValueError, "nonofficial seed"):
            self.score(allow_partial=True)

    def test_answer_key_row_order_does_not_change_mapping(self):
        self.answer_path.write_text(json.dumps({"metadata": self.metadata, "trials": self.key_rows[::-1]}))
        self.assertTrue(self.score(allow_partial=True)["valid"])

    def test_nonstandard_json_nan_is_classified_as_malformed(self):
        rows = list(self.responses)
        rows[1] = self.response(self.ids["json_compact_canonical"], '{"value":NaN}')
        self.write_responses(rows)
        report = self.score(allow_partial=True)
        self.assertEqual(next(row["status"] for row in report["trial_results"] if row["trial_id"] == self.ids["json_compact_canonical"]), "malformed_json")


if __name__ == "__main__":
    unittest.main()
