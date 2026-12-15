import json
import unittest
from pathlib import Path

from tools.noema_sx02_lexicon import LexiconValidationError, validate_lexicon
from tools.noema_sx02_validate import parse, validate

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




    def test_wrong_argument_type_rejected(self):
        with self.assertRaisesRegex(LexiconValidationError, "expected type"):
            validate_lexicon(frame("(pred reduce (theme #item))"), REGISTRY)

    def test_wrong_scope_type_rejected(self):
        with self.assertRaisesRegex(LexiconValidationError, "expected type"):
            validate_lexicon(frame("(pred exp (run hf))"), REGISTRY)

    def test_registry_rejects_missing_categories(self):
        bad = {**REGISTRY, "entries": {"concepts": []}}
        with self.assertRaisesRegex(LexiconValidationError, "must define concepts"):
            validate_lexicon(frame("(pred reduce (theme hf))"), bad)

    def test_registry_rejects_duplicate_concepts(self):
        entries = {**REGISTRY["entries"], "concepts": ["hf", "hf"]}
        bad = {**REGISTRY, "entries": entries}
        with self.assertRaisesRegex(LexiconValidationError, "duplicate entries"):
            validate_lexicon(frame("(pred reduce (theme hf))"), bad)

    def test_registry_rejects_invalid_role_modes(self):
        functions = {**REGISTRY["entries"]["functions"],
            "reduce": {"roles": {"theme": "sometimes"}}}
        entries = {**REGISTRY["entries"], "functions": functions}
        bad = {**REGISTRY, "entries": entries}
        with self.assertRaisesRegex(LexiconValidationError, "invalid role declaration"):
            validate_lexicon(frame("(pred reduce (theme hf))"), bad)

    def test_noema_001_import_example_passes_full_preflight_and_lexicon(self):
        source = """
        (frame (profile NOEMA-SX/0.2) (context n001) (message msg_001)
          (participants a b c) (lexicon net_ops_02)
          (acts
            (act act_a01 (speaker a) (op ASSERT) (item #c1) (author a)
              (body (pred reduce (theme hf) (scope stg))
                    (rel cause (agent rp_new) (effect #c1))))
            (act act_b01 (speaker b) (op REPORT) (item #c1) (author a)
              (reporter b) (endorse no) (verify unverified))
            (act act_c01 (speaker c) (op ASSERT) (item #c2) (author c)
              (body (pred obs (event (pred reduce (theme hf))) (scope r2))))
            (act act_c02 (speaker c) (op OPEN) (item #c3) (author c)
              (body (rel cause (agent rp_new) (effect #c2) (value unknown))))
            (act act_c03 (speaker c) (op ASSERT) (item #c4) (author c)
              (body (pred exp (run r2)) (complete no)
                    (rel magnitude (theme #c2) (value unknown))))
            (act act_a02 (speaker a) (op ADOPT) (item #c2) (store local))
            (act act_a03 (speaker a) (op SUPERSEDE) (from #c1) (to #c2)
              (store local) (retain #c1))
            (act act_a04 (speaker a) (op OPEN) (item #c5) (author a)
              (body (rel status (value (alt pending_data contested))
                (role_map (alt
                  (map (subject dispute) (object (pred measure (theme r2))))
                  (map (subject (pred measure (theme r2))) (object dispute)))))))
            (act act_a05 (speaker a) (op OPEN) (item #c6) (author a)
              (body (rel target (arg measurement) (arg_role underspecified)
                (value (alt magnitude broad_status)))))
            (act act_b02 (speaker b) (op REPORT) (item #c2) (author c)
              (reporter b) (endorse no) (verify unverified)
              (qualify (by #c4) (to #c2) (direction qualifier_to_host)
                (type not_asserted) (modifies not_asserted)))))
        """
        result = validate(parse(source), lexicon_registry=REGISTRY)
        self.assertEqual(result["acts"], 10)
        self.assertEqual(result["lexicon_validation"]["registry_id"], "net_ops_02")

if __name__ == "__main__":
    unittest.main()
