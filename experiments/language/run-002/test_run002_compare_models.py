"""Tests for cross-model Run 002 score comparison."""
import copy
import hashlib
import json
import unittest

from run002_compare_models import compare_reports, BATCH_PROFILE

FINGERPRINTS = {
    "instruction_sha256": "1" * 64,
    "packet_set_sha256": "2" * 64,
    "frozen_gold_sha256": "3" * 64,
    "representation_corpus_sha256": "4" * 64,
}


def make_report(model_id, statuses, exact_values, f1_values):
    rows = []
    mappings = [
        ("T1", "A1", 1, "controlled_english"),
        ("T2", "A2", 1, "controlled_english"),
        ("T3", "B1", 1, "noema_sx_0_2"),
        ("T4", "B2", 1, "noema_sx_0_2"),
    ]
    for trial_id, case_id, repetition, representation in mappings:
        status = statuses[trial_id]
        row = {
            "trial_id": trial_id, "case_id": case_id, "repetition": repetition,
            "representation": representation, "status": status,
        }
        if status == "scored":
            row.update({
                "exact_match": exact_values[trial_id],
                "precision": f1_values[trial_id],
                "recall": f1_values[trial_id],
                "f1": f1_values[trial_id],
            })
        rows.append(row)
    conditions = {"model_version": None, "decoding": {"interface": "web_ui", "settings_exposed": False}}
    return {
        "profile": BATCH_PROFILE,
        "execution_conditions": conditions,
        "execution_conditions_sha256": hashlib.sha256(json.dumps(conditions, sort_keys=True,
                      separators=(",", ":"), ensure_ascii=False).encode()).hexdigest(),
        "valid": True,
        "model_id": model_id,
        **FINGERPRINTS,
        "expected_trials": 4,
        "trial_results": rows,
    }


class Run002ModelComparisonTests(unittest.TestCase):
    def setUp(self):
        self.reports = [
            make_report(
                "claude",
                {"T1": "scored", "T2": "scored", "T3": "malformed_json", "T4": "missing"},
                {"T1": True, "T2": False},
                {"T1": 1.0, "T2": 0.5},
            ),
            make_report(
                "gemini",
                {"T1": "scored", "T2": "scored", "T3": "invalid_target", "T4": "missing"},
                {"T1": True, "T2": True},
                {"T1": 0.9, "T2": 0.7},
            ),
            make_report(
                "grok",
                {"T1": "scored", "T2": "scored", "T3": "scored", "T4": "missing"},
                {"T1": False, "T2": False, "T3": True},
                {"T1": 0.8, "T2": 0.4, "T3": 1.0},
            ),
        ]

    def test_comparison_checks_consensus_and_keeps_failures_visible(self):
        result = compare_reports(self.reports)
        english = result["cross_model"]["controlled_english"]
        self.assertEqual(english["scored_by_every_model"], 2)
        self.assertEqual(english["exact_match_disagreement_trials"], 2)
        sx = result["cross_model"]["noema_sx_0_2"]
        self.assertEqual(sx["scored_by_every_model"], 0)
        self.assertEqual(sx["partially_scored_trials"], 1)
        self.assertEqual(result["models"]["claude"]["noema_sx_0_2"]["malformed_json"], 1)
        self.assertFalse(result["semantic_equivalence_established"])

    def test_conditions_preserved_in_comparison(self):
        result = compare_reports(self.reports)
        self.assertEqual(result["execution_conditions_by_model"]["claude"]["execution_conditions"],
                         self.reports[0]["execution_conditions"])

    def test_tampered_conditions_rejected(self):
        reports = copy.deepcopy(self.reports)
        reports[1]["execution_conditions"]["decoding"]["effort"] = "high"
        with self.assertRaisesRegex(ValueError, "condition hash"):
            compare_reports(reports)

    def test_old_report_requires_regeneration(self):
        reports = copy.deepcopy(self.reports)
        reports[0]["profile"] = "NOEMA-RUN-002-BATCH-SCORE/0.1"
        with self.assertRaisesRegex(ValueError, "valid Run 002 batch-score report"):
            compare_reports(reports)

    def test_different_packet_set_is_rejected(self):
        reports = copy.deepcopy(self.reports)
        reports[1]["packet_set_sha256"] = "9" * 64
        with self.assertRaisesRegex(ValueError, "fingerprints"):
            compare_reports(reports)

    def test_duplicate_model_id_is_rejected(self):
        reports = copy.deepcopy(self.reports)
        reports[2]["model_id"] = "claude"
        with self.assertRaisesRegex(ValueError, "unique"):
            compare_reports(reports)

    def test_incomplete_trial_map_is_rejected(self):
        reports = copy.deepcopy(self.reports)
        reports[1]["trial_results"].pop()
        reports[1]["expected_trials"] = 3
        with self.assertRaisesRegex(ValueError, "trial-to-case"):
            compare_reports(reports)


if __name__ == "__main__":
    unittest.main()
