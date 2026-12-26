# Optional NOEMA conflict-aware dependency policy /0.1

Experimental **separate decision policy**, not a change to raw discourse
semantics. Motivated by observed [actual internal coordination study 004](../discourse-04/real-coordination-004.md):
the existing raw direct affirm dependency remained met despite an explicit
live conflict. Every actual receiver correctly distinguished it from the
separate experimental release decision. This policy makes that one
boundary explicit for machine callers. No retroactive trial repair,
no actual unsafe decision asserted, no model-quality improvement claimed.

## Exact input and output

Input: one full canonical native NOEMA-DISCOURSE/0.4 or /0.5 transcript.
Use exact corresponding existing decoder and inspect state; malformed,
unsupported versions and invalid references reject without best-effort
translation. Library input excludes terminal LF, CLI permits one final
transport LF as existing CLI convention. SHA256 binds exact canonical UTF-8
transcript bytes (not optional final transport LF). Existing lexical,
resource and canonical limits remain. No externally supplied normalized
state is trusted; no URL opened. Older profile files untouched.

Output exactly:

```json
{
  "profile":"NOEMA-DEPENDENCY-GUARD/0.1",
  "discourse_profile":"NOEMA-DISCOURSE/0.4",
  "context":"demo",
  "canonical_wire_sha256":"<64 lowercase hex>",
  "raw_dependency_states":{"d1":"met"},
  "decisions":{
    "d1":{
      "raw_state":"met",
      "supporting_claim":"c1",
      "live_conflict_ids":["f1"],
      "guarded_state":"blocked_live_conflict",
      "policy_satisfied":false
    }
  },
  "authorization_established":false
}
```

All dependency IDs exactly as raw inspected state, no new dependencies.
`raw_dependency_states` is a verbatim copy of that state and never modified.
For each dependency record:

1. Direct affirm/all-pass: supporting_claim is exactly the declared
   prerequisite claim ID, including inactive/historical target. No successor
   substitution.
2. Resolved-question dependency: supporting_claim is the exact claim ID in
   the last explicit answer record to that prerequisite question in
   transcript order, or null if no answer. A stale historical answer
   remains the exact reference; no automatic reanswer or successor
   substitution.
3. live_conflict_ids is the duplicate-free list of IDs of explicit
   conflict records whose left or right exactly matches supporting_claim
   and whose raw conflict state is live. Sort these IDs lexically for
   display. If supporting_claim is null, list empty. No conflict inferred
   from opposing claims without an explicit conflict record, stance,
   observer role, causal relation, or merely shared label/scope.
4. If raw_state is met and live_conflict_ids is nonempty, guarded_state is
   blocked_live_conflict. Otherwise guarded_state equals raw_state exactly
   (met, unmet or unknown). Unmet/unknown cannot be promoted. A live conflict
   may be listed diagnostically for raw unmet/unknown, but only a raw met
   decision is newly blocked. Historical conflicts never block.
5. policy_satisfied true exactly when guarded_state=met, false otherwise.
   This means only that this explicit optional dependency policy's
   conditions were satisfied; it is **not** permission, truth, safety
   certification, source validation, evidence authentication or authorization.
   authorization_established false always.

If no dependencies, both maps empty; exact raw transcript still validated.
If a question is resolved by a certain causal or observation claim under
the relevant profile, its guard treats the actual answering claim like any
other exact claim ID; no causal or physical event truth inferred.

## Examples and boundary

An active certain affirmative fact directly supports an affirm dependency.
If a second active compatible opposing claim appears and an explicit
conflict record links them, the raw dependency remains met by existing
language semantics. This optional policy reports blocked_live_conflict.
If the opposite claim is later withdrawn, that conflict becomes historical
and the raw met state may satisfy this narrow guard. If the original
prerequisite is superseded, its raw dependency is unknown; the guard
cannot substitute the newer claim or make it met. A stale answer similarly
remains unknown until an explicit compatible answer changes it.

Absence of an explicit conflict record is not proof of no disagreement,
and policy_satisfied is not proof that external action is safe. Reported
stance rejection/withholding is not factual conflict by itself. A caller
must separately validate evidence, authorization and its real-world
decision conditions. No default decoder/checker changes, no automatic
external action.

## Required verification

Written grammar/expected examples freeze before implementation. At least
direct fact/count, resolved question (including /0.5 causal query where
appropriate), same-ID explicit conflict, multiple/live vs historical,
raw unmet/unknown, no answer, stale/reanswer/correction, stances without
conflict, no dependencies, malformed/unknown profile and source/resource
limits. Independently authored fictional cases determine exact raw and
guarded state and support IDs; compare untouched existing decoder state.
Actual study 004 ledgers may be rechecked under this optional policy as a
separate post-study deterministic application, never replacing the original
agent outputs or scoring. Public documentation aggregate only, no private
transcript. No broad quality/safety superiority claim from the policy.
