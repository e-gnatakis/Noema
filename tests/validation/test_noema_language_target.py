import copy
import json
import unittest
from pathlib import Path

from tools.noema_language_target import validate_target

ROOT = Path(__file__).parents[2]
BASELINES = json.loads((ROOT / "experiments/language/noema-language-baselines-0.1.json").read_text())


class SemanticTargetValidationTests(unittest.TestCase):
    def test_all_eight_targets_validate(self):
        for case in BASELINES["cases"]:
            with self.subTest(case=case["id"]):
                result = validate_target(case["gold"])
                self.assertTrue(result["valid"])
                self.assertEqual(result["profile"], "NOEMA-SEMANTIC-TARGET/0.1")

    def test_target_is_not_the_json_input_encoding(self):
        for case in BASELINES["cases"]:
            with self.subTest(case=case["id"]):
                self.assertNotEqual(case["gold"], case["json_baseline"])


    def test_unsupported_target_fields_are_rejected(self):
        target = copy.deepcopy(BASELINES["cases"][0]["gold"])
        target["unreviewed_extra"] = True
        with self.assertRaisesRegex(ValueError, "unsupported root fields"):
            validate_target(target)
        target = copy.deepcopy(BASELINES["cases"][0]["gold"])
        target["records"][0]["unreviewed_extra"] = True
        with self.assertRaisesRegex(ValueError, "unsupported fields"):
            validate_target(target)

    def test_duplicate_item_definition_is_rejected(self):
        target = copy.deepcopy(BASELINES["cases"][0]["gold"])
        target["records"].append(copy.deepcopy(target["records"][0]))
        target["records"][-1]["act_id"] = "a2"
        with self.assertRaisesRegex(ValueError, "duplicate item"):
            validate_target(target)

    def test_report_cannot_transfer_authorship(self):
        target = copy.deepcopy(BASELINES["cases"][2]["gold"])
        target["records"][1]["author"] = "b"
        with self.assertRaisesRegex(ValueError, "changes item authorship"):
            validate_target(target)

    def test_unresolved_alternatives_cannot_be_collapsed(self):
        target = copy.deepcopy(BASELINES["cases"][3]["gold"])
        target["records"][0]["status_alternatives"] = ["pending_data"]
        with self.assertRaisesRegex(ValueError, "at least two distinct"):
            validate_target(target)

    def test_open_item_alternative_bundle_must_be_complete(self):
        target = copy.deepcopy(BASELINES["cases"][3]["gold"])
        del target["records"][0]["relation"]
        with self.assertRaisesRegex(ValueError, "require all fields"):
            validate_target(target)

    def test_open_item_rejects_alternatives_misplaced_in_proposition(self):
        target = copy.deepcopy(BASELINES["cases"][3]["gold"])
        record = target["records"][0]
        record["proposition"] = {
            "status_alternatives": ["pending_data", "contested"],
            "relation": {
                "predicate": "status",
                "alternatives": [
                    {"subject": "dispute", "object": "measure(r2)"},
                    {"subject": "measure(r2)", "object": "dispute"},
                ],
            },
        }
        del record["status_alternatives"]
        del record["relation"]
        del record["preferred_alternative"]
        with self.assertRaisesRegex(ValueError, "canonical predicate/roles"):
            validate_target(target)

    def test_open_item_role_maps_require_canonical_nested_expressions(self):
        target = copy.deepcopy(BASELINES["cases"][3]["gold"])
        target["records"][0]["relation"]["role_map_alternatives"][0]["object"] = {
            "predicate": "measure",
            "theme": "r2",
        }
        with self.assertRaisesRegex(ValueError, "exactly predicate and roles"):
            validate_target(target)


    def test_open_item_role_maps_detect_duplicates_independent_of_object_key_order(self):
        target = copy.deepcopy(BASELINES["cases"][3]["gold"])
        role_maps = target["records"][0]["relation"]["role_map_alternatives"]
        role_maps[1] = {
            "object": {
                "roles": {"theme": "r2"},
                "predicate": "measure",
            },
            "subject": "dispute",
        }
        with self.assertRaisesRegex(ValueError, "role-map alternatives must be distinct"):
            validate_target(target)

    def test_open_item_proposition_must_match_relation_name(self):
        target = copy.deepcopy(BASELINES["cases"][3]["gold"])
        target["records"][0]["proposition"]["relation"] = "cause"
        with self.assertRaisesRegex(ValueError, "same relation by name"):
            validate_target(target)

    def test_assertion_rejects_flattened_role_aliases(self):
        target = copy.deepcopy(BASELINES["cases"][2]["gold"])
        target["records"][0]["proposition"] = {"predicate": "reduce", "theme": "hf"}
        with self.assertRaisesRegex(ValueError, "canonical predicate/roles"):
            validate_target(target)

    def test_assertion_rejects_noncanonical_predicate_value_type(self):
        target = copy.deepcopy(BASELINES["cases"][2]["gold"])
        target["records"][0]["proposition"] = {
            "predicate": "reduce",
            "roles": {"theme": {"subject": "hf"}},
        }
        with self.assertRaisesRegex(ValueError, "exactly predicate and roles"):
            validate_target(target)

    def test_reply_must_match_prior_request_participants(self):
        target = copy.deepcopy(BASELINES["cases"][6]["gold"])
        target["records"][1]["in_reply_to"] = "q2"
        with self.assertRaisesRegex(ValueError, "does not match"):
            validate_target(target)

    def test_local_commitment_transitions_are_explicit(self):
        target = copy.deepcopy(BASELINES["cases"][5]["gold"])
        target["records"][2]["store"] = "shared"
        with self.assertRaisesRegex(ValueError, "local store"):
            validate_target(target)


    def test_observed_t00002_decoder_reconstructions_are_rejected(self):
        # These fixtures reproduce the corrected primary outputs observed from
        # Qwen/Gemini, Claude, and Grok in Blind Run 001 (T00002).
        qwen_gemini = {
            "profile": "NOEMA-SEMANTIC-TARGET/0.1",
            "participants": ["a"],
            "records": [
                {
                    "type": "open_item", "act_id": "act1", "speaker": "a",
                    "item": "i1", "author": "a",
                    "proposition": {
                        "predicate": "status",
                        "alternatives": [
                            {"subject": "i1", "object": "pending_data"},
                            {"subject": "i1", "object": "contested"}
                        ],
                        "preferred_alternative": None
                    }
                },
                {
                    "type": "assertion", "act_id": "act2", "speaker": "a",
                    "item": "i1", "author": "a",
                    "proposition": {
                        "predicate": "status_relation",
                        "alternatives": [
                            {"subject": "dispute", "object": "measuring r2"},
                            {"subject": "measuring r2", "object": "dispute"}
                        ],
                        "preferred_alternative": None
                    }
                }
            ]
        }
        claude = {
            "profile": "NOEMA-SEMANTIC-TARGET/0.1",
            "participants": ["a"],
            "records": [{
                "type": "open_item", "act_id": "act1", "speaker": "a",
                "item": "i1", "author": "a",
                "proposition": {
                    "status_alternatives": ["pending_data", "contested"],
                    "relation": {
                        "predicate": "status",
                        "alternatives": [
                            {"subject": "dispute", "object": "measuring r2"},
                            {"subject": "measuring r2", "object": "dispute"}
                        ],
                        "preferred_alternative": None
                    }
                }
            }]
        }
        grok = {
            "profile": "NOEMA-SEMANTIC-TARGET/0.1",
            "participants": ["a"],
            "records": [{
                "type": "open_item", "act_id": "i1", "speaker": "a",
                "item": "i1", "author": "a",
                "proposition": {
                    "status": {
                        "alternatives": ["pending_data", "contested"],
                        "preferred_alternative": None
                    },
                    "relation": {
                        "predicate": "status",
                        "arguments": ["dispute", "measuring r2"],
                        "role_assignments": [
                            {"subject": "dispute", "object": "measuring r2"},
                            {"subject": "measuring r2", "object": "dispute"}
                        ],
                        "preferred_alternative": None
                    }
                }
            }]
        }

        for model, target in (
            ("Qwen/Gemini", qwen_gemini),
            ("Claude", claude),
            ("Grok", grok),
        ):
            with self.subTest(model=model):
                with self.assertRaises(ValueError):
                    validate_target(target)

    def test_observed_t00004_decoder_reconstructions_are_rejected(self):
        # All four observed outputs preserved the report metadata but flattened
        # or renamed the proposition roles instead of using canonical roles.
        variants = {
            "Gemini": ("act_1", {"predicate": "reduced", "arguments": {"theme": "hf"}}),
            "Claude": ("act1", {"predicate": "reduced", "subject": "hf"}),
            "Grok": ("1", {"predicate": "reduced", "subject": "hf"}),
            "Qwen": ("act1", {"predicate": "reduced", "subject": "hf"}),
        }
        for model, (act_id, proposition) in variants.items():
            target = copy.deepcopy(BASELINES["cases"][2]["gold"])
            target["records"][0]["act_id"] = act_id
            target["records"][0]["proposition"] = proposition
            target["records"][1]["act_id"] = {
                "Gemini": "act_2", "Claude": "act2", "Grok": "2", "Qwen": "act2"
            }[model]
            with self.subTest(model=model):
                with self.assertRaisesRegex(ValueError, "canonical predicate/roles"):
                    validate_target(target)


if __name__ == "__main__":
    unittest.main()


class UnknownSourceIdentifierTests(unittest.TestCase):
    def test_multiple_records_can_preserve_absent_source_ids(self):
        target = {
            "profile": "NOEMA-SEMANTIC-TARGET/0.1",
            "participants": ["a"],
            "records": [
                {
                    "type": "assertion", "act_id": None, "speaker": "a",
                    "item": None, "author": "a",
                    "proposition": {
                        "predicate": "observe",
                        "roles": {
                            "event": {"predicate": "reduce", "roles": {"theme": "hf"}},
                            "scope": "r2",
                        },
                    },
                },
                {
                    "type": "open_item", "act_id": None, "speaker": "a",
                    "item": None, "author": "a",
                    "proposition": {
                        "relation": "cause",
                        "roles": {
                            "agent": "rp_new",
                            "effect": {
                                "predicate": "observe",
                                "roles": {
                                    "event": {"predicate": "reduce", "roles": {"theme": "hf"}},
                                    "scope": "r2",
                                },
                            },
                            "value": "unknown",
                        },
                    },
                },
            ],
        }
        self.assertTrue(validate_target(target)["valid"])

    def test_null_identifiers_are_not_duplicate_identifiers(self):
        target = {
            "profile": "NOEMA-SEMANTIC-TARGET/0.1",
            "participants": ["a"],
            "records": [
                {
                    "type": "assertion", "act_id": None, "speaker": "a",
                    "item": None, "author": "a",
                    "proposition": {"predicate": "experiment", "roles": {"run": "r2"}},
                },
                {
                    "type": "assertion", "act_id": None, "speaker": "a",
                    "item": None, "author": "a",
                    "proposition": {"predicate": "observe", "roles": {"theme": "hf"}},
                },
            ],
        }
        self.assertTrue(validate_target(target)["valid"])

    def test_empty_string_is_not_an_unknown_identifier(self):
        target = {
            "profile": "NOEMA-SEMANTIC-TARGET/0.1",
            "participants": ["a"],
            "records": [{
                "type": "assertion", "act_id": "", "speaker": "a",
                "item": None, "author": "a",
                "proposition": {"predicate": "observe", "roles": {"theme": "hf"}},
            }],
        }
        with self.assertRaisesRegex(ValueError, "act_id must be"):
            validate_target(target)

    def test_report_cannot_reference_an_item_without_a_source_identifier(self):
        target = {
            "profile": "NOEMA-SEMANTIC-TARGET/0.1",
            "participants": ["a", "b"],
            "records": [
                {
                    "type": "assertion", "act_id": None, "speaker": "a",
                    "item": None, "author": "a",
                    "proposition": {"predicate": "reduce", "roles": {"theme": "hf"}},
                },
                {
                    "type": "report", "act_id": None, "speaker": "b",
                    "item": None, "author": "a", "reporter": "b",
                    "endorsement": False, "verification": "unverified",
                },
            ],
        }
        with self.assertRaisesRegex(ValueError, "previously defined item"):
            validate_target(target)


class NestedAssertionRelationTests(unittest.TestCase):
    def test_incomplete_assertion_can_reference_nested_observed_event(self):
        observed = {
            "predicate": "observe",
            "roles": {
                "event": {"predicate": "reduce", "roles": {"theme": "hf"}},
                "scope": "r2",
            },
        }
        target = {
            "profile": "NOEMA-SEMANTIC-TARGET/0.1",
            "participants": ["a"],
            "records": [
                {
                    "type": "assertion", "act_id": None, "speaker": "a",
                    "item": None, "author": "a",
                    "proposition": {"predicate": "experiment", "roles": {"run": "r2"}},
                    "complete": False,
                    "relations": [{
                        "name": "magnitude",
                        "roles": {"theme": observed, "value": "unknown"},
                    }],
                },
            ],
        }
        self.assertTrue(validate_target(target)["valid"])

    def test_complete_must_be_boolean(self):
        target = {
            "profile": "NOEMA-SEMANTIC-TARGET/0.1",
            "participants": ["a"],
            "records": [{
                "type": "assertion", "act_id": None, "speaker": "a",
                "item": None, "author": "a",
                "proposition": {"predicate": "experiment", "roles": {"run": "r2"}},
                "complete": "no",
            }],
        }
        with self.assertRaisesRegex(ValueError, "complete must be boolean"):
            validate_target(target)

    def test_relation_must_have_exact_name_and_roles_shape(self):
        target = {
            "profile": "NOEMA-SEMANTIC-TARGET/0.1",
            "participants": ["a"],
            "records": [{
                "type": "assertion", "act_id": None, "speaker": "a",
                "item": None, "author": "a",
                "proposition": {"predicate": "experiment", "roles": {"run": "r2"}},
                "relations": [{"name": "magnitude", "theme": "hf", "value": "unknown"}],
            }],
        }
        with self.assertRaisesRegex(ValueError, "exactly name and roles"):
            validate_target(target)


    def test_open_item_cause_can_reference_nested_reduction_event(self):
        target = {
            "profile": "NOEMA-SEMANTIC-TARGET/0.1",
            "participants": ["a"],
            "records": [
                {
                    "type": "assertion", "act_id": None, "speaker": "a",
                    "item": None, "author": "a",
                    "proposition": {
                        "predicate": "observe",
                        "roles": {
                            "event": {"predicate": "reduce", "roles": {"theme": "hf"}},
                            "scope": "r2",
                        },
                    },
                },
                {
                    "type": "open_item", "act_id": None, "speaker": "a",
                    "item": None, "author": "a",
                    "proposition": {
                        "relation": "cause",
                        "roles": {
                            "agent": "rp_new",
                            "effect": {"predicate": "reduce", "roles": {"theme": "hf", "scope": "r2"}},
                            "value": "unknown",
                        },
                    },
                },
            ],
        }
        self.assertTrue(validate_target(target)["valid"])
