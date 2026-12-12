import unittest

from validate_b11_candidates import CandidateValidationError, load_fixture, validate_a, validate_b, validate_c


class B11CandidateABCValidationTests(unittest.TestCase):
    def test_candidate_a_graph(self):
        validate_a(load_fixture("candidate-a-graph.json"))

    def test_candidate_b_drs_updates_and_accessibility(self):
        validate_b(load_fixture("candidate-b-drs.json"))

    def test_candidate_c_typed_ast_references_and_semantics(self):
        validate_c(load_fixture("candidate-c-ast.json"))

    def test_graph_rejects_undeclared_edge_target(self):
        doc = load_fixture("candidate-a-graph.json")
        doc["edges"][0]["target_id"] = "missing_node"
        with self.assertRaises(CandidateValidationError):
            validate_a(doc)

    def test_drs_rejects_inaccessible_referent(self):
        doc = load_fixture("candidate-b-drs.json")
        doc["updates"][1]["conditions"][0]["arguments"][0] = {"referent_id": "r_missing"}
        with self.assertRaises(CandidateValidationError):
            validate_b(doc)

    def test_ast_rejects_unresolved_node_reference(self):
        doc = load_fixture("candidate-c-ast.json")
        doc["turns"][3]["act"]["current_claim_ref"] = {"node_ref": "missing_node"}
        with self.assertRaises(CandidateValidationError):
            validate_c(doc)


if __name__ == "__main__":
    unittest.main()
