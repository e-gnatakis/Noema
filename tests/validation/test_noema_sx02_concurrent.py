import copy
import unittest
from tools.noema_sx02_concurrent import ConcurrentHistoryError, merge_concurrent_histories, validate_event_dag

def event(eid, parents, kind="assert", item="#x", actor="a", payload=None):
    return {"event_id": eid, "parents": parents, "kind": kind, "item": item,
            "actor": actor, "source_act": f"act_{eid}", "payload": payload or {"version": eid}}

def history(*events):
    return {"schema": "NOEMA-CONTEXT-EVENTS/0.1", "context": "ctx", "events": list(events)}

class ConcurrentHistoryTests(unittest.TestCase):
    def test_concurrent_revisions_preserved(self):
        base = event("base", [], item="#claim")
        left = history(base, event("rev-a", ["base"], "revise", "#claim", "a"))
        right = history(base, event("rev-b", ["base"], "revise", "#claim", "b"))
        result = merge_concurrent_histories(left, right)
        self.assertEqual({e["event_id"] for e in result["events"]}, {"base", "rev-a", "rev-b"})
        self.assertEqual(result["status"], "requires_explicit_resolution")
        self.assertEqual(result["concurrent_mutations"][0]["events"], ["rev-a", "rev-b"])

    def test_causal_chain_not_concurrent(self):
        base, first = event("base", []), event("rev-a", ["base"], "revise")
        second = event("rev-b", ["rev-a"], "revise", actor="b")
        result = merge_concurrent_histories(history(base, first, second), history(base, first))
        self.assertEqual(result["status"], "merged_event_dag")
        self.assertEqual(result["concurrent_mutations"], [])
        self.assertEqual([e["event_id"] for e in result["events"]], ["base", "rev-a", "rev-b"])

    def test_same_id_different_payload_collision(self):
        with self.assertRaisesRegex(ConcurrentHistoryError, "collision"):
            merge_concurrent_histories(history(event("base", [], payload={"v": 1})),
                                       history(event("base", [], payload={"v": 2})))

    def test_missing_parent_rejected(self):
        with self.assertRaisesRegex(ConcurrentHistoryError, "missing parents"):
            validate_event_dag(history(event("child", ["absent"])))

    def test_self_parent_rejected(self):
        with self.assertRaisesRegex(ConcurrentHistoryError, "cannot parent itself"):
            validate_event_dag(history(event("self", ["self"])))

    def test_cycle_rejected(self):
        with self.assertRaisesRegex(ConcurrentHistoryError, "cycle"):
            validate_event_dag(history(event("a", ["b"]), event("b", ["a"])))

    def test_identical_replay_deduplicated(self):
        base = event("base", [])
        result = merge_concurrent_histories(history(base), history(copy.deepcopy(base)))
        self.assertEqual(len(result["events"]), 1)
        self.assertEqual(result["duplicate_event_ids"], ["base"])

    def test_concurrent_retractions_preserved(self):
        base = event("base", [])
        result = merge_concurrent_histories(
            history(base, event("ret-a", ["base"], "retract", actor="a")),
            history(base, event("ret-b", ["base"], "retract", actor="b")))
        self.assertEqual({e["event_id"] for e in result["events"]}, {"base", "ret-a", "ret-b"})
        self.assertEqual(result["status"], "requires_explicit_resolution")

    def test_commitments_not_merged(self):
        base = event("base", [])
        result = merge_concurrent_histories(history(base), history(base))
        self.assertFalse(result["commitments_merged"])
        self.assertNotIn("commitments", result)

    def test_inputs_not_mutated(self):
        base = event("base", [])\n        left, right = history(base), history(copy.deepcopy(base), event("branch", ["base"], "revise"))
        before_left, before_right = copy.deepcopy(left), copy.deepcopy(right)
        merge_concurrent_histories(left, right)
        self.assertEqual(left, before_left)
        self.assertEqual(right, before_right)

if __name__ == "__main__":
    unittest.main()
