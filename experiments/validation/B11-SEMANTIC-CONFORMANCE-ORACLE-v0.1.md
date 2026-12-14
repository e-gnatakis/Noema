# B11 Semantic Conformance Oracle v0.1

**Status:** Proposed normative target for the next B11 implementation revision; not yet accepted or implemented.  
**Parent:** Candidate-specific semantics v0.1, normalization contract v0.1, closed-schema hardening, and the independent review of PR #18 at commit `7a90c4669ac5e707c7dad4bc62be1ad814e9f855`.  
**Scope:** B11 only. This document does not select Candidate A, B, C or D, and does not claim general semantics for graph, DRS or AST representation families.

## 1. Why this revision exists

The current A, B and C fixtures preserve the same four alternative IDs and reading labels, but do not consistently attach the Turn 7 epistemic status to the same semantic target. A attaches the status to the run-2 observation; B introduces a status referent but gives `attributes_status` no target argument; C attaches the status label to the measurement-target alternative itself.

That is a semantic mismatch, not a cosmetic serialization difference. Matching alternative labels do not establish that the candidates encode the same discourse.

This oracle defines the common target first. Candidate-specific encodings must then map to it. Structural validators alone cannot establish conformance.

## 2. Canonical B11 semantic entities

The following entities must remain distinct:

| Symbol | Entity | Source-supported content |
|---|---|---|
| O2 | Run-2 observation | A recorded reduction scoped to staging run 2, asserted in the dialogue by C, not independently verified. |
| E2 | Run-2 export | The export is incomplete, as stated in Turn 6. |
| G6 | Magnitude qualification | The magnitude of O2 remains unresolved because E2 is incomplete. |
| M7 | Turn-7 measurement referent | The entity denoted by the ambiguous word “measurement”; it concerns O2, but its precise target remains unresolved. |
| T7 | Measurement-target alternative set | Two readings: magnitude only, or broader measurement status. |
| S7 | Attributed epistemic-status label | A attributes the label “disputed” to M7. The label is not an objective fact asserted by the encoder. |
| D7 | Disputed-status alternative set | Two readings: unresolved pending data, or actively contested. |

The distinction between G6 and T7 is mandatory. Turn 6 establishes unresolved magnitude. Turn 7 separately leaves ambiguous what “measurement” refers to. The Turn 7 ambiguity must not erase, absorb, relocate, or weaken the Turn 6 magnitude qualification.

## 3. Normative relationships

The common interpretation must contain the following relationships:

1. `scoped_to(O2, staging_run_2)`.
2. `assertion_basis(O2, participant_assertion_only)`.
3. `independent_verification(O2, not_established)`.
4. `incomplete(E2)`.
5. `qualifies(G6, O2)` and `supported_by(G6, E2)`.
6. `magnitude_unresolved(G6, O2)`.
7. `concerns(M7, O2)`.
8. `has_target(M7, T7)`, where T7 remains unselected.
9. `attributes_status(A, S7, M7, "disputed")`.
10. `status_condition(S7, pending_on, E2)` as an attributed condition, not an objective fact.
11. D7 remains attached to S7 and preserves exactly the two required disputed-status readings.
12. T7 remains attached to M7 and preserves exactly the two required measurement-target readings.

The oracle does **not** assert that the status is objectively pending, that the measurement is objectively disputed, or that either alternative is true. It records the attribution and the unresolved readings.

## 4. Neutral comparison state

The previous tuple omitted explicit measurement, epistemic-status and magnitude-qualification components. It must not be described as a neutral comparison oracle for this case.

For B11, use the expanded abstract state:

`D = (P,T,C,A,E,K,H,R,Q,U,M,S,G)`

where the original components retain their prior definitions and:

- `M`: measurement referents and their targets;
- `S`: attributed epistemic-status labels, holders, targets and conditions;
- `G`: magnitude/evidence qualifications, including their observation and evidence dependencies.

This is an evaluation abstraction, not a required serialized representation. Candidate encodings may differ structurally, but their projection into this state must agree on every required B11 fact and unresolved alternative.

## 5. Candidate-specific obligations

### 5.1 Candidate A — graph

The graph must contain distinct nodes for O2, E2, G6, M7, T7, S7 and D7.

Required relation meanings:

- `concerns(M7, O2)`;
- `has_target(M7, T7)`;
- `attributes_status(S7, M7)`, with the holder/label recorded explicitly and unambiguously;
- the disputed-status alternative targets S7;
- the measurement-target alternative targets T7;
- the Turn 6 magnitude qualification remains linked to O2 and E2.

The old relation `attributes_status(status, observation)` is not sufficient for this B11 interpretation. The relation registry must express the actual target kinds and the holder/label provenance without overloading an edge.

### 5.2 Candidate B — DRS-inspired updates

The K7 update must introduce distinct referents for M7, T7, S7 and D7 as needed by the chosen representation.

The predicate that attributes the status must include an explicit target argument. Its semantic roles must be fixed, not inferred from referent co-presence. At minimum, the condition must distinguish:

- holder: participant A;
- status object: S7;
- target: M7;
- label: literal "disputed".

Separate predicates must link M7 to O2 and M7 to T7. The two alternative records must target S7 and T7 respectively.

The `pending` condition must remain a dependency of S7 on E2. It must not implicitly attach to M7, O2, or every referent in K7.

### 5.3 Candidate C — typed AST

Candidate C must introduce a typed `Measurement` node M7 with an explicit reference to O2 and a child/reference to T7.

`AttributedEpistemicLabel` must identify A as holder and reference M7 as its target. It must not use T7 itself as the status target. The disputed-status alternative targets S7; the measurement-target alternative targets T7.

A constructor named `ResolveReference` must not imply resolution when its selection is "unresolved". Rename it in a later compatible revision or make its unresolved status explicit in the constructor name and registry. The current B11 interpretation must treat the selection field, not the constructor's English name, as authoritative.

## 6. Correction and current-use semantics

The B predicate `corrects(participant, old, replacement)` and the separate `current_claim` / `supersedes_for_current_use` conditions express different facts and should remain distinct:

- `corrects` records that a participant performed a correction and identifies its old and proposed replacement content;
- `current_claim` identifies what a participant currently treats as the claim;
- `supersedes_for_current_use` changes the current-use relation while preserving history.

A `corrects` condition alone must not silently mutate current state. When a current-use update is present, its replacement must agree with the replacement named by the relevant correction event. The validator must reject conflicting active replacements for the same participant/target unless a future version explicitly models a sequence of later corrections.

## 7. Mandatory semantic counterexample suite

The semantic layer must reject the following cases even when the JSON remains structurally valid:

1. A status attribution has no explicit semantic target.
2. A status is attached to every co-present Turn 7 referent merely because they occur in the same update.
3. A graph status edge targets O2 when the normative target is M7.
4. An AST status label targets T7 rather than M7.
5. A correction names replacement X but no current-use update selects X; the validator must not infer that X became current.
6. Two incompatible replacements are simultaneously selected as current for the same correction context.
7. Non-endorsement of a report/reference is interpreted as negation of the underlying proposition or every alternative reading.
8. A participant assertion plus `not_independently_verified` is interpreted as false or as negative telemetry.
9. A historically retained and superseded proposition is deleted or treated as false.
10. Removing a causal commitment from the current replacement is interpreted as evidence that the policy did not cause the metric change.
11. The Turn 6 unresolved magnitude is conflated with, or relocated into, the Turn 7 measurement-target alternatives.
12. Candidate C's unresolved selection is interpreted as resolved because the constructor is named `ResolveReference`.

The suite must include both positive controls and negative mutations. A validator that only checks that the supplied fixture contains the expected strings is insufficient.

## 8. Normalization and registry consistency

The normalization specification, semantic contract, registries, fixtures and validators must use one vocabulary. In particular:

- Every relation/predicate required by the normalization contract must exist in the relevant registry with the exact ID and signature.
- Every registry entry used by a fixture must have a documented semantic rule.
- Every semantic rule used by a fixture must be traceable to a registered relation, predicate or AST constructor.
- Registry signatures and semantic rules must agree on argument roles and target kinds.
- The normalization specification must not require stale IDs such as unregistered `asserts`, `speaker`, `attributes`, `scope`, `unresolved`, or `alternative_reading` when the actual registries use different identifiers.

## 9. Acceptance gates

Do not start blind reconstruction until all of the following are true:

1. A, B and C fixtures encode the same explicit M7/S7/T7 relationships.
2. Structural validators reject malformed objects and invalid references.
3. Semantic validators reject all twelve counterexamples.
4. Positive controls preserve all four B11 alternatives and all source-supported facts.
5. The Turn 6 magnitude qualification remains independent of Turn 7 target ambiguity.
6. The normalization specification and registries are vocabulary-consistent.
7. Tests pass on the supported Python matrix at the exact reviewed commit.
8. An independent reviewer inspects the exact implementation commit and confirms that the tests exercise semantic failures, not only fixture shape.

Passing these gates establishes only B11-specific semantic conformance of the supplied candidate encodings. It does not establish cross-model fidelity, candidate superiority, general DRT/graph/AST completeness, or readiness of NOEMA as a language.

## 10. Decision record

This is a proposed correction derived from independent review. It does not erase the earlier v0.1 artifacts or their history. Keep v0.1 immutable and preserve its review record. If this proposal is accepted through implementation and independent review, publish a versioned v0.2 semantic contract and explicitly mark the v0.1 contract as superseded for B11 target binding.
