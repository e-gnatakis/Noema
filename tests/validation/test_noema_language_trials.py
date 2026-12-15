import json
import tempfile
import unittest
from pathlib import Path

from tools.noema_language_trials import build_trials, write_trials

ROOT = Path(__file__).parents[2]
PILOT = json.loads((ROOT / "experiments/language/noema-language-pilot-0.1.json").read_text())
BASELINES = json.loads((ROOT / "experiments/language/noema-language-baselines-0.1.json").read_text())


class BlindLanguageTrialTests(unittest.TestCase):
    def test_packets_are_blind_and_answer_key_is_separate(self):
        packets, key, metadata = build_trials(PILOT, BASELINES, repeats=1, seed=7)
        self.assertEqual(len(packets), 24)
        self.assertEqual(len(key), 24)
        self.assertEqual(metadata["trial_count"], 24)
        self.assertTrue(all(entry["gold"]["profile"] == "NOEMA-SEMANTIC-TARGET/0.1" for entry in key))
        self.assertTrue(all(
            BASELINES_CASE["json_baseline"] != BASELINES_CASE["gold"]
            for BASELINES_CASE in BASELINES["cases"]
        ))
        self.assertEqual(len({packet["trial_id"] for packet in packets}), 24)
        for packet in packets:
            self.assertEqual(set(packet), {"trial_id", "instruction", "message"})
            self.assertNotIn("gold", packet)
            self.assertNotIn("representation", packet)
            self.assertNotIn("case_id", packet)
        self.assertEqual(
            {entry["representation"] for entry in key},
            {"controlled_english", "json_compact_canonical", "noema_sx_0_2"},
        )

    def test_each_case_has_each_representation_for_each_repetition(self):
        _, key, metadata = build_trials(PILOT, BASELINES, repeats=3, seed=11)
        self.assertEqual(len(key), 8 * 3 * 3)
        for case in PILOT["cases"]:
            rows = [entry for entry in key if entry["case_id"] == case["id"]]
            self.assertEqual(len(rows), 9)
            self.assertEqual(
                {(row["repetition"], row["representation"]) for row in rows},
                {
                    (rep, representation)
                    for rep in (1, 2, 3)
                    for representation in (
                        "controlled_english", "json_compact_canonical", "noema_sx_0_2"
                    )
                },
            )
        self.assertEqual(metadata["repeats_per_case_per_representation"], 3)

    def test_seed_makes_trial_order_reproducible(self):
        first = build_trials(PILOT, BASELINES, repeats=2, seed=1234)
        second = build_trials(PILOT, BASELINES, repeats=2, seed=1234)
        self.assertEqual(first, second)

    def test_different_seeds_change_order_without_losing_trials(self):
        first_packets, first_key, _ = build_trials(PILOT, BASELINES, seed=1)
        second_packets, second_key, _ = build_trials(PILOT, BASELINES, seed=2)
        self.assertEqual(len(first_packets), len(second_packets))
        self.assertNotEqual(first_key, second_key)
        self.assertEqual(
            {packet["trial_id"] for packet in first_packets},
            {packet["trial_id"] for packet in second_packets},
        )

    def test_invalid_repeats_and_incomplete_pairings_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "positive integer"):
            build_trials(PILOT, BASELINES, repeats=0)
        broken = json.loads(json.dumps(BASELINES))
        broken["cases"].pop()
        with self.assertRaisesRegex(ValueError, "must match exactly"):
            build_trials(PILOT, broken)

    def test_output_files_keep_answer_key_separate(self):
        with tempfile.TemporaryDirectory() as directory:
            metadata = write_trials(PILOT, BASELINES, Path(directory), repeats=2, seed=99)
            packets_path = Path(directory) / "decoder_packets.jsonl"
            key_path = Path(directory) / "answer_key.json"
            self.assertTrue(packets_path.exists())
            self.assertTrue(key_path.exists())
            packets = [json.loads(line) for line in packets_path.read_text().splitlines()]
            key = json.loads(key_path.read_text())
            self.assertEqual(len(packets), 48)
            self.assertEqual(len(key["trials"]), 48)
            self.assertEqual(key["metadata"], metadata)
            self.assertTrue(all("gold" not in packet for packet in packets))


if __name__ == "__main__":
    unittest.main()
