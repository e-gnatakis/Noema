import unittest

from validate_b11_candidates import CandidateValidationError, load_fixture, validate_a, validate_b, validate_c


class B11CandidateABCValidationTests(unittest.TestCase):
    def test_candidate_a_graph(self):
        validate_a(load_fixture("candidate-a-graph.json"))

    def test_candidate_b_drs_updates_and_accessibility(self):
        validate_b(load_fixture("candidate-b-drs.json"))

    def test_candidate_c_typed_ast_references_and_semantics(self):
        validate_c(load_fixture("candidate-c-ast.json"))

    def test_graph_rejects_wrong_measurement_alternative_target(self):
        doc = load_fixture("candidate-a-graph.json")
        doc["alternatives"][-1]["target_id"] = "status_1"
        with self.assertRaises(CandidateValidationError):
            validate_a(doc)

    def test_graph_rejects_incompatible_edge_kinds(self):
        doc = load_fixture("candidate-a-graph.json")
        doc["edges"][0]["target_id"] = "telemetry"
        with self.assertRaises(CandidateValidationError):
            validate_a(doc)

    def test_graph_rejects_undeclared_edge_target(self):
        doc = load_fixture("candidate-a-graph.json")
        doc["edges"][0]["target_id"] = "missing_node"
        with self.assertRaises(CandidateValidationError):
            validate_a(doc)

    def test_drs_rejects_wrong_measurement_alternative_target(self):
        doc = load_fixture("candidate-b-drs.json")
        alt = next(a for u in doc["updates"] for a in u["alternatives"] if a["id"] == "alt_measurement_target")
        alt["target_referent_id"] = "r_status1"
        with self.assertRaises(CandidateValidationError):
            validate_b(doc)

    def test_drs_rejects_predicate_arity_mismatch(self):
        doc = load_fixture("candidate-b-drs.json")
        doc["updates"][0]["conditions"][0]["arguments"].append({"literal": "extra"})
        with self.assertRaises(CandidateValidationError):
            validate_b(doc)

    def test_drs_rejects_non_scalar_literal(self):
        doc = load_fixture("candidate-b-drs.json")
        condition = next(c for u in doc["updates"] for c in u["conditions"] if c["predicate"] == "self_reports")
        condition["arguments"][1] = {"literal": ["telemetry_checked"]}
        with self.assertRaises(CandidateValidationError):
            validate_b(doc)

    def test_drs_rejects_inaccessible_referent(self):
        doc = load_fixture("candidate-b-drs.json")
        doc["updates"][1]["conditions"][0]["arguments"][0] = {"referent_id": "r_missing"}
        with self.assertRaises(CandidateValidationError):
            validate_b(doc)

    def test_ast_rejects_wrong_alternative_target_type(self):
        doc = load_fixture("candidate-c-ast.json")
        doc["unresolved_alternatives"][-1]["target_ref"] = {"node_ref": "c_attributed_disputed_status"}
        with self.assertRaises(CandidateValidationError):
            validate_c(doc)

    def test_ast_rejects_unresolved_node_reference(self):
        doc = load_fixture("candidate-c-ast.json")
        doc["turns"][3]["act"]["current_claim_ref"] = {"node_ref": "missing_node"}
        with self.assertRaises(CandidateValidationError):
            validate_c(doc)


if __name__ == "__main__":
    unittest.main()
