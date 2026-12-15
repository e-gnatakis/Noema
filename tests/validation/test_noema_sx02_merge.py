import copy
import unittest

from tools.noema_sx02_context import ContextIntegrityError
from tools.noema_sx02_merge import plan_context_merge

from test_noema_sx02_context import registry


def divergent_origin_registry():
    data = registry()
    data["acts"]["b_origin"] = {
        "speaker": "b",
        "operation": "ASSERT",
        "record": [
            ["speaker", "b"], ["op", "ASSERT"], ["item", "#i"],
            ["author", "b"], ["body", ["pred", "different_claim"]],
        ],
    }
    data["items"]["#i"] = {
        "author": "b",
        "source_context": "n001",
        "source_act": "b_origin",
        "version": "v1",
    }
    data["events"] = [{
        "seq": 1, "kind": "create", "item": "#i", "version": "v1",
        "actor": "b", "source_act": "b_origin",
    }]
    data["commitments"] = {"a": [], "b": ["#i"]}
    return data


def disjoint_registry():
    data = registry()
    data["acts"] = {
        "c1": {
            "speaker": "c", "operation": "ASSERT",
            "record": [
                ["speaker", "c"], ["op", "ASSERT"], ["item", "#j"],
                ["author", "c"], ["body", ["pred", "other_claim"]],
            ],
        }
    }
    data["items"] = {
        "#j": {
            "author": "c", "source_context": "n001",
            "source_act": "c1", "version": "v1",
        }
    }
    data["commitments"] = {"c": ["#j"]}
    data["events"] = [{
        "seq": 1, "kind": "create", "item": "#j", "version": "v1",
        "actor": "c", "source_act": "c1",
    }]
    return data


class ContextMergeTests(unittest.TestCase):
    def test_identical_registries_produce_non_destructive_plan(self):
        data = registry()
        plan = plan_context_merge(data, copy.deepcopy(data), ["a", "b"])
        self.assertEqual(plan["status"], "non_destructive_plan")
        self.assertFalse(plan["automatic_resolution"])
        self.assertEqual(plan["items"]["shared_same_origin_same_history"], ["#i"])

    def test_disjoint_items_are_reported_without_flattening_histories(self):
        left, right = registry(), disjoint_registry()
        plan = plan_context_merge(left, right, ["a", "b", "c"], "alpha", "beta")
        self.assertEqual(plan["status"], "requires_explicit_resolution")
        self.assertEqual(len(plan["items"]["disjoint"]), 2)
        self.assertTrue(plan["commitment_coverage_gaps"])
        self.assertEqual([x["id"] for x in plan["sources"]], ["alpha", "beta"])
        self.assertEqual(plan["sources"][0]["events"], left["events"])
        self.assertEqual(plan["sources"][1]["events"], right["events"])
        self.assertIn("no cross-source causal order", plan["event_ordering"])

    def test_divergent_histories_for_same_origin_remain_separate(self):
        left, right = registry(), registry()
        right["events"] = right["events"][:2]
        plan = plan_context_merge(left, right, ["a", "b"])
        self.assertEqual(plan["status"], "requires_explicit_resolution")
        self.assertEqual(len(plan["items"]["shared_same_origin_divergent_history"]), 1)
        self.assertEqual(len(plan["sources"][0]["events"]), 4)
        self.assertEqual(len(plan["sources"][1]["events"]), 2)

    def test_same_item_identifier_with_different_origin_is_collision(self):
        plan = plan_context_merge(registry(), divergent_origin_registry(), ["a", "b"])
        self.assertEqual(plan["status"], "requires_explicit_resolution")
        self.assertEqual(len(plan["items"]["identity_collision"]), 1)
        self.assertEqual(plan["items"]["identity_collision"][0]["item"], "#i")

    def test_act_identifier_collision_is_reported(self):
        left, right = registry(), registry()
        right["acts"]["a1"]["record"][-1] = ["body", ["pred", "altered"]]
        plan = plan_context_merge(left, right, ["a", "b"])
        self.assertTrue(plan["act_id_collisions"])
        self.assertEqual(plan["status"], "requires_explicit_resolution")

    def test_participant_commitments_are_not_unioned(self):
        left, right = registry(), registry()
        right["commitments"]["a"] = []
        plan = plan_context_merge(left, right, ["a", "b"])
        self.assertEqual(plan["commitment_divergences"], [{
            "participant": "a", "left_items": ["#i"], "right_items": [],
        }])
        self.assertEqual(len(plan["commitment_observations"]), 4)

    def test_merge_rejects_different_contexts(self):
        left, right = registry(), registry()
        right["context"] = "n002"
        with self.assertRaisesRegex(ContextIntegrityError, "different contexts"):
            plan_context_merge(left, right, ["a", "b"])

    def test_merge_rejects_legacy_unverified_registry(self):
        legacy = {"context": "n001", "items": {}, "acts": {}, "commitments": {}}
        with self.assertRaisesRegex(ContextIntegrityError, "requires two versioned"):
            plan_context_merge(registry(), legacy, ["a", "b"])

    def test_merge_does_not_mutate_either_input(self):
        left, right = registry(), disjoint_registry()
        before_left, before_right = copy.deepcopy(left), copy.deepcopy(right)
        plan_context_merge(left, right, ["a", "b", "c"])
        self.assertEqual(left, before_left)
        self.assertEqual(right, before_right)

    def test_missing_commitment_observation_is_not_treated_as_empty(self):
        left, right = registry(), registry()
        del right["commitments"]["b"]
        plan = plan_context_merge(left, right, ["a", "b"])
        self.assertEqual(plan["status"], "requires_explicit_resolution")
        self.assertEqual(plan["commitment_coverage_gaps"], [{
            "participant": "b", "observed_in": ["left"], "missing_from": ["right"],
        }])


if __name__ == "__main__":
    unittest.main()
