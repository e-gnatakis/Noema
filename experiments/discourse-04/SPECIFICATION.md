# Experimental NOEMA-DISCOURSE/0.4 — attributed stance toward a claim

**Status:** proposed minimal experimental profile extension. This is not a ratified NOEMA standard, a truth oracle or an authorization system. Existing /0.1, /0.2 and /0.3 profiles, code, canonical bytes and fixtures remain unchanged.

## Expressive gap

The [typed discourse](../discourse-01/README.md), [exact quantity](../discourse-02/SPECIFICATION.md) and [occurrence/observation act](../discourse-03/SPECIFICATION.md) profiles distinguish attributed reports, claim polarity, evidence, conflicts, history, questions and observation versus occurrence. They do not have a native record for a person's or agent's **explicit stance toward an exact prior claim**. Collapsing reported non-endorsement into a denied proposition, an explicit conflict or merely an uncertain result loses meaning. B11's historical research explicitly asks about attribution, stance and non-endorsement; Run 002 further distinguishes a communicative act from its proposition. This small versioned addition addresses only a reported stance relation to an existing claim. It is not a full speech-act calculus, a consensus algorithm or a general recursive proposition language.

## Syntax and normalized record

Use header `(hello NOEMA-DISCOURSE/0.4 CONTEXT PARTICIPANT PARTICIPANT...)`. All earlier canonical frame, ID, text, URL, source, scope, claim, observation, quantity, evidence, reference, resource and state rules are retained. Add one exact record:

```
(stance ID SPEAKER ACTOR MODE SCOPE CERTAINTY TARGET-CLAIM STANCE (evidence SOURCE-ID...))
STANCE = endorse | reject | withhold
MODE = alleged | observed | reported
CERTAINTY = certain | uncertain
```

The normalized record has exactly these fields:

```json
{"type":"stance","id":"t1","speaker":"b","actor":"Reviewer","mode":"reported","scope":"s1","certainty":"certain","target_claim":"c1","stance":"withhold","evidence":["e1"]}
```

All IDs use exact prior ID rules. `speaker` is a declared session participant. `actor` is the claimed holder of the stance, need not be a participant and is not authenticated. MODE and CERTAINTY describe the reported stance act, not the truth of the referenced claim. SCOPE is an exact prior scope ID and must equal the target claim's outer scope ID; this version does not reinterpret or narrow a stance's scope. TARGET-CLAIM is an exact strictly prior claim ID, not a scope, source, question, stance record or forward reference. Evidence requires 1–16 distinct prior source IDs, not opened by the codec. The target claim may be active, superseded or withdrawn at the time of the stance, because a reported attitude can describe a historical claim; it must still identify that exact record. No substitution into a successor, no duplicate record ID, no invented actor, source, scope or target.

The three stance tokens have distinct non-inferential meaning:

- `endorse`: a report that the attributed actor endorses the exact referenced claim's content; not verification of the claim, evidence/source approval, identity or execution authorization.
- `reject`: a report that the actor rejects the claim; does not itself assert the negated proposition, deny an event or observation, or create a claim conflict.
- `withhold`: explicitly withholding endorsement of that claim; does not itself assert rejection, uncertainty about the proposition, denial, or an endorsement by anyone else. Absence of a stance record is not an explicit withhold.

Certainty and stance remain independent. For example, a certain report of explicit withholding does not establish uncertain truth, and an uncertain report of endorsement does not establish endorsement or truth. This syntax does not infer a fact from a reported attitude.

## History and derived view

A stance is a new history record, not a claim and not a modification to any target record. Multiple stance records, including differing attitudes from different actors or repeated attitudes toward the same exact claim (within its exact scope), remain separate ID-bearing reported acts; this version does not infer current consensus, automatic contradiction, duplicate real-world act identity or latest endorsement. No automatic claim conflict, negation, correction, withdrawal, answer, dependency satisfaction, evidence authority or truth follows from any stance.

The existing claim `correct` and `withdraw`, recorded `conflict`, `answer` and direct dependency rules still require their existing target kinds; a stance record cannot replace any of those prerequisites. This minimal version has no stance-specific correction/withdrawal or stance query; explicit later stance records preserve history rather than rewrite the past. No receipt or verifier may silently interpret this new record as a validated claim.

For a valid transcript containing a stance record, add derived map `stance_target_states`: each stance ID maps to the final exact state of its referenced claim, one of `active`, `superseded`, `withdrawn`. This is target history only, not the current attitude of the actor. A later correction/withdrawal of the target updates this view but does not redirect the target ID or erase the stance. Older derived view fields remain unchanged; `authorization_established=false`. When there are no stance records, omit this extension view entirely so the legacy-only normalized state is identical to /0.3 apart from the header profile.

Fictional example:

```
(hello NOEMA-DISCOURSE/0.4 demo a b)
(scope s1 b sample sample-A)
(source e1 b https://example.org/report)
(claim c1 b Author reported s1 certain (fact calibrated sensor affirm) (evidence e1))
(stance t1 a Reviewer reported s1 certain c1 withhold (evidence e1))
(claim c2 b Author reported s1 certain (fact calibrated sensor deny) (evidence e1))
(correct r1 b Author c1 c2 (evidence e1))
```

The claim reference of t1 stays c1 and its derived target state becomes superseded. There is no stance record about c2 unless explicitly supplied, no attributed rejection from withholding endorsement, and no automatically authorized action. This example uses fictional data. A real verification run returning ACCEPTED within AXIOM, a Library candidate classification or a NOEMA receipt integrity check is not automatically an endorsement of a scientific claim; a real stance would require a distinct explicitly supplied stance report and evidence.

## Compatibility and acceptance

Version-specific decoders reject unknown versions and unsupported constructs. /0.4 may project explicitly to /0.3 only when there are no stance records anywhere; substitute only the exact header profile and require complete normalized records/state equality apart from the profile. A transcript with any stance record, even on a historical target, cannot be down-projected; no opaque fact/claim approximation. Further /0.2 and /0.1 projection uses the already explicit legacy-only chain and rejects their unsupported extended records. Original profile code/fixtures remain unchanged.

Before implementation, independently author and freeze valid/invalid transcripts with exact normalized stance records and derived state from this written contract. Include endorse/reject/withhold and no-endorsement distinction, mode/certainty separation, observer/speaker/actor distinctions from existing profiles, same-scope prior exact claim refs including historical target, forward/missing/wrong-kind refs, evidence constraints, wrong actor/correction targets, multiple stance reports without inference, history and target state after correction and withdrawal, no direct dependencies or answers from stance, invalid older version, and exact legacy chained projection. Preserve any genuine mismatch rather than adjusting expectations after implementation. Passing bounded conformance does not verify claims, authorize actions, compare independent model providers or establish broad language superiority.
