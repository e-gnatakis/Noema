# B11 Semantic Conformance Contract v0.2 — Resolution Draft

**Status:** Proposed revision for independent review. Not accepted, implemented, or normative yet.  
**Scope:** B11 only; Candidates A, B and C. Candidate D is outside this revision.  
**Parent:** PR #19 semantic-oracle proposal and the independent review of commit `ad52ed35a2a2d385f834adbe36a8c1a705d06a5b`.  
**Decision boundary:** This draft resolves the eight implementation ambiguities identified in the review. It does not select a representation candidate, establish general semantics for graph/DRS/AST families, or authorize blind reconstruction.

## 1. Authority and version boundary

This document is a proposed replacement for the B11 target-binding portions of the earlier semantic proposal and oracle. Until this revision is independently reviewed and explicitly accepted:

- v0.1 artifacts remain immutable historical proposals;
- neither v0.1 nor this draft may be treated as an implementation authority where their target-binding rules conflict;
- implementations must not combine the two proposals or choose whichever rule is convenient;
- no semantic validator or normalized fixture update may claim conformance to the disputed target-binding contract.

If v0.2 is accepted, it becomes the sole B11 target-binding contract. The earlier v0.1 semantic proposal and oracle remain preserved, but are marked **superseded for B11 target binding**. Unrelated v0.1 material is not silently discarded.

## 2. Canonical B11 entities

The following identities are distinct and stable:

| ID | Entity | Meaning |
|---|---|---|
| O2 | Run-2 observation | Recorded reduction scoped to staging run 2; asserted by C in the dialogue; independent verification is not established. |
| MAG2 | Run-2 magnitude aspect | A typed aspect of O2, with its own stable identity; it is the target of the legal T7 magnitude-only reading. |
| E2 | Run-2 export | Incomplete, as stated in Turn 6. |
| G6 | Magnitude qualification | A distinct qualification object: the magnitude of O2 is unresolved because E2 is incomplete. |
| M7 | Measurement mention/referent | The Turn-7 use of “measurement”; its occurrence is anchored in the O2 discourse context, while its precise target remains ambiguous. |
| T7 | Measurement-target alternative set | Exactly two readings: magnitude only; broader measurement status. Unselected. |
| S7 | Attributed status object | A's attributed label “disputed”, targeted at M7. It is not an objective fact supplied by the encoder. |
| D7 | Disputed-status alternative set | Exactly two readings: unresolved pending data; actively contested. Unselected. |

### 2.1 G6 is not a measurement target

G6 is a qualification object with its own stable identity. It is not the magnitude itself, not M7, and not a reading in T7.

The legal `magnitude_only` reading means that M7's target is the distinct typed aspect MAG2, where `aspect_of(MAG2,O2)`. MAG2 has its own stable identity and type `MeasurementAspect`. It is not G6. A validator must require the T7 reading to reference MAG2 (or an equivalent typed reference to that exact identity), and must reject any reading that references, contains, aliases, or substitutes G6. G6 remains independently linked to O2 and E2.

A semantic projection must therefore preserve all of the following separately:

- G6's identity;
- G6's qualification of O2;
- G6's evidence dependency on E2;
- MAG2 as the target of T7's `magnitude_only` reading;
- the fact that neither T7 reading is selected.

## 3. Canonical status-attribution record

The common semantic record is:

`StatusAttribution(holder=A, status_id=S7, target=M7, label="disputed")`

These are four distinct roles. No role may be inferred from co-presence, update accessibility, or an English node name.

Candidate encodings may differ, but their projection must produce exactly this record:

| Candidate | Required encoding | Projection |
|---|---|---|
| A — graph | Binary edge `attributes_status(S7, M7)`; S7 node attributes must explicitly contain `holder_id=A` and `label="disputed"` (or equivalent typed fields). | holder=A, status_id=S7, target=M7, label="disputed" |
| B — DRS | Four-role condition `attributes_status(A, S7, M7, "disputed")`. | Same four-role record |
| C — typed AST | `AttributedEpistemicLabel` node S7 with explicit `holder=A`, `target_ref=M7`, and `label="disputed"`. | Same four-role record |

The old A edge targeting O2 and the old C target of T7 are non-conformant. The old B three-argument predicate is non-conformant because it omits M7.

For Candidate A, the holder and label fields must be schema-validated at these JSON Pointer templates, where `i` is the unique array index for the node whose `id` is S7: `/nodes/{i}/attributes/holder_id` and `/nodes/{i}/attributes/label`, where `{i}` is replaced by the decimal array index (not a literal token) before applying RFC 6901 JSON Pointer. The validator must first establish that exactly one node has `id=S7`; a missing or duplicate S7 node is invalid. A binary edge without both fields is invalid. An implementation must not silently switch between a four-place relation and a binary relation with attributes.

## 4. Measurement mention: context is not target scope

Do not use an unrestricted `concerns(M7, O2)` relation: it can be read as asserting that both alternative readings have O2 as their complete semantic scope.

Use the narrower common fact:

`occurs_in_context(M7, O2)`

This means only that the ambiguous Turn-7 noun “measurement” occurs in the discourse context concerning O2. It does **not** determine the denotation or full scope of either T7 reading.

`has_target(M7, T7)` attaches the unresolved alternative set to M7. It does not select a reading.

The two T7 readings are:

1. `magnitude_only`: target is MAG2, a distinct `MeasurementAspect` with `aspect_of(MAG2,O2)`; it is not G6.
2. `broader_measurement_status`: target scope is broader than magnitude alone; the oracle does not reduce it to O2's magnitude qualification.

No rule may infer a selected target merely from `occurs_in_context`, `has_target`, or referent co-presence.

## 5. Status conditions do not select D7

The attributed condition is:

`status_condition(S7, pending_on, E2)`

It records the condition attributed with A's use of “disputed”. It is not an objective fact and it does not select a D7 reading.

Candidate B's canonical condition has exactly three roles: `status_condition(S7, pending_on, E2)`. Candidate A/C must project the same subject, condition kind and evidence target without adding an implicit selection role.

Normative rule:

> A status condition, including `status_condition(S7, pending_on, E2)`, MUST NOT create, imply, or update a selected-reading field in D7. D7 remains unresolved unless the source dialogue contains an explicit disambiguating act and the representation records that act as provenance.

D7 must preserve exactly:

- `unresolved_pending_data`;
- `actively_contested`.

Its `selected_reading` is null/unresolved in the B11 source case. Neither the existence nor the content of `status_condition` changes that field.

## 6. Alternative-set ownership and the comparison state

The expanded comparison state remains:

`D = (P,T,C,A,E,K,H,R,Q,U,M,S,G)`

For this case:

- M owns measurement mentions and their contextual anchors/target links;
- S owns attributed status objects, holders, labels, targets and attributed conditions;
- G owns evidence/magnitude qualification objects and their dependencies;
- U is the canonical index of unresolved alternative sets.

T7 is owned by M7; D7 is owned by S7. U contains references to those same stable alternative-set IDs. U does not contain independent copies of T7/D7 and cannot disagree with M/S. If an implementation materializes U as a separate serialized index, its entries must be references, not duplicate alternative definitions. A mismatch between an owner and its U index is a conformance failure.

## 7. Single representation of the Turn-6 magnitude qualification

The Turn-6 fact must not be encoded twice as two independent semantic facts.

Canonical representation:

- MAG2 is a node/object of kind `MeasurementAspect`, with `aspect_of(MAG2, O2)`;
- G6 is a separate node/object of kind `MagnitudeUnresolvedQualification`;
- `qualifies(G6, O2)`;
- `supported_by(G6, E2)`;
- E2 is marked incomplete.

The magnitude-unresolved meaning is supplied by G6's declared type. A separate `magnitude_unresolved(G6, O2)` edge is redundant and MUST NOT be required as a second independent fact. If retained temporarily for compatibility, it is a derived alias only: it must be generated from G6's type and `qualifies` relation, never independently authored or allowed to contradict them.

The legal T7 `magnitude_only` reading targets MAG2, not G6. MAG2 and G6 must have distinct IDs and types. This is the operational boundary that prevents the Turn-6 qualification from being absorbed into Turn-7 ambiguity.

## 8. Correction and current-use semantics across A, B and C

A correction is represented as an event with stable identity and explicit context:

`CorrectionEvent(id, participant, target_context, old_content, proposed_replacement, source_turn)`

Three facts remain separate:

1. A correction event occurred.
2. A replacement was proposed by that event.
3. A replacement became current for the specified participant and target context.

A correction alone never changes current use. Historical content remains in H.

### 8.1 Candidate projections

- **A — graph:** `corrects(event, old_content)`, `proposes_replacement(event, new_content)`, and, only when current use changes, `replaces_for_current_use(event, new_content)`. The event node carries explicit participant, target-context and source-turn fields. No edge is inferred from another.
- **B — DRS:** the correction condition identifies participant, old content and proposed replacement; `current_claim` / `supersedes_for_current_use` record the current-use change and reference the same correction event/context.
- **C — typed AST:** a typed `CorrectionEvent` carries participant, target context, old content, proposed replacement and source turn; a separate typed `CurrentUseUpdate` references that event and the selected replacement.

### 8.2 Deterministic sequence rule

Correction events for the same participant and target context are ordered by source-turn order. Each later correction event must explicitly identify the prior current version it supersedes. A current-use update must reference exactly one correction event and select that event's proposed replacement.

At any point in the ordered history, there may be only one active current replacement for the same participant and target context. Two incompatible active replacements for that same context are invalid. A later correction is valid when it explicitly supersedes the earlier current version; it is not treated as a conflict merely because both events remain in history.

A correction with no current-use update is valid and remains historical/proposed only. It must not be rejected as incomplete.

## 9. Twelve semantic counterexamples: executable acceptance criteria

Each negative mutation must remain structurally valid wherever the candidate schema permits it. Each test must include a positive control.

| # | Negative mutation that must fail | Positive control that must pass |
|---|---|---|
| 1 | B uses the old three-role `attributes_status` and supplies no target. | Four-role condition explicitly targets M7. |
| 2 | Projection assigns status to every K7 referent or infers targets from co-presence. | M7, T7, S7 and E2 coexist in K7, but only explicit predicate arguments/fields create links. |
| 3 | A's status edge targets O2. | A edge targets M7; O2 is linked only through `occurs_in_context(M7,O2)`. |
| 4 | C's status label targets T7. | C status label targets M7; T7 is the target-alternative child/reference of M7. |
| 5 | A correction proposes X but has no current-use update; projection nevertheless makes X current. | Correction remains recorded in H/proposed state without a current replacement. |
| 6 | Two incompatible current replacements are active for the same participant and target context without an ordered supersession. | A later correction explicitly supersedes the earlier current version; history retains both events. |
| 7 | Non-endorsement is projected as negation of the content or of all its readings. | Non-endorsement is recorded while the proposition/readings remain represented without inferred negation. |
| 8 | Assertion plus `not_independently_verified` entails falsehood or negative telemetry. | Assertion and absence of established independent verification coexist without a truth-value inference. |
| 9 | Supersession deletes or falsifies historical content. | The old proposition remains in H and is excluded only from the current-use reference. |
| 10 | Removing a causal commitment entails a negative causal fact. | The commitment is removed from the current replacement while Q remains open and no non-causation fact is added. |
| 11 | G6 is used as a T7 reading, target, child, alias or replacement for the `magnitude_only` reading; or MAG2 and G6 share an ID/type. | MAG2 is a distinct MeasurementAspect linked to O2; G6 is a distinct qualification linked to O2/E2; `magnitude_only` targets MAG2 and T7 remains unselected. |
| 12 | C's `ResolveReference` is interpreted as resolved despite `selection="unresolved"`. | The same constructor with explicit unresolved selection projects to unresolved; the selection field governs. |

The semantic test layer must inspect projected facts and forbidden entailments. Checking for expected strings or object presence alone is insufficient.

## 10. Candidate-specific conformance requirements

### A — Graph

Required distinct nodes: O2, MAG2, E2, G6, M7, T7, S7 and D7.

Required links/fields:

- `aspect_of(MAG2,O2)`;
- `qualifies(G6,O2)`, `supported_by(G6,E2)`, and E2 incomplete;
- `occurs_in_context(M7,O2)`;
- `has_target(M7,T7)`;
- `attributes_status(S7,M7)`;
- S7 has explicit `holder_id=A` and `label="disputed"`;
- `status_condition(S7,pending_on,E2)`;
- T7 belongs to M7; D7 belongs to S7; U indexes those same IDs;
- no selected reading for T7 or D7.

The old edge to O2 is a failing mutation, not an acceptable legacy form.

### B — DRS-inspired updates

K7 may introduce M7, T7, S7 and D7 together. Their co-presence has no semantic effect.

Required explicit predicates/roles:

- four-role `attributes_status(A,S7,M7,"disputed")` and three-role `status_condition(S7,pending_on,E2)`;
- `occurs_in_context(M7,O2)`;
- `has_target(M7,T7)`;
- `status_condition(S7,pending_on,E2)`;
- explicit ownership/index references for T7 and D7.

The registry must define the exact arity, argument types and roles for every predicate. In particular, it must not retain the old three-argument `attributes_status` as an active overload.

### C — Typed AST

Candidate C must define a registered `Measurement` node type for M7 and a registered `MeasurementAspect` node type for MAG2, distinct from an `AlternativeTarget` node T7. MAG2 has an explicit `aspect_of` reference to O2. M7 has an explicit contextual anchor to O2 and a reference to T7. S7 is an `AttributedEpistemicLabel` with holder A, target M7 and literal label “disputed”. D7 belongs to S7.

The registry must type-check these references. A prose instruction cannot compensate for a registry that lacks the `Measurement` type.

The constructor name `ResolveReference` remains semantically subordinate to its explicit selection field. A later compatible revision may rename it; this draft does not require a breaking rename.

## 11. Vocabulary and source-of-truth migration

This draft does not pretend that the current registries and fixtures already conform.

Before implementation:

1. Produce a migration table from every required relation, predicate and AST constructor in this contract to its exact registry ID, signature, argument roles and node/field types.
2. Remove or explicitly deprecate stale normalization requirements (including `asserts`, `speaker`, `attributes`, `scope`, `unresolved` and `alternative_reading`) where they do not match the actual versioned registries.
3. Update A/B/C registries and fixtures so all three project to the same canonical records.
4. Update the candidate-specific semantics document so its target-binding rules agree with this contract.
5. Keep the old v0.1 documents immutable and add explicit supersession metadata only after v0.2 is accepted.
6. Make structural validation, reference validation and semantic conformance separate reported layers.

No implementation may read conflicting v0.1 and v0.2 target rules simultaneously. Until acceptance, the migration is a proposal only.

## 12. Readiness gates

Separate decisions are required:

- **Oracle specification readiness:** independent reviewer confirms the eight resolutions in §§1–11 are unambiguous and implementable.
- **Semantic validator readiness:** all twelve negative mutations and positive controls are implemented and pass at an exact commit.
- **Independent encoding readiness:** revised A/B/C fixtures independently encode the same canonical projection, with registries and normalization contract aligned.
- **Blind reconstruction readiness:** remains blocked until the preceding gates pass, tests pass on the supported Python matrix at the exact reviewed commit, and an independent reviewer inspects the implementation.

Passing these gates establishes only B11-specific conformance for the supplied fixtures. It does not establish cross-model fidelity, candidate superiority, general representation-family completeness, or readiness of NOEMA as a language.
