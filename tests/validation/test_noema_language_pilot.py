import json
import unittest
from pathlib import Path

from tools.noema_sx02_validate import parse, validate
from tools.noema_sx02_lexicon import validate_lexicon

ROOT = Path(__file__).parents[2]
CORPUS = json.loads((ROOT / "experiments/language/noema-language-pilot-0.1.json").read_text())
LEXICON = json.loads((ROOT / "lexicons/net_ops_02.json").read_text())


class LanguagePilotTests(unittest.TestCase):
    def test_every_pilot_message_parses_and_validates(self):
        self.assertEqual(CORPUS["profile"], "NOEMA-LANGUAGE-PILOT/0.1")
        self.assertEqual(CORPUS["status"], "experimental")
        self.assertGreaterEqual(len(CORPUS["cases"]), 8)
        seen = set()
        for case in CORPUS["cases"]:
            with self.subTest(case=case["id"]):
                self.assertNotIn(case["id"], seen)
                seen.add(case["id"])
                tree = parse(case["frame"])
                result = validate(tree)
                lexical = validate_lexicon(tree, LEXICON)
                self.assertGreater(result["acts"], 0)
                self.assertEqual(lexical["registry_id"], "net_ops_02")
                self.assertTrue(case["checks"])

    def test_pilot_covers_distinct_epistemic_and_discourse_features(self):
        ids = {case["id"] for case in CORPUS["cases"]}
        self.assertTrue({
            "P01_assertion_with_scope",
            "P02_unknown_causal_value",
            "P03_report_without_endorsement",
            "P04_unresolved_alternatives_and_role_maps",
            "P05_incomplete_export_and_unknown_magnitude",
            "P06_local_commitment_transition",
            "P07_explicit_request_reply_correlation",
            "P08_qualification_with_unknown_type",
        }.issubset(ids))


if __name__ == "__main__":
    unittest.main()
