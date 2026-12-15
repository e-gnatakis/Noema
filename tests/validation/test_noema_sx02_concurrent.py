import copy
import unittest
from tools.noema_sx02_concurrent import ConcurrentHistoryError, merge_concurrent_histories, validate_event_dag

def event(eid, parents, kind="assert", item="#x", actor="a", payload=None):
    return {"event_id": eid, "parents": parents, "kind": kind, "item": item,
            "actor": actor, "source_act": f"act_{eid}", "payload": payload or {"version": eid}}

def history(*events):
    return {"schema": "NOEMA-CONTEXT-EVENTS/0.1", "context": "ctx", "events": list(events)}

def proposal(eid="resolve-1", parents=None, actor="a", targets=None, decision="preserve_all", selected=None, required=None):
    targets = targets or ["rev-a", "rev-b"]
    selected = targets if selected is None and decision == "preserve_all" else (selected or [])
    required = required or ["a", "b"]
    return event(eid, parents or targets, "resolve", "#claim", actor, {
        "resolution": {"schema": "NOEMA-CONFLICT-RESOLUTION/0.1",
            "conflict_event_ids": targets, "decision": decision,
            "selected_event_ids": selected, "required_participants": required}})

def acceptance(eid, resolution_id="resolve-1", actor="a", decision="preserve_all", parents=None):
    return event(eid, parents or [resolution_id], "accept_resolution", "#claim", actor,
                 {"resolution_event_id": resolution_id, "decision": decision})

def conflict_branches():
    base = event("base", [], item="#claim")
    a = event("rev-a", ["base"], "revise", "#claim", "a")
    b = event("rev-b", ["base"], "revise", "#claim", "b")
    return base, a, b

class ParticipantResolutionTests(unittest.TestCase):
    def test_proposal_alone_does_not_resolve_conflict(self):
        base, a, b = conflict_branches()
        result = merge_concurrent_histories(history(base, a, b, proposal()), history(base))
        self.assertEqual(result["resolutions"][0]["status"], "pending")
        self.assertEqual(len(result["unresolved_concurrent_mutations"]), 1)

    def test_all_required_participants_accept_resolution(self):
        base, a, b = conflict_branches()
        r = proposal()
        aa = acceptance("accept-a", actor="a", parents=["resolve-1"])
        ab = acceptance("accept-b", actor="b", parents=["resolve-1", "accept-a"])
        left = history(base, a, b, r, aa, ab)
        result = merge_concurrent_histories(left, history(base))
        self.assertEqual(result["resolutions"][0]["status"], "accepted")
        self.assertEqual(result["unresolved_concurrent_mutations"], [])
        self.assertEqual(result["status"], "merged_event_dag")
        self.assertEqual({e["event_id"] for e in result["events"] if e["kind"] == "revise"}, {"rev-a", "rev-b"})

    def test_partial_acceptance_remains_pending(self):
        base, a, b = conflict_branches()
        result = merge_concurrent_histories(
            history(base, a, b, proposal(), acceptance("accept-a", actor="a")),
            history(base))
        self.assertEqual(result["resolutions"][0]["status"], "pending")
        self.assertEqual(len(result["unresolved_concurrent_mutations"]), 1)

    def test_non_required_actor_cannot_accept(self):
        base, a, b = conflict_branches()
        with self.assertRaisesRegex(ConcurrentHistoryError, "not a required participant"):
            merge_concurrent_histories(history(base, a, b, proposal(),
                acceptance("accept-x", actor="x")), history(base))

    def test_acceptance_must_match_decision(self):
        base, a, b = conflict_branches()
        with self.assertRaisesRegex(ConcurrentHistoryError, "does not accept"):
            merge_concurrent_histories(history(base, a, b, proposal(),
                acceptance("accept-a", actor="a", decision="reject_all")), history(base))

    def test_resolution_must_descend_from_all_conflict_events(self):
        base, a, b = conflict_branches()
        bad = proposal(parents=["rev-a"])
        with self.assertRaisesRegex(ConcurrentHistoryError, "causally descend"):
            merge_concurrent_histories(history(base, a, b, bad), history(base))

    def test_select_one_requires_exactly_one_target(self):
        base, a, b = conflict_branches()
        bad = proposal(decision="select_one", selected=["rev-a", "rev-b"])
        with self.assertRaisesRegex(ConcurrentHistoryError, "exactly one"):
            merge_concurrent_histories(history(base, a, b, bad), history(base))

    def test_duplicate_acceptance_by_same_participant_rejected(self):
        base, a, b = conflict_branches()
        with self.assertRaisesRegex(ConcurrentHistoryError, "more than once"):
            merge_concurrent_histories(history(base, a, b, proposal(),
                acceptance("accept-a1", actor="a"),
                acceptance("accept-a2", actor="a", parents=["resolve-1", "accept-a1"])), history(base))

    def test_conflicting_accepted_resolutions_are_contested(self):
        base, a, b = conflict_branches()
        r1 = proposal("resolve-1", decision="select_one", selected=["rev-a"])
        r2 = proposal("resolve-2", decision="select_one", selected=["rev-b"])
        accs = [acceptance("a1", "resolve-1", "a", "select_one"),
                acceptance("b1", "resolve-1", "b", "select_one", ["resolve-1", "a1"]),
                acceptance("a2", "resolve-2", "a", "select_one"),
                acceptance("b2", "resolve-2", "b", "select_one", ["resolve-2", "a2"])]
        result = merge_concurrent_histories(history(base, a, b, r1, r2, *accs), history(base))
        self.assertEqual({p["status"] for p in result["resolutions"]}, {"contested"})
        self.assertEqual(len(result["unresolved_concurrent_mutations"]), 1)

    def test_acceptance_cannot_precede_proposal(self):
        base, a, b = conflict_branches()
        bad = acceptance("accept-a", parents=["rev-a"])
        with self.assertRaisesRegex(ConcurrentHistoryError, "must descend from its resolution proposal"):
            merge_concurrent_histories(history(base, a, b, proposal(), bad), history(base))

    def test_defer_acceptance_does_not_resolve_conflict(self):
        base, a, b = conflict_branches()
        r = proposal(decision="defer", selected=[])
        aa = acceptance("defer-a", actor="a", decision="defer")
        ab = acceptance("defer-b", actor="b", decision="defer", parents=["resolve-1", "defer-a"])
        result = merge_concurrent_histories(history(base, a, b, r, aa, ab), history(base))
        self.assertEqual(result["resolutions"][0]["status"], "accepted")
        self.assertEqual(len(result["unresolved_concurrent_mutations"]), 1)

    def test_resolution_preserves_original_event_records(self):
        base, a, b = conflict_branches()
        result = merge_concurrent_histories(
            history(base, a, b, proposal(), acceptance("aa", actor="a"),
                    acceptance("ab", actor="b", parents=["resolve-1", "aa"])),
            history(base))
        by_id = {e["event_id"]: e for e in result["events"]}
        self.assertEqual(by_id["rev-a"], a)
        self.assertEqual(by_id["rev-b"], b)

class ExistingConcurrentHistoryTests(unittest.TestCase):
    def test_concurrent_revisions_preserved(self):
        base = event("base", [], item="#claim")
        result = merge_concurrent_histories(
            history(base, event("rev-a", ["base"], "revise", "#claim", "a")),
            history(base, event("rev-b", ["base"], "revise", "#claim", "b")))
        self.assertEqual(result["status"], "requires_explicit_resolution")
        self.assertEqual(result["concurrent_mutations"][0]["events"], ["rev-a", "rev-b"])

    def test_causal_chain_not_concurrent(self):
        base, first = event("base", []), event("rev-a", ["base"], "revise")
        second = event("rev-b", ["rev-a"], "revise", actor="b")
        result = merge_concurrent_histories(history(base, first, second), history(base, first))
        self.assertEqual(result["status"], "merged_event_dag")
        self.assertEqual(result["concurrent_mutations"], [])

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
        self.assertEqual(result["duplicate_event_ids"], ["base"])

    def test_concurrent_retractions_preserved(self):
        base = event("base", [])
        result = merge_concurrent_histories(
            history(base, event("ret-a", ["base"], "retract", actor="a")),
            history(base, event("ret-b", ["base"], "retract", actor="b")))
        self.assertEqual(result["status"], "requires_explicit_resolution")

    def test_commitments_not_merged(self):
        base = event("base", [])
        result = merge_concurrent_histories(history(base), history(base))
        self.assertFalse(result["commitments_merged"])

    def test_inputs_not_mutated(self):
        base = event("base", [])
        left, right = history(base), history(copy.deepcopy(base), event("branch", ["base"], "revise"))
        before_left, before_right = copy.deepcopy(left), copy.deepcopy(right)
        merge_concurrent_histories(left, right)
        self.assertEqual(left, before_left)
        self.assertEqual(right, before_right)

if __name__ == "__main__":
    unittest.main()
