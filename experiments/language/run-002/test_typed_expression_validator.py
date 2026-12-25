"""Unit tests for the Run 002 experimental typed-expression validator."""
import math
import unittest

from typed_expression_validator import MAX_NESTING_DEPTH, validate_expression


def proposition(predicate="reduce", **roles):
    defaults = {"reduce": {"theme": "hf"}, "magnitude": {"theme": "hf", "value": "unknown"},
                "ran": {"experiment": "exp-1", "run": "run-1"}}
    return {"kind": "proposition", "predicate": predicate, "roles": roles or defaults[predicate]}


def event(theme="hf", scope=None):
    roles = {"theme": theme}
    if scope is not None:
        roles["scope"] = scope
    return {"kind": "event_description", "satisfies": proposition("reduce", **roles)}


def observation(observer="a", observed=None, scope=None):
    node = {"kind": "observation_act_description", "observer": observer, "observed": observed or event()}
    if scope is not None:
        node["scope"] = scope
    return node


class PropositionTests(unittest.TestCase):
    def test_reduce_minimal_and_scope(self):
        validate_expression(proposition())
        validate_expression(proposition("reduce", theme="hf", scope="r2"))

    def test_magnitude_and_ran(self):
        validate_expression(proposition("magnitude"))
        validate_expression(proposition("ran"))

    def test_alarm_event_type_predicate(self):
        alarm_event = {"kind": "event_description",
                       "satisfies": proposition("alarm", type="alarm_z")}
        validate_expression(alarm_event)
        validate_expression({"kind": "causal_relation", "cause": event(),
                             "effect": alarm_event})
        with self.assertRaises(ValueError):
            validate_expression(proposition("alarm", type=""))

    def test_ran_requires_experiment_and_run_roles(self):
        for roles in ({"experiment": "e"}, {"run": "r2"}, {"experiment": "e", "scope": "r2"}):
            with self.subTest(roles=roles), self.assertRaises(ValueError):
                validate_expression(proposition("ran", **roles))

    def test_nested_event_theme(self):
        validate_expression(proposition("magnitude", theme=event(), value={"kind": "quantity", "value": 3, "unit": "units"}))

    def test_unknown_predicate_rejected(self):
        with self.assertRaises(ValueError):
            validate_expression(proposition("invented", theme="x"))

    def test_missing_and_extra_roles_rejected(self):
        cases = [
            {"kind": "proposition", "predicate": "reduce", "roles": {}},
            proposition("reduce", theme="hf", scope="r1", agent="a"),
        ]
        for expr in cases:
            with self.assertRaises(ValueError):
                validate_expression(expr)

    def test_invalid_role_value_rejected(self):
        for value in (None, [], {}, {"kind": "unknown_node"}):
            with self.assertRaises(ValueError):
                validate_expression(proposition("reduce", theme=value))


class EventAndObservationTests(unittest.TestCase):
    def test_event_as_causal_source(self):
        validate_expression({"kind": "causal_relation", "cause": event(),
                             "effect": {"kind": "concept", "value": "alarm_z"}})

    def test_observation_as_causal_source(self):
        validate_expression({"kind": "causal_relation", "cause": observation(),
                             "effect": {"kind": "concept", "value": "alarm_z"}})

    def test_causal_effect_accepts_event_description(self):
        validate_expression({"kind": "causal_relation", "cause": event(), "effect": event()})

    def test_causal_effect_rejects_untyped_or_wrong_node(self):
        for effect in ("alarm_z", proposition(), {"kind": "concept", "value": ""}):
            with self.subTest(effect=effect), self.assertRaises(ValueError):
                validate_expression({"kind": "causal_relation", "cause": event(), "effect": effect})

    def test_proposition_rejected_as_cause(self):
        with self.assertRaises(ValueError):
            validate_expression({"kind": "causal_relation", "cause": proposition(),
                                 "effect": {"kind": "concept", "value": "alarm_z"}})

    def test_communicative_act_rejected_as_cause(self):
        act = {"kind": "communicative_act", "act": "assert", "speaker": "a", "content": proposition()}
        with self.assertRaises(ValueError):
            validate_expression({"kind": "causal_relation", "cause": act,
                                 "effect": {"kind": "concept", "value": "alarm_z"}})

    def test_event_and_observation_scopes_remain_separate(self):
        expr = {"kind": "causal_relation",
                "cause": observation(observed=event(scope="r2"), scope="r1"),
                "effect": {"kind": "concept", "value": "alarm_z"}}
        validate_expression(expr)
        self.assertEqual(expr["cause"]["observed"]["satisfies"]["roles"]["scope"], "r2")
        self.assertEqual(expr["cause"]["scope"], "r1")

    def test_event_description_has_no_identity_field(self):
        expr = event()
        expr["id"] = "event-1"
        with self.assertRaises(ValueError):
            validate_expression(expr)


class IdentityAndQuantityTests(unittest.TestCase):
    def test_source_item_reference(self):
        validate_expression({"kind": "item_reference", "id": "source-item-7"})

    def test_missing_or_empty_item_reference_rejected(self):
        for node in ({"kind": "item_reference", "id": ""}, {"kind": "item_reference", "id": None}):
            with self.assertRaises(ValueError):
                validate_expression(node)

    def test_unknown_value_is_not_identity(self):
        validate_expression(proposition("magnitude", theme={"kind": "item_reference", "id": "item-7"}, value="unknown"))

    def test_quantity_and_event_without_item_reference(self):
        validate_expression(proposition("magnitude", theme=event(), value={"kind": "quantity", "value": 3, "unit": "units"}))

    def test_quantity_accepts_finite_numbers(self):
        for number in (0, 3, -2, 1.25):
            validate_expression({"kind": "quantity", "value": number, "unit": "opaque"})

    def test_quantity_rejects_bad_values(self):
        for number in (True, False, math.nan, math.inf, -math.inf, "3", None):
            with self.subTest(number=number), self.assertRaises(ValueError):
                validate_expression({"kind": "quantity", "value": number, "unit": "units"})

    def test_quantity_rejects_bad_unit_and_extra_fields(self):
        for node in ({"kind": "quantity", "value": 3, "unit": ""},
                     {"kind": "quantity", "value": 3, "unit": "u", "scale": 2}):
            with self.assertRaises(ValueError):
                validate_expression(node)


class CommunicativeAndOpenItemTests(unittest.TestCase):
    def test_communicative_act_complete_omitted_true_false(self):
        base = {"kind": "communicative_act", "act": "assert", "speaker": "a", "content": proposition()}
        validate_expression(base)
        validate_expression({**base, "complete": True})
        validate_expression({**base, "complete": False})

    def test_communicative_act_complete_requires_boolean(self):
        base = {"kind": "communicative_act", "act": "assert", "speaker": "a", "content": proposition()}
        for value in ("false", "no", 0, None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_expression({**base, "complete": value})

    def test_open_item_with_both_truth_alternatives(self):
        validate_expression({"kind": "open_item", "speaker": "a", "content": proposition(),
                             "truth_alternatives": [True, False], "preferred_alternative": None})

    def test_open_item_rejects_duplicate_or_non_boolean_or_short_alternatives(self):
        base = {"kind": "open_item", "speaker": "a", "content": proposition(),
                "truth_alternatives": [True, False], "preferred_alternative": None}
        for values in ([True, True], [True], [True, "false"], [1, 0], "both"):
            with self.subTest(values=values), self.assertRaises(ValueError):
                validate_expression({**base, "truth_alternatives": values})

    def test_open_item_preferred_must_be_null_or_listed(self):
        base = {"kind": "open_item", "speaker": "a", "content": proposition(),
                "truth_alternatives": [True, False], "preferred_alternative": None}
        validate_expression({**base, "preferred_alternative": True})
        with self.assertRaises(ValueError):
            validate_expression({**base, "preferred_alternative": "unknown"})


class SchemaAndDepthTests(unittest.TestCase):
    def test_unknown_fields_rejected_at_each_node(self):
        examples = [
            {**proposition(), "extra": 1},
            {"kind": "event_description", "satisfies": proposition(), "id": "x"},
            {**observation(), "extra": 1},
            {"kind": "communicative_act", "act": "assert", "speaker": "a", "content": proposition(), "extra": 1},
            {"kind": "open_item", "speaker": "a", "content": proposition(), "truth_alternatives": [True, False], "preferred_alternative": None, "extra": 1},
            {"kind": "causal_relation", "cause": event(), "effect": {"kind": "concept", "value": "alarm"}, "extra": 1},
            {"kind": "item_reference", "id": "i", "extra": 1},
            {"kind": "quantity", "value": 1, "unit": "u", "extra": 1},
            {"kind": "concept", "value": "alarm_z", "extra": 1},
        ]
        for expr in examples:
            with self.subTest(kind=expr["kind"]), self.assertRaises(ValueError):
                validate_expression(expr)

    def test_typed_concept(self):
        validate_expression({"kind": "concept", "value": "alarm_z"})
        with self.assertRaises(ValueError):
            validate_expression({"kind": "concept", "value": " "})

    def test_unknown_nested_node_rejected(self):
        with self.assertRaises(ValueError):
            validate_expression(proposition("reduce", theme={"kind": "mystery"}))

    def test_maximum_nesting_depth_enforced(self):
        nested = event()
        for _ in range(MAX_NESTING_DEPTH + 2):
            nested = {"kind": "event_description", "satisfies": proposition("reduce", theme=nested)}
        with self.assertRaises(ValueError):
            validate_expression(nested)


if __name__ == "__main__":
    unittest.main()
