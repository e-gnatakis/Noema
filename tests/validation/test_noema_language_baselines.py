import json
import subprocess
import sys
import unittest
from pathlib import Path

from tools.noema_language_metrics import measure_baselines

ROOT = Path(__file__).parents[2]
PILOT = json.loads((ROOT / "experiments/language/noema-language-pilot-0.1.json").read_text())
BASELINES = json.loads((ROOT / "experiments/language/noema-language-baselines-0.1.json").read_text())


class LanguageBaselineTests(unittest.TestCase):
    def test_all_pilot_cases_have_paired_english_json_and_noema(self):
        rows = measure_baselines(PILOT, BASELINES)
        self.assertEqual(len(rows), 8)
        self.assertEqual({row["case_id"] for row in rows}, {case["id"] for case in PILOT["cases"]})
        for row in rows:
            self.assertEqual(set(row["utf8_bytes"]), {
                "controlled_english", "json_compact_canonical", "noema_sx_0_2"
            })
            self.assertTrue(all(value > 0 for value in row["utf8_bytes"].values()))

    def test_json_input_is_structurally_distinct_from_semantic_target(self):
        for case in BASELINES["cases"]:
            with self.subTest(case=case["id"]):
                self.assertNotEqual(case["json_baseline"], case["gold"])
                self.assertEqual(case["gold"]["profile"], "NOEMA-SEMANTIC-TARGET/0.1")

    def test_missing_or_mismatched_case_fails_closed(self):
        broken = dict(BASELINES)
        broken["cases"] = BASELINES["cases"][:-1]
        with self.assertRaisesRegex(ValueError, "missing pilot cases"):
            measure_baselines(PILOT, broken)

    def test_noema_fixture_reference_must_match_case_id(self):
        broken = json.loads(json.dumps(BASELINES))
        broken["cases"][0]["noema_case_id"] = "P99_wrong"
        with self.assertRaisesRegex(ValueError, "different NOEMA fixture"):
            measure_baselines(PILOT, broken)


    def test_utf8_byte_measurements_are_stable_and_cli_runs(self):
        rows = measure_baselines(PILOT, BASELINES)
        totals = {
            key: sum(row["utf8_bytes"][key] for row in rows)
            for key in ("controlled_english", "json_compact_canonical", "noema_sx_0_2")
        }
        self.assertEqual(totals, {
            "controlled_english": 1708,
            "json_compact_canonical": 2705,
            "noema_sx_0_2": 2940,
        })
        result = subprocess.run(
            [sys.executable, str(ROOT / "tools/noema_language_metrics.py")],
            check=True, capture_output=True, text=True,
        )
        output = json.loads(result.stdout)
        self.assertEqual(output["unit"], "UTF-8 bytes")
        self.assertEqual(len(output["cases"]), 8)
        self.assertIn("tokenizer", output["token_counts"])


if __name__ == "__main__":
    unittest.main()
