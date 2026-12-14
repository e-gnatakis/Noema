import json
import unittest
from copy import deepcopy
from pathlib import Path

from validate_b11_candidates import (CandidateValidationError, load_fixture, load_registry, strict_json_loads, validate_a, validate_a_registry, validate_b, validate_b_registry, validate_c, validate_c_registry)


class B11CandidateABCValidationTests(unittest.TestCase):
    def test_candidate_a_graph(self):
        validate_a(load_fixture("candidate-a-graph.json"))

    def test_candidate_b_drs_updates_and_accessibility(self):
        validate_b(load_fixture("candidate-b-drs.json"))

    def test_candidate_c_typed_ast_references_and_semantics(self):
        validate_c(load_fixture("candidate-c-ast.json"))

    def test_graph_relations_are_driven_by_versioned_registry(self):
        registry = json.loads((Path(__file__).parent / "b11-candidate-a-relation-registry-v0.1.json").read_text(encoding="utf-8"))
        specs = {item["id"]: item for item in registry["relations"]}
        doc = load_fixture("candidate-a-graph.json")
        self.assertTrue({edge["relation"] for edge in doc["edges"]} <= set(specs))
        self.assertEqual(len(specs), len(registry["relations"]))
        for spec in registry["relations"]:
            self.assertTrue(spec["source_kinds"])
            self.assertTrue(spec["target_kinds"])
            self.assertEqual(spec["direction"], "source_to_target")

    def test_drs_predicates_are_driven_by_versioned_registry(self):
        registry = json.loads((Path(__file__).parent / "b11-candidate-b-predicate-registry-v0.1.json").read_text(encoding="utf-8"))
        specs = {item["id"]: item for item in registry["predicates"]}
        doc = load_fixture("candidate-b-drs.json")
        used = {condition["predicate"] for update in doc["updates"] for condition in update["conditions"]}
        self.assertTrue(used <= set(specs))
        for predicate in used:
            spec = specs[predicate]
            self.assertEqual(spec["arity"], len(spec["signature"]))
        validate_b(doc)

    def test_drs_rejects_predicate_missing_from_registry(self):
        doc = load_fixture("candidate-b-drs.json")
        doc["updates"][0]["conditions"][0]["predicate"] = "unregistered_predicate"
        with self.assertRaises(CandidateValidationError):
            validate_b(doc)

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

    def test_a_rejects_unknown_top_level_field(self):
        doc = load_fixture("candidate-a-graph.json")
        doc["unexpected"] = True
        with self.assertRaises(CandidateValidationError):
            validate_a(doc)

    def test_a_rejects_unknown_nested_node_field(self):
        doc = load_fixture("candidate-a-graph.json")
        doc["nodes"][0]["unexpected"] = "not allowed"
        with self.assertRaises(CandidateValidationError):
            validate_a(doc)

    def test_a_rejects_missing_required_edge_field(self):
        doc = load_fixture("candidate-a-graph.json")
        del doc["edges"][0]["asserted_at_turn"]
        with self.assertRaises(CandidateValidationError):
            validate_a(doc)

    def test_a_registry_rejects_unknown_fields_and_duplicate_ids(self):
        registry = load_registry("b11-candidate-a-relation-registry-v0.1.json")
        unknown = deepcopy(registry)
        unknown["unexpected"] = True
        with self.assertRaises(CandidateValidationError):
            validate_a_registry(unknown)
        duplicate = deepcopy(registry)
        duplicate["relations"].append(deepcopy(duplicate["relations"][0]))
        with self.assertRaises(CandidateValidationError):
            validate_a_registry(duplicate)

    def test_b_registry_checks_declared_arity_for_every_predicate(self):
        registry = load_registry("b11-candidate-b-predicate-registry-v0.1.json")
        registry["predicates"][-1]["arity"] += 1
        with self.assertRaises(CandidateValidationError):
            validate_b_registry(registry)

    def test_b_rejects_unknown_nested_condition_field(self):
        doc = load_fixture("candidate-b-drs.json")
        doc["updates"][0]["conditions"][0]["unexpected"] = "not allowed"
        with self.assertRaises(CandidateValidationError):
            validate_b(doc)

    def test_b_rejects_non_contract_alternative_readings(self):
        doc = load_fixture("candidate-b-drs.json")
        doc["updates"][2]["alternatives"][0]["readings"] = [
            "other_runs_checked", "other_runs_not_checked"
        ]
        with self.assertRaises(CandidateValidationError):
            validate_b(doc)

    def test_c_rejects_unknown_top_level_and_nested_fields(self):
        doc = load_fixture("candidate-c-ast.json")
        doc["unexpected"] = True
        with self.assertRaises(CandidateValidationError):
            validate_c(doc)
        doc = load_fixture("candidate-c-ast.json")
        doc["turns"][0]["act"]["content"]["unexpected"] = "not allowed"
        with self.assertRaises(CandidateValidationError):
            validate_c(doc)

    def test_c_rejects_missing_required_typed_node_field(self):
        doc = load_fixture("candidate-c-ast.json")
        del doc["turns"][2]["act"]["replacement"]["evidence_status"]
        with self.assertRaises(CandidateValidationError):
            validate_c(doc)

    def test_c_rejects_wrong_existing_node_reference_type(self):
        doc = load_fixture("candidate-c-ast.json")
        doc["turns"][2]["additional_content"]["effect_ref"]["node_ref"] = (
            "c_incomplete_export_qualification"
        )
        with self.assertRaises(CandidateValidationError):
            validate_c(doc)

    def test_c_registry_rejects_unknown_type_and_duplicate_ids(self):
        registry = load_registry("b11-candidate-c-type-registry-v0.1.json")
        unknown = deepcopy(registry)
        unknown["types"][0]["unexpected"] = True
        with self.assertRaises(CandidateValidationError):
            validate_c_registry(unknown)
        duplicate = deepcopy(registry)
        duplicate["types"].append(deepcopy(duplicate["types"][0]))
        with self.assertRaises(CandidateValidationError):
            validate_c_registry(duplicate)

    def test_strict_json_loader_rejects_duplicate_keys_and_nan(self):
        with self.assertRaises(CandidateValidationError):
            strict_json_loads('{"x": 1, "x": 2}')
        with self.assertRaises(CandidateValidationError):
            strict_json_loads('{"x": NaN}')

    def test_c_rejects_wrong_constructor_field_value_type(self):
        doc = load_fixture("candidate-c-ast.json")
        doc["turns"][1]["act"]["additional_content"]["value"] = "false"
        with self.assertRaises(CandidateValidationError):
            validate_c(doc)

    def test_c_registry_requires_field_types_for_every_field(self):
        registry = load_registry("b11-candidate-c-type-registry-v0.1.json")
        registry["types"][0]["field_types"].pop(next(iter(registry["types"][0]["field_types"])))
        with self.assertRaises(CandidateValidationError):
            validate_c_registry(registry)

    def test_b_rejects_unregistered_referent_kind(self):
        doc = load_fixture("candidate-b-drs.json")
        doc["updates"][0]["introduced_referents"][0]["kind"] = "unregistered_kind"
        with self.assertRaises(CandidateValidationError):
            validate_b(doc)

    def test_b_registry_rejects_predicate_kind_missing_from_vocabulary(self):
        registry = load_registry("b11-candidate-b-predicate-registry-v0.1.json")
        registry["referent_kinds"].remove("participant")
        with self.assertRaises(CandidateValidationError):
            validate_b_registry(registry)

    def test_c_rejects_wrong_optional_child_type(self):
        doc = load_fixture("candidate-c-ast.json")
        doc["turns"][0]["act"]["content"]["effect"]["scope"] = {
            "type": "TestRun", "id": "staging"
        }
        with self.assertRaises(CandidateValidationError):
            validate_c(doc)

    def test_graph_rejects_unregistered_node_kind(self):
        doc = load_fixture("candidate-a-graph.json")
        doc["nodes"][0]["kind"] = "unregistered_semantic_kind"
        with self.assertRaises(CandidateValidationError):
            validate_a(doc)

    def test_a_registry_rejects_unregistered_endpoint_kind(self):
        registry = load_registry("b11-candidate-a-relation-registry-v0.1.json")
        registry["relations"][0]["source_kinds"].append("unregistered_semantic_kind")
        with self.assertRaises(CandidateValidationError):
            validate_a_registry(registry)

    def test_b_registry_rejects_non_array_predicate_signature(self):
        registry = load_registry("b11-candidate-b-predicate-registry-v0.1.json")
        for malformed in (None, {"position": 1}):
            candidate = deepcopy(registry)
            candidate["predicates"][0]["signature"] = malformed
            with self.assertRaises(CandidateValidationError):
                validate_b_registry(candidate)


if __name__ == "__main__":
    unittest.main()
