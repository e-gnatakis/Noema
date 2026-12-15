# NOEMA-CONFLICT-RESOLUTION/0.1 — Participant-controlled resolution

**Status:** experimental extension to NOEMA-CONTEXT-EVENTS/0.1; not ratified.

## Principle

A proposal is not an agreement. A participant cannot resolve a conflict merely by writing a resolution event. The proposal and each participant's acceptance are separate immutable events. Original conflicting events remain in the history permanently.

## Resolution proposal event

A proposal is an event with `kind: "resolve"`, the same `item` as its targets, and a parent path from every target conflict event. Its payload contains:

```json
{
  "resolution": {
    "schema": "NOEMA-CONFLICT-RESOLUTION/0.1",
    "conflict_event_ids": ["rev-a", "rev-b"],
    "decision": "preserve_all",
    "selected_event_ids": ["rev-a", "rev-b"],
    "required_participants": ["agent-a", "agent-b"]
  }
}
```

The proposer (`actor`) must appear in `required_participants`. Supported decisions:

- `select_one`: exactly one targeted event is selected;
- `preserve_all`: every targeted event is selected;
- `reject_all`: no targeted event is selected;
- `defer`: no event is selected and the conflict remains unresolved.

Targets must be same-item mutation events that are pairwise concurrent in the merged DAG. The proposal must causally descend from all targets.

## Acceptance event

Each required participant records a separate event with `kind: "accept_resolution"`, the same item, and a parent path from the proposal and all conflict events. Its payload contains `resolution_event_id` and the exact proposed `decision`. The event's `actor` identifies the accepting participant.

A proposal is `accepted` only when every required participant has one valid acceptance event. A partial set remains `pending`. An unlisted actor, duplicate acceptance by one actor, mismatched decision, or acceptance that does not descend from the proposal is rejected.

## Merge evaluation

The merge retains every proposal and acceptance event. It reports proposal status as `pending`, `accepted`, or `contested`. Overlapping accepted proposals that specify different decisions or selected event sets become `contested`; the affected mutation pairs remain unresolved. Only fully accepted, non-contested proposals mark their targeted concurrent mutation pairs as resolved for status reporting. An accepted `defer` proposal explicitly leaves the targeted conflict unresolved.

Resolution does not delete or rewrite original revisions/retractions. It does not automatically materialize a single item value, merge participant commitments, or establish objective truth. `selected_event_ids` records the participants' declared choice, not a proof that the selected claim is true.

## Trust and authorization boundary

In this version, `actor` is an asserted identifier. There are no signatures, authenticated identities, authorization credentials, or trusted participant roster. The required-participant list is part of the proposal itself, so this mechanism records agreement among the named participants but cannot prove that the list is complete or that an acceptance was genuinely issued by the named entity. Those are explicit future protocol requirements.

The evaluator is deterministic and fail-closed for malformed resolution records. It is not a consensus algorithm.
