import json
import unittest
from pathlib import Path

from tools.noema_sx02_lexicon import LexiconValidationError, validate_lexicon
from tools.noema_sx02_validate import parse

REGISTRY = json.loads((Path(__file__).parents[2] / "lexicons" / "net_ops_02.json").read_text())

def frame(body):
    return parse(f"""(frame (profile NOEMA-SX/0.2) (context n1) (message m1)
      (participants a) (lexicon net_ops_02)
      (acts (act a1 (speaker a) (op ASSERT) (item #i) (author a)
        (body {body}))))""")

class LexiconTests(unittest.TestCase):
    def test_known_predicate_and_relation_are_accepted(self):
        result = validate_lexicon(frame("(pred reduce (theme hf) (scope stg)) (rel cause (agent rp_new) (effect #i))"), REGISTRY)
        self.assertEqual(result["expressions_checked"], 2)

    def test_unknown_function_rejected(self):
        with self.assertRaisesRegex(LexiconValidationError, "undeclared function"):
            validate_lexicon(frame("(pred teleport (theme hf))"), REGISTRY)

    def test_unknown_relation_rejected(self):
        with self.assertRaisesRegex(LexiconValidationError, "undeclared relation"):
            validate_lexicon(frame("(rel enables (agent hf) (effect #i))"), REGISTRY)

    def test_unknown_predicate_role_rejected(self):
        with self.assertRaisesRegex(LexiconValidationError, "undeclared role"):
            validate_lexicon(frame("(pred reduce (patient hf))"), REGISTRY)

    def test_missing_required_predicate_role_rejected(self):
        with self.assertRaisesRegex(LexiconValidationError, "missing role"):
            validate_lexicon(frame("(pred reduce (scope stg))"), REGISTRY)

    def test_missing_required_relation_role_rejected(self):
        with self.assertRaisesRegex(LexiconValidationError, "missing role"):
            validate_lexicon(frame("(rel cause (agent rp_new))"), REGISTRY)

    def test_undeclared_concept_rejected(self):
        with self.assertRaisesRegex(LexiconValidationError, "undeclared lexical atom"):
            validate_lexicon(frame("(pred reduce (theme unknown_concept))"), REGISTRY)

    def test_registry_mismatch_rejected(self):
        with self.assertRaisesRegex(LexiconValidationError, "ID does not match"):
            validate_lexicon(frame("(pred reduce (theme hf))"), {**REGISTRY, "registry_id": "other"})

    def test_ambiguous_role_maps_are_preserved_and_checked(self):
        body = """(rel status (value (alt pending_data contested))
          (role_map (alt
            (map (subject dispute) (object (pred measure (theme r2))))
            (map (subject (pred measure (theme r2))) (object dispute)))))"""
        result = validate_lexicon(frame(body), REGISTRY)
        self.assertEqual(result["expressions_checked"], 1)

    def test_invalid_role_map_is_rejected(self):
        body = "(rel status (role_map (alt (map (agent dispute) (object measurement)) (map (subject dispute) (object measurement)))))"
        with self.assertRaisesRegex(LexiconValidationError, "undeclared role"):
            validate_lexicon(frame(body), REGISTRY)

if __name__ == "__main__":
    unittest.main()
