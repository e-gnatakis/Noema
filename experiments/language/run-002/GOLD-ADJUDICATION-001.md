# Run 002 — Gold Target Adjudication 001

**Status:** Frozen for blind Run 002 evaluation by internal maintainer adjudication. This is not an independent external audit, not a public NOEMA standard, and not proof of semantic equivalence.

## Decision

The ten source cases A1–E2 have been reviewed against their controlled-English statements, SX/0.2 fixtures, experimental lexical registry, and versioned Run 002 semantic-target validator. The resulting target records are frozen for this specific blind experiment.

Frozen file: [gold-targets-0.1.json](gold-targets-0.1.json)

The earlier [gold-target-candidates-draft.json](gold-target-candidates-draft.json) is retained unchanged as the pre-freeze candidate history.

## Adjudicated contrast invariants

| Pair | Held constant | Intended difference |
|---|---|---|
| A1/A2 | Alarm event effect: `event(alarm(type=alarm_z))` | Causal source is a decrease event vs an observation act of that event |
| B1/B2 | Observer and proposition | Event scope and observation scope attach to opposite intervals |
| C1/C2 | `hf` decrease and unknown magnitude | Magnitude theme is explicit item reference `i1` vs event description without an event ID |
| D1/D2 | `rp_new` decrease and item reference `i1` | Magnitude is unknown vs typed quantity 3 with opaque unit `units` |
| E1/E2 | Exact proposition `ran(experiment=e, run=r2)` | Incomplete but asserted record vs unresolved open item |

## Pair-specific decisions

### A — causal source

The causal effect is an alarm occurrence, not the alarm category itself. The target uses an event description satisfying `alarm(type=alarm_z)`. The type label is an opaque category; no alarm event ID is supplied. A1's cause is an event description. A2's cause is an observation-act description with participant `a` as observer. Both share the exact same effect.

### B — scope attachment

The event scope is nested inside the observed event description. The observation scope is attached to the observation-act description. These fields are independent and are not interchangeable.

### C — identity form

C1 explicitly references item `i1`. C2 uses a nested event description for a decrease of `hf`, with no event ID and no claimed cross-record co-reference. The shared semantic value is `unknown`.

### D — epistemic value

D1 and D2 both reference the same source-provided item `i1`, whose content is a decrease of `rp_new`. Only the magnitude value differs: `unknown` vs `quantity(3, units)`. The unit is opaque; no dimensional interpretation is inferred.

### E — assertion state vs unresolved truth

Both cases carry the exact same proposition: `ran(experiment=e, run=r2)`.

- E1 uses `ASSERT` with `complete: false`. The assertion record is incomplete, but the proposition is asserted/committed.
- E2 uses `OPEN`. The open item is not an assertion commitment. Its `open_truth` body relation is defined for this pilot as an epistemic annotation: `subject` is the proposition under consideration, `value` lists its possible truth values, and `preferred: not_asserted` explicitly means no preferred truth value was expressed.

The `open_truth` relation is not treated as a second proposition asserted by the participant. It is the representation-level payload describing the unresolved state of the OPEN item. The target normalizes it to an `open_item` record with `truth_alternatives: [true, false]` and `preferred_alternative: null`.

## Freeze scope and limitations

- Frozen only for the ten cases in Run 002 and the current experimental target profile.
- No changes to public SX/0.2, `net_ops_02`, or `NOEMA-SEMANTIC-TARGET/0.1`.
- No external reviewer has adjudicated these mappings. The user chose internal work unless an external evaluator becomes necessary.
- Passing validators and tests establish schema, parser, and lexical acceptance; they do not prove that every independent AI system will interpret the language identically.
- The frozen gold can be revised only through a new versioned adjudication record; do not silently edit it after decoder outputs are observed.

## Validation gate

The frozen target file must pass the Run 002 semantic-target validator and pair-invariant tests before packet generation. Decoder packets must not include this file or the answer key.
