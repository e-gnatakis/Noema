# B11 Semantic Conformance Contract v0.3.1 — Resolution Draft

**Status:** Revised resolution proposal for independent review. Not accepted, implemented, or normative. This revision addresses the five blocking findings from the independent review of exact source revision `9ec2282fd4b89c19a96e6edd5e46352e143ce05a`.
**Scope:** B11 only; Candidates A, B and C. Candidate D is outside this revision.
**Parent:** PR #20, reviewed at `57a333d2d84b2a0aff5b73c571ccaa57265b21c4`.
**Purpose:** Resolve the remaining implementability defects in the v0.2 draft. This document does not select a candidate, establish general semantics for representation families, or authorize blind reconstruction.

## 1. Authority and version boundary

This is a proposed successor to the v0.2 draft. Until independently reviewed and explicitly accepted:
- v0.1 and v0.2 remain immutable historical proposals;
- neither v0.2 nor this draft is an implementation authority where target-binding rules conflict;
- implementations must not combine versions or select convenient clauses;
- no validator or fixture may claim conformance to this disputed contract.

If v0.3 is accepted, it becomes the sole B11 target-binding authority. v0.1 and v0.2 remain preserved and are marked superseded for B11 target binding only. This proposal does not authorize implementation before acceptance.

## 2. Canonical identities

All IDs below are stable within the B11 case. They are semantic identifiers, not inferred from names or co-presence.

| ID | Type | Meaning |
|---|---|---|
| O2 | Observation | Run-2 recorded reduction, asserted by C; independent verification is not established. |
| E2 | Export | Run-2 export, stated in Turn 6 to be incomplete. |
| MAG2 | MeasurementAspect | The magnitude aspect of O2; an aspect descriptor, not a magnitude value or evidence item. |
| G6 | MagnitudeUnresolvedQualification | Turn-6 qualification: the magnitude of O2 is unresolved because E2 is incomplete. |
| M7 | MeasurementMention | Turn-7 occurrence of “measurement”, contextually anchored to O2; its target is ambiguous. |
| T7 | MeasurementTargetAlternatives | Exactly two unselected readings: magnitude_only and broader_measurement_status. |
| BMS7 | BroaderMeasurementScopeDescriptor | A typed, positive target descriptor for the broader-than-magnitude reading. It represents an unresolved scope descriptor, not a discovered measurement, value, fact, or evidence source. |
| S7 | AttributedStatus | A's attributed label “disputed”, targeted at M7; not an objective fact supplied by the encoder. |
| D7 | DisputedStatusAlternatives | Exactly two unselected readings: unresolved_pending_data and actively_contested. |
| SC7 | StatusCondition | The attributed condition that S7 is pending on E2. |

### 2.1 MAG2 and G6 are disjoint

MAG2 is only an aspect descriptor for the magnitude dimension of O2. It MUST NOT carry a numeric value, estimate, range, resolved/unresolved value assertion, measurement result, testimony, evidence payload, or verification status. It is not a measurement record and is not evidence.

G6 is the Turn-6 qualification object. Its type carries the meaning “magnitude unresolved”; it is linked to O2 and supported by E2. MAG2 and G6 MUST have distinct IDs and distinct registered types. G6 MUST NOT be a T7 reading, target, child, alias, or replacement. MAG2 MUST NOT be used as evidence that a magnitude is known.

The absence of a value on MAG2 is not itself a claim that the real-world magnitude is zero, false, unknowable in principle, or absent. It means only that this B11 representation supplies no magnitude value.

## 3. T7 readings: positive targets without false commitment

T7 contains exactly two readings. Both are represented as typed reading records with stable IDs and an explicit `target_ref`. The reading records are alternatives, not selected facts.

The B11-local stable reading IDs are fixed as follows; these identifiers distinguish records and do not add semantic content:

| Alternative set | Reading ID | Reading label | Target reference |
|---|---|---|---|
| T7 | `B11:T7:magnitude_only` | `magnitude_only` | MAG2 |
| T7 | `B11:T7:broader_measurement_status` | `broader_measurement_status` | BMS7 |
| D7 | `B11:D7:unresolved_pending_data` | `unresolved_pending_data` | Not applicable |
| D7 | `B11:D7:actively_contested` | `actively_contested` | Not applicable |

Each reading record MUST carry its exact `reading_id` and `reading_label`. T7 records MUST also carry the exact `target_ref` shown above. D7 records MUST NOT invent a measurement target. Both alternative sets MUST carry `selection_state="unresolved"` and `selected_reading=null` for the B11 source case. The stable IDs are not an ordering, preference, or selection. The two fields form one invariant: `selection_state` MUST be exactly `unresolved` or `resolved`; when it is `unresolved`, `selected_reading` MUST be null; when it is `resolved`, `selected_reading` MUST equal exactly one `reading_id` contained in that alternative set. No third state, missing field, contradictory pair, or legacy `selection` field is permitted.

1. **magnitude_only**: `target_ref=MAG2`. This reading says that the Turn-7 mention targets the magnitude aspect of O2. It does not assert a magnitude value.
2. **broader_measurement_status**: `target_ref=BMS7`. BMS7 is a positive, typed `BroaderMeasurementScopeDescriptor` representing the unresolved broader scope of the phrase. It is a semantic scope descriptor/placeholder, not a claim that a particular broader measurement, status, value, instrument, or evidence item exists.

BMS7 is a closed object. Its complete required field set is exactly:
- identity field `id="BMS7"`;
- type field `type="BroaderMeasurementScopeDescriptor"`;
- descriptor field `descriptor_kind="broader_than_magnitude"`;
- descriptor field `anchored_to_mention="M7"`;
- descriptor field `resolution_state="unresolved"`.

The three descriptor fields above are the complete descriptor-field set; `id` and `type` are identity/type fields, not additional descriptor fields. No additional properties are permitted (`additionalProperties=false`). In particular, BMS7 MUST NOT contain `denotation`, numeric value, estimate, measurement result, evidence reference, selected-world referent, or any unlisted property. A validator MUST reject an unknown property rather than silently discard or preserve it.

BMS7 MUST NOT be typed as `MeasurementAspect`, `MeasurementResult`, `Observation`, `Evidence`, or `MagnitudeUnresolvedQualification`. It MUST be distinct from MAG2 and G6.

The common projection for the broader reading is therefore an explicit target reference to BMS7, while preserving that BMS7 is an unresolved scope descriptor rather than a concrete real-world referent. A validator must check the positive reference and the descriptor constraints; checking only that a target is absent is non-conformant.

No reading is selected in the B11 source case. Neither `occurs_in_context`, `has_target`, target co-presence, nor the existence of BMS7 selects a T7 reading.

## 4. Measurement mention and context

The canonical contextual fact is:

`occurs_in_context(M7,O2)`

This means only that the ambiguous Turn-7 noun occurs in the discourse context concerning O2. It does not determine the denotation or full scope of either reading.

The canonical alternative-set attachment is:

`has_target(M7,T7)`

T7 is owned by M7. Its readings and target references are explicit. Context is not target scope.

## 5. Status attribution and status condition

The common status-attribution record is:

`StatusAttribution(holder=A, status_id=S7, target=M7, label="disputed")`

All four roles are mandatory and distinct. No role is inferred from co-presence, accessibility, or English names.

| Candidate | Required encoding | Projection |
|---|---|---|
| A — graph | Binary edge `attributes_status(S7,M7)`; S7 node has required typed fields `holder_id=A`, `label="disputed"`. | The four-role record above. |
| B — DRS | Exactly four-role condition `attributes_status(A,S7,M7,"disputed")`. | The four-role record above. |
| C — typed AST | S7 is an `AttributedEpistemicLabel` with `holder=A`, `target_ref=M7`, `label="disputed"`. | The four-role record above. |

For A, exactly one node with `id=S7` must exist. Validate fields at JSON Pointer templates `/nodes/{i}/attributes/holder_id` and `/nodes/{i}/attributes/label`, where `{i}` is replaced by the decimal array index before RFC 6901 evaluation. A binary edge without both fields fails. The old A edge to O2, old B three-role overload, and old C target T7 all fail.

The attributed condition is:

`StatusCondition(status_id=S7, condition_kind="pending_on", evidence_ref=E2)`

This is distinct from the attribution record. It does not select a D7 reading.

### 5.1 Candidate projections for SC7

| Candidate | Required encoding | Exact projection |
|---|---|---|
| A — graph | A distinct `StatusCondition` node SC7 with typed fields `status_ref=S7`, `condition_kind="pending_on"`, `evidence_ref=E2`; a typed `has_status_condition(S7,SC7)` edge. | `StatusCondition(S7,"pending_on",E2)` |
| B — DRS | Exactly four-role predicate `status_condition(SC7,S7,"pending_on",E2)`, where the first role is the stable condition identity and the remaining roles are status, condition kind, and evidence reference. | Same record, with identity preserved. |
| C — typed AST | A typed `StatusCondition` node SC7 with `status_ref=S7`, `condition_kind="pending_on"`, `evidence_ref=E2`; S7 contains the explicit field `status_condition_ref=SC7`. | Same record. |

For A and C, the fields are mandatory and typed; a free-text label or an untyped edge is insufficient. In C, S7 MUST reference SC7 through the explicit `status_condition_ref=SC7` field; an unqualified statement that SC7 is merely “referenced by S7” is invalid. No candidate may encode the condition both as an independently authored node and an independently authored predicate. A derived projection is allowed, but there must be one authoritative source in that candidate's encoding.

Normative rule: `StatusCondition(S7,"pending_on",E2)` MUST NOT create, imply, or update a selected-reading field in D7. D7 remains unresolved unless an explicit disambiguating act occurs in the source dialogue and is recorded with provenance. The B11 source case contains no such act.

## 6. D7 alternatives

D7 contains exactly the two stable reading records:
- `B11:D7:unresolved_pending_data`, label `unresolved_pending_data`;
- `B11:D7:actively_contested`, label `actively_contested`.

For B11, `selection_state="unresolved"` and `selected_reading=null`. The status condition's pending-on relation is not evidence that the first reading was selected. Both readings remain available alternatives.

## 7. Alternative-set ownership and comparison state

The comparison state is:

`D=(P,T,C,A,E,K,H,R,Q,U,M,S,G)`

For B11:
- M owns M7, its contextual anchor, T7 attachment, and BMS7 descriptor. BMS7 is a target descriptor within M's measurement-mention subgraph; it is not owned by G, S, or U.
- S owns S7, its holder/label/target, SC7 and D7 attachment.
- G owns MAG2 and G6 with their distinct types and dependencies. MAG2 is a measurement-aspect descriptor; G6 is the Turn-6 qualification. Neither owns BMS7.
- U is only an index of references to T7 and D7; it does not own or redefine their readings.

T7 is owned by M7; D7 is owned by S7. U entries MUST reference the exact alternative-set IDs and the four stable reading IDs defined in §3/§6, and MUST NOT contain duplicate alternative definitions. An owner/index disagreement, missing reading ID, duplicate reading ID, or mismatched label/target is a conformance failure.

## 8. Turn-6 magnitude qualification

Canonical facts:
- `aspect_of(MAG2,O2)`;
- G6 has type `MagnitudeUnresolvedQualification`;
- `qualifies(G6,O2)`;
- `supported_by(G6,E2)`;
- E2 is marked incomplete.

The magnitude-unresolved meaning is carried by G6's type plus its qualification relation. A separate `magnitude_unresolved` predicate is not independently authored. If retained as a compatibility alias, it is derived only from the canonical representation and cannot contradict it.

There is no numeric value or measurement result on MAG2, G6, or BMS7 in this B11 case. MAG2 is the aspect targeted by one possible reading; G6 is the independent Turn-6 qualification; BMS7 is the unresolved broader-scope descriptor.

## 9. Correction and current-use semantics

A correction event has a stable identity and typed context:

`CorrectionEvent(id, participant, target_context_id, old_version_ref, proposed_replacement_ref, source_turn)`

In this record, `participant` identifies the participant whose current-use state is tracked. It does not identify the correcting speaker. The correcting speaker is the speaker of `source_turn`; the event author and tracked-current participant MUST NOT be conflated. For the B11 source case, the tracked-current participant is A, while the correction is uttered by C.

`target_context_id` is a stable, non-empty identifier for the proposition/discourse slot being corrected. It is not free text and is not inferred from nearby content. For the B11 correction case, `B11:correction-context-1` is an opaque stable identifier for the single correction-target discourse slot under test. It does not encode the correcting speaker's identity or add a proposition-level interpretation; the participant is separately identified by the source turn.

Three facts remain separate:
1. the correction event occurred;
2. the event proposed a replacement;
3. a replacement became current for the participant and target context.

A correction alone never changes current use. Historical content remains in H.

### 9.1 Candidate projections

- **A — graph:** event node with typed fields for tracked participant, `target_context_id`, `old_version_ref`, `proposed_replacement_ref`, and `source_turn`; explicit `corrects(event,old_version)` and `proposes_replacement(event,new_version)` edges. A distinct `InitialCurrent` node has typed fields `participant=A`, `target_context_id="B11:correction-context-1"`, `version_ref=claim_1`. Only an explicit `replaces_for_current_use(event,new_version)` edge changes current use.
- **B — DRS:** a correction condition with the same event ID and typed roles; a separate `initial_current(A,"B11:correction-context-1",claim_1)` condition is mandatory; a separate `current_use_update(event_id,participant,target_context_id,prior_current_version,new_current_version)` condition changes current use.
- **C — typed AST:** a typed `CorrectionEvent` with the same fields; a separate `InitialCurrent` node is mandatory for each tracked participant/context pair and has `participant=A`, `target_context_id="B11:correction-context-1"`, `version_ref=claim_1` in the B11 source fixture; a separate `CurrentUseUpdate` node references the event and the exact prior/new versions.

### 9.2 Deterministic ordering

Events for the same (participant, target_context_id) are ordered by source-turn order; source_turn values must be unique within that key.

Before the first correction event for each `(participant, target_context_id)` pair, the input MUST contain exactly one typed initialization record:

`InitialCurrent(participant, target_context_id, version_ref)`

`InitialCurrent` declares the version already current immediately before the first correction event in that key. It is an explicit input fact, not a value inferred from the first correction's `old_version_ref`, nearby content, or array order. The record MUST reference an existing version in the same correction context. Missing or duplicate initialization records fail validation. For the B11 source fixture, the initial record is exactly `InitialCurrent(participant=A, target_context_id="B11:correction-context-1", version_ref=claim_1)`, reflecting the pre-correction current claim identified in the source case.

For this contract, `participant` in the current-use key identifies whose current-use state is tracked; it is not necessarily the correction-event author. The correction author remains separately recorded by the event's source-turn role. A current-use update MUST name the tracked participant explicitly.

At each event, `old_version_ref` MUST equal the version that was current immediately before that event, as derived from `InitialCurrent` and all preceding explicit current-use updates for the same key. A current-use update, if present, MUST select exactly that event's `proposed_replacement_ref`. If no current-use update is present, the current version does not change.

Therefore, if correction E1 proposed X but did not make X current, and later correction E2 occurs, E2's `old_version_ref` must still identify the version that remained current after E1—not E1's unadopted proposal. E2 may not claim to supersede a version that was never current. If E2 explicitly updates current use, the current version becomes E2's proposed replacement.

At any point there is at most one current version per `(participant, target_context_id)`. Two incompatible current-use updates at the same source-turn position, or an update whose prior version does not match the derived current version, fail. Historical correction events and proposals remain in H.

## 10. Closed forbidden-fact projection checks

This section defines a deterministic check over an explicit canonical projected-fact set. It does NOT define a general entailment engine and MUST NOT claim to decide whether a proposition is semantically entailed by arbitrary source content.

For each candidate fixture, a candidate adapter MUST produce a finite `ProjectedFactSet` by applying only the candidate-to-projection mapping specified in this contract. The adapter MUST NOT add facts by open-ended inference, world knowledge, lexical guessing, or co-presence. Each projected fact MUST retain its source-node/edge reference so a failure can be traced.

The following list is closed for B11 v0.3; it is not a general ontology. A forbidden-fact test fails if and only if the corresponding forbidden predicate is present in the explicit projected fact set for the mutation fixture. If it is absent, the result is only `forbidden_fact_not_emitted`; it is NOT evidence that the source semantically entails no such fact.

| Forbidden projected fact | Meaning |
|---|---|
| `denies_content(x)` | A participant denies the proposition content x. |
| `denies_reading(x)` | A participant denies or rejects alternative reading x. |
| `false_claim(x)` | x is represented as false, rather than merely unverified. |
| `negative_telemetry(x)` | Telemetry is asserted to show the opposite/absence of x. |
| `causal_nonrelation(c,x)` | A causal relation between c and x is explicitly denied. |

Counterexample rules:
- **Non-endorsement:** a `does_not_endorse` relation MUST NOT cause the candidate adapter to emit `denies_content` or `denies_reading` into the canonical projected-fact set. Positive control: non-endorsement and the proposition/readings coexist without either forbidden fact.
- **Unverified assertion:** `asserts(C,O2)` plus `not_independently_verified(O2)` MUST NOT cause the candidate adapter to emit `false_claim(O2)` or `negative_telemetry(O2)` into the canonical projected-fact set. Positive control: assertion and unverified status coexist.
- **Causal commitment removal:** removing a causal commitment from a current replacement MUST NOT cause the candidate adapter to emit `causal_nonrelation(c,O2)` into the canonical projected-fact set. The causal question remains open in Q. Positive control: no current causal commitment and no negative causal fact.

These are explicit projected-fact assertions, not tests of object presence or unrestricted semantic entailment. Each test MUST inspect the complete projected fact set and assert that the forbidden predicate is absent. A candidate need not have native syntax for these negative predicates; its adapter MUST still be checked for accidentally emitting them. The validator's report MUST distinguish `forbidden_fact_emitted` from `forbidden_fact_not_emitted` and MUST NOT label the latter as proof of semantic non-entailment.

## 11. Candidate-specific requirements

### A — Graph
Required distinct nodes: O2, E2, MAG2, G6, M7, T7, BMS7, S7, D7, SC7.
Required explicit relations/fields:
- `aspect_of(MAG2,O2)`;
- `qualifies(G6,O2)`, `supported_by(G6,E2)`, E2 incomplete;
- `occurs_in_context(M7,O2)`, `has_target(M7,T7)`;
- T7 has the two typed reading records and exact stable IDs defined in §3, each with explicit `target_ref`: MAG2 and BMS7;
- T7 has `selection_state="unresolved"` and `selected_reading=null`;
- BMS7 has exactly five fields: `id`, `type`, and the three descriptor fields defined in §3; no additional properties or forbidden value/evidence fields;
- `attributes_status(S7,M7)`, with S7 holder A and label “disputed”;
- SC7 node plus `has_status_condition(S7,SC7)`, with the exact fields in §5.1;
- T7 belongs to M7; D7 belongs to S7; U indexes those IDs and all four stable reading IDs;
- T7 and D7 both have `selection_state="unresolved"` and `selected_reading=null`.

### B — DRS-inspired updates
K7 may introduce these entities together; co-presence has no semantic effect. Required predicates have exact signatures and typed roles:
- `attributes_status(A,S7,M7,"disputed")`;
- `status_condition(SC7,S7,"pending_on",E2)`;
- `occurs_in_context(M7,O2)`;
- `has_target(M7,T7)`;
- T7 contains exactly the two reading records and IDs in §3, with `target_ref=MAG2` and `target_ref=BMS7`;
- T7 and D7 have explicit unresolved selection state and null selected-reading fields;
- BMS7 is typed and constrained as in §3;
- explicit ownership/index references for T7 and D7;
- no active legacy three-role `attributes_status` overload.

### C — Typed AST
The registry must define distinct types `MeasurementMention` (M7), `MeasurementAspect` (MAG2), `BroaderMeasurementScopeDescriptor` (BMS7), `MeasurementTargetAlternatives` (T7), `MeasurementTargetReading` (the two T7 reading records), `AttributedEpistemicLabel` (S7), `DisputedStatusAlternatives` (D7), `DisputedStatusReading` (the two D7 reading records), and `StatusCondition` (SC7). Every reference described above must be typed and validated. C must not use T7 itself as S7's target. `ResolveReference` MUST use the same alternative-selection fields as T7 and D7: `selection_state` and `selected_reading`. The legacy field `selection` is forbidden. For this B11 source case, `selection_state="unresolved"` and `selected_reading=null`; the constructor name MUST NOT override these fields.

## 12. Migration and source-of-truth

Before implementation, prepare a migration table mapping every canonical record and candidate projection in §§2–11 to:
- exact registry ID / constructor;
- exact signature and argument roles;
- exact type and field constraints;
- exact projection rule;
- exact negative/positive mutation test.

Remove or explicitly deprecate stale normalization requirements that do not match the versioned registries. Update A/B/C registries, fixtures and candidate semantics only after v0.3 acceptance. Keep v0.1/v0.2 immutable and mark them superseded only after acceptance. Structural validation, reference validation, type validation and semantic conformance must be separately reported.

## 13. Fourteen acceptance counterexamples

All fourteen must have a structurally valid negative mutation where applicable and a positive control. The projection validator must inspect the complete projected-fact set, not strings or object presence.

1. Old B three-role status attribution has no target → reject; four-role explicit M7 target → pass.
2. Co-presence in K7 creates links → reject; only explicit role-bearing links project → pass.
3. A status edge targets O2 → reject; edge targets M7 and context link targets O2 → pass.
4. C status label targets T7 → reject; label targets M7 → pass.
5. Correction proposal without current-use update changes current version → reject; historical proposal only → pass.
6. Two incompatible active current updates or stale prior-version reference → reject; ordered update whose prior version equals actual current version → pass.
7. Non-endorsement mutation emits `denies_content` or `denies_reading` into the projected-fact set → reject; non-endorsement coexists without either emitted fact → pass.
8. Assertion plus not independently verified emits `false_claim` or `negative_telemetry` into the projected-fact set → reject; assertion and unverified status coexist without either emitted fact → pass.
9. Supersession deletes or falsifies historical content → reject; old version remains in H and is merely not current → pass.
10. Removal of causal commitment emits `causal_nonrelation` into the projected-fact set → reject; causal question remains open without a negative fact → pass.
11. G6 is a T7 reading/target/child/alias, MAG2/G6 share ID or type, MAG2 carries a value/evidence item, or BMS7 is a concrete result/evidence item → reject; MAG2 and G6 remain distinct and BMS7 is a constrained unresolved descriptor → pass.
12. `ResolveReference` uses legacy `selection` or has a missing/contradictory `selection_state`/`selected_reading` pair → reject; `selection_state="unresolved"` with `selected_reading=null` projects unresolved → pass.
13. A T7/D7 reading has a missing or duplicate stable ID, a label/target inconsistent with §3, or either set is marked selected → reject; the four exact reading IDs, labels, targets, and unresolved selection fields → pass.
14. Candidate B omits SC7 identity, duplicates it, or binds the pending-on condition to a different status/evidence reference → reject; the four-role `status_condition(SC7,S7,"pending_on",E2)` preserves the stable identity and exact roles → pass.

## 14. Readiness gates

Separate decisions are mandatory:
- **Specification readiness:** independent reviewer confirms §§1–13 are unambiguous and implementable.
- **Projection-validator readiness:** all thirteen negative mutations and positive controls are implemented and pass at an exact commit. This does not certify unrestricted semantic entailment.
- **Independent encoding readiness:** revised A/B/C fixtures independently encode the same canonical projection, with registries and normalization aligned.
- **Blind reconstruction readiness:** remains blocked until the preceding gates pass, tests pass on the supported Python matrix at the exact reviewed commit, and an independent reviewer inspects the implementation.

Passing these gates establishes only B11-specific conformance for these fixtures. It does not establish cross-model fidelity, candidate superiority, general representation-family completeness, or readiness of NOEMA as a language.


## 15. Revision trace and scope of this resolution

This resolution draft addresses the five blocking findings from the independent review of exact revision `9ec2282fd4b89c19a96e6edd5e46352e143ce05a`:

1. §9.2 now requires one explicit `InitialCurrent` record for each tracked participant/context pair and supplies the B11 initial value.
2. §7 assigns BMS7 to M's measurement-mention subgraph and keeps MAG2/G6 in G.
3. §3 closes the BMS7 object shape and forbids unknown properties; §11's field-count wording is replaced by the exact closed field list.
4. §10 defines a finite, explicit projected-fact check and explicitly disclaims unrestricted entailment inference.
5. §§5.1 and 11.C use explicit SC7 and alternative-selection reference fields; the legacy `selection` field is forbidden in favor of `selection_state` plus `selected_reading`.
6. §§5.1 and 11.B now preserve SC7 as an explicit stable identity in Candidate B's DRS projection; §11.A states the exact BMS7 five-field closed shape (two identity/type fields plus three descriptor fields).

This document remains a proposal. It does not authorize implementation, does not claim that tests have run, does not select Candidates A/B/C, and does not establish semantic fidelity or a ratified NOEMA standard.
