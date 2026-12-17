"""Tests for Run 002 blind packet generation and answer-key isolation."""
import copy
import json
import tempfile
import unittest
from pathlib import Path

from run002_trials import INSTRUCTION, REPRESENTATIONS, build_trials, write_trials

RUN002_DIR = Path(__file__).parent
CORPUS = json.loads((RUN002_DIR / "representations-0.1.json").read_text(encoding="utf-8"))
GOLD = json.loads((RUN002_DIR / "gold-targets-0.1.json").read_text(encoding="utf-8"))


class Run002TrialGenerationTests(unittest.TestCase):
    def test_one_repetition_generates_thirty_blind_packets(self):
        packets, key, metadata = build_trials(CORPUS, GOLD, RUN002_DIR, repeats=1, seed=20261217)
        self.assertEqual(len(packets), 30)
        self.assertEqual(len(key), 30)
        self.assertEqual(metadata["case_count"], 10)
        self.assertEqual(metadata["representation_count"], 3)
        self.assertEqual(metadata["trial_count"], 30)

    def test_decoder_packets_expose_only_trial_id_instruction_and_message(self):
        packets, _, _ = build_trials(CORPUS, GOLD, RUN002_DIR, repeats=1, seed=7)
        for packet in packets:
            self.assertEqual(set(packet), {"trial_id", "instruction", "message"})
            self.assertEqual(packet["instruction"], INSTRUCTION)
            self.assertNotIn("case_id", packet)
            self.assertNotIn("representation", packet)
            self.assertNotIn("gold", packet)
            self.assertTrue(packet["message"])

    def test_answer_key_has_exact_case_representation_coverage(self):
        _, key, _ = build_trials(CORPUS, GOLD, RUN002_DIR, repeats=1, seed=7)
        observed = {(row["case_id"], row["representation"], row["repetition"]) for row in key}
        expected = {
            (case["id"], representation, 1)
            for case in CORPUS["cases"]
            for representation in REPRESENTATIONS
        }
        self.assertEqual(observed, expected)
        self.assertEqual(len({row["trial_id"] for row in key}), 30)

    def test_metadata_contains_reproducibility_hashes(self):
        _, _, metadata = build_trials(CORPUS, GOLD, RUN002_DIR, repeats=1, seed=7)
        for key in ("instruction_sha256", "representation_corpus_sha256", "frozen_gold_sha256"):
            self.assertRegex(metadata[key], r"^[0-9a-f]{64}$")

    def test_seed_reproduces_packet_and_key_order(self):
        first = build_trials(CORPUS, GOLD, RUN002_DIR, repeats=1, seed=99)
        second = build_trials(CORPUS, GOLD, RUN002_DIR, repeats=1, seed=99)
        self.assertEqual(first, second)

    def test_two_repetitions_generate_sixty_packets(self):
        packets, key, metadata = build_trials(CORPUS, GOLD, RUN002_DIR, repeats=2, seed=99)
        self.assertEqual(len(packets), 60)
        self.assertEqual(len(key), 60)
        self.assertEqual(metadata["repeats_per_case_per_representation"], 2)

    def test_unfrozen_gold_is_rejected(self):
        draft = copy.deepcopy(GOLD)
        draft["status"] = "draft_not_frozen"
        with self.assertRaisesRegex(ValueError, "must be frozen"):
            build_trials(CORPUS, draft, RUN002_DIR)

    def test_case_set_mismatch_is_rejected(self):
        corpus = copy.deepcopy(CORPUS)
        corpus["cases"].pop()
        with self.assertRaisesRegex(ValueError, "IDs must match"):
            build_trials(corpus, GOLD, RUN002_DIR)

    def test_duplicate_case_ids_are_rejected(self):
        corpus = copy.deepcopy(CORPUS)
        corpus["cases"].append(copy.deepcopy(corpus["cases"][0]))
        with self.assertRaisesRegex(ValueError, "unique"):
            build_trials(corpus, GOLD, RUN002_DIR)

    def test_json_input_cannot_be_gold_target_copy(self):
        corpus = copy.deepcopy(CORPUS)
        corpus["cases"][0]["json_baseline"] = copy.deepcopy(GOLD["cases"][0]["target"])
        with self.assertRaisesRegex(ValueError, "must not equal"):
            build_trials(corpus, GOLD, RUN002_DIR)

    def test_write_trials_creates_separate_packet_and_answer_key_files(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir)
            metadata = write_trials(CORPUS, GOLD, RUN002_DIR, output, repeats=1, seed=123)
            packets = [json.loads(line) for line in (output / "decoder_packets.jsonl").read_text().splitlines()]
            answer = json.loads((output / "answer_key.json").read_text())
            trial_metadata = json.loads((output / "trial_metadata.json").read_text())
            self.assertEqual(len(packets), 30)
            self.assertEqual(len(answer["trials"]), 30)
            self.assertEqual(metadata, trial_metadata)
            self.assertEqual(answer["metadata"], metadata)


if __name__ == "__main__":
    unittest.main()
