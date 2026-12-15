# B11 Semantic Conformance Contract v0.3.2 — Working Draft

**Status:** Working normative-model draft for adversarial review. Not accepted, implemented, or ratified. No validator or fixture conformance is claimed.
**Scope:** B11 source case, Candidates A, B and C. Candidate D remains outside the A/B/C projection comparison.
**Baseline:** PR #26 head `0a4760bdbf439665edaf9143af3563a381bbc767`; independent reviews by GitHub and Grok both returned **REVISE AND RESUBMIT**.
**Companion register:** `B11-V0.3.2-INDEPENDENT-REVIEW-BLOCKER-REGISTER.md`.

This revision is intentionally a working draft. It replaces the defective comparison-state tuple with named records and states the canonical facts that every candidate must preserve. The candidate carrier schemas below are a first closed-shape proposal; they still require source-level fixture reconciliation and independent review before implementation.

## 1. Authority and version boundary

1. This file is a proposed successor to the v0.3.1 resolution draft.
2. v0.1, v0.2, v0.3 and v0.3.1 remain immutable historical proposals.
3. None of those versions may be combined with this draft to fill missing definitions.
4. This draft becomes the sole B11 target-binding authority only after independent review and explicit acceptance.
5. Until then, no fixture, validator, adapter, or benchmark result may claim conformance to v0.3.2.
6. This draft does not select A, B or C, establish empirical semantic fidelity, or authorize blind reconstruction.

The canonical comparison is defined in this file. Candidate-specific syntax is only a carrier for the canonical records; it cannot change their identity, roles, provenance, or meaning. The three family envelopes remain distinct: A is a graph, B is an ordered DRS update chain, and C is a typed recursive AST.

## 2. Closed case identity and turn order

### 2.1 Identifier namespace

All identifiers are case-local and unique across object kinds. A single ID cannot denote two objects or two types. The following IDs are reserved:

| ID | Type | Meaning |
|---|---|---|
| A, B, C | Participant | The three dialogue participants. |
| t1–t8 | Turn | The eight source turns. |
| RUN2 | TestRun | The staging Run-2 context. |
| B11:claim-slot:staging-reduction | TargetContext | Case-local discourse slot for the claim corrected from claim_1 to claim_2. The ID is assigned by this contract; its identity is grounded in the explicit correction/reference chain, not inferred from co-presence. |
| B11:plural-gold-v0.1 | SourceAnnotation | Frozen plural-annotation record in the B11 review packet. |
| B11:evidence-boundary-v0.1 | SourceAnnotation | Frozen source-packet evidence-boundary annotation. |
| P1 | Proposition | The content of A's initial broad causal-reduction claim. |
| P2 | Proposition | C's narrower proposition that a reduction was recorded in Run 2. |
| claim_1 | ClaimVersion | A's initial broad staging-reduction claim; content_ref=P1. |
| claim_2 | ClaimVersion | The narrower Run-2 recorded-reduction claim; content_ref=P2. |
| O2 | Observation | The Run-2 recorded-reduction observation asserted by C. |
| E2 | Export | The incomplete Run-2 telemetry export. E2 is never a correction event. |
| Q1 | OpenCausalQuestion | Whether the new routing policy caused the Run-2 reduction. |
| MAG2 | MeasurementAspect | Magnitude aspect of O2; not a numeric result. |
| G6 | MagnitudeUnresolvedQualification | Turn-6 qualification that the magnitude is unresolved because E2 is incomplete. |
| M7 | MeasurementMention | Turn-7 occurrence of the ambiguous word “measurement”, contextually anchored to O2. |
| T7 | MeasurementTargetAlternatives | The two Turn-7 measurement-target readings. |
| BMS7 | BroaderMeasurementScopeDescriptor | Unresolved broader-than-magnitude scope descriptor. |
| S7 | AttributedStatus | A's attributed “disputed” label, targeted at M7. |
| D7 | DisputedStatusAlternatives | The two readings of A's “disputed” label. |
| SC7 | StatusCondition | The condition that S7 is pending on E2. |
| B11:corr:1 | CorrectionEvent | C's Turn-3 correction proposal. |
| B11:update:1 | CurrentUseUpdate | A's Turn-4 adoption of the correction for current use. |
| B11:report:1 | ReportEvent | B's report of A's earlier claim. |
| B11:scope:3 | ScopeAlternatives | Turn-3 ambiguity about whether other runs were checked. |
| B11:current:8 | CurrentReferentAlternatives | Turn-8 ambiguity about the content of “the current claim”. |

No identifier is inferred from co-presence, English labels, array position, or another candidate's local node ID. Any additional identifier must be declared in the case registry before use.

### 2.2 Turn registry

The source turn table is closed and contains exactly:

| turn_id | sequence | speaker |
|---|---:|---|
| t1 | 1 | A |
| t2 | 2 | B |
| t3 | 3 | C |
| t4 | 4 | A |
| t5 | 5 | B |
| t6 | 6 | C |
| t7 | 7 | A |
| t8 | 8 | B |

A turn record has exactly `turn_id`, `sequence`, and `speaker_id`. `sequence` is a positive integer unique across the case. Every `source_turn` reference MUST resolve to exactly one turn. Temporal order is numeric sequence order only; lexical ordering of IDs is forbidden.

## 3. Canonical record model

The canonical model is a typed collection of objects plus a finite set of facts. It is not the undefined tuple `D=(P,T,C,A,E,K,H,R,Q,U,M,S,G)`. The symbols P/T/C/A/E/K/H/R/Q/U/M/S/G are not normative variables in v0.3.2.

### 3.1 Version and current-use records

A `Proposition` record has exactly `id`, `type="Proposition"`, `predicate`, and `arguments`. The argument object is closed per predicate:
- P1: `predicate="causal_reduction"`, arguments exactly `{"policy":"new_routing_policy","metric":"failed_handshakes","scope":"staging"}`.
- P2: `predicate="recorded_reduction"`, arguments exactly `{"observation_ref":"O2"}`.

P1 is the proposition content of claim_1; P2 is the proposition content of claim_2. P2 is about O2, but P2 and O2 are distinct objects.

A `ClaimVersion` record has exactly:

- `id`: `claim_1` or `claim_2`;
- `type`: `ClaimVersion`;
- `content_ref`: a declared Proposition ID;
- `introduced_by`: participant ID;
- `source_turn`: declared turn ID.

For this case:
- `claim_1` refers to P1, A's initial broad claim, introduced by A at t1.
- `claim_2` refers to P2, introduced by C at t3; P2 describes O2. P2 is not O2.

A `CorrectionEvent` record has exactly:

```json
{
  "id": "B11:corr:1",
  "type": "CorrectionEvent",
  "author": "C",
  "tracked_participant": "A",
  "target_context_id": "B11:claim-slot:staging-reduction",
  "old_version_ref": "claim_1",
  "proposed_replacement_ref": "claim_2",
  "source_turn": "t3"
}
```

`author` is the correcting speaker. `tracked_participant` is the participant whose current-use state is being corrected. They are distinct roles and MUST NOT be inferred from one another.

An `InitialCurrent` record has exactly `participant`, `target_context_id`, and `version_ref`. The B11 initial state is:

```json
{
  "participant": "A",
  "target_context_id": "B11:claim-slot:staging-reduction",
  "version_ref": "claim_1"
}
```

A `CurrentUseUpdate` canonical term has exactly five roles:

```
current_use_update(update_id, participant, target_context_id, prior_version_ref, new_version_ref)
```

The B11 update is:

```json
current_use_update(
  "B11:update:1",
  "A",
  "B11:claim-slot:staging-reduction",
  "claim_1",
  "claim_2"
)
```

Its provenance is separately fixed by:
- `adopted_at(B11:update:1,t4)`;
- `adopts_correction(B11:update:1,B11:corr:1)`.

This separation is mandatory: C proposes the correction at t3; A accepts and adopts it at t4. A correction proposal alone MUST NOT change current use.

The current version is derived by starting from exactly one `InitialCurrent` per (participant, target_context_id) key and applying explicit `CurrentUseUpdate` records in ascending adoption-turn sequence. The update's prior version MUST equal the derived current version immediately before adoption. The new version MUST be the proposal of the referenced correction event. Two updates for the same key at the same adoption-turn sequence are invalid. No update means no change.

### 3.2 History

History is an explicit set of declared ClaimVersion IDs, not an undefined H variable and not an inference from the absence of a deletion.

For B11:
- `claim_1` MUST remain present as a ClaimVersion after t4 and MUST be a member of the history set.
- `claim_2` MUST remain present as a ClaimVersion and is current after t4.
- Superseded-for-current-use is not deletion, falsification, or retraction.
- A history member MUST resolve to exactly one stored version object.
- A version that was current or proposed cannot be silently removed from the case record.

The required fact is `retained_in_history(claim_1)`. The current-use update and history membership are independent facts. A fixture that contains the update but omits claim_1 or its history membership fails.

### 3.3 Report, endorsement, and verification

The B11 report record is distinct from the reported claim:

```
reports(B11:report:1, reporter=B, source=A, content=claim_1, source_turn=t2)
does_not_endorse(B, claim_1)
self_reports_not_checked(B, telemetry, t5)
```

Reporting is not endorsement. Non-endorsement is not denial, contradiction, rejection of a reading, or falsification.

The case records `not_independently_verified(P2)`: the proposition is a participant assertion and the frozen packet supplies no independent telemetry verification. This does not mean P2 or O2 is false. B's self-report that B did not check telemetry is a separate participant fact and MUST NOT be generalized into a claim that no participant could have checked it.

The following implications are forbidden:
- `does_not_endorse(B,claim_1)` MUST NOT project `denies_content(claim_1)` or `denies_reading(...)`.
- `not_independently_verified(P2)` MUST NOT project `false_claim(P2)` or `negative_telemetry(P2)`.
- `reports(...)` MUST NOT transfer the source participant's endorsement to the reporter.

### 3.4 Observation, incomplete export, and magnitude

The canonical records are:
- P2: C's proposition that a reduction was recorded in Run 2; it is asserted at t3 and is not the same object as O2.
- O2: the observation described by P2, scoped to Run 2.
- E2: Run-2 telemetry export, marked incomplete by C at t6.
- MAG2: magnitude aspect of O2.
- G6: magnitude-unresolved qualification supported by E2.

Required facts:

```
asserts(C,P2,t3)
describes(P2,O2)
recorded_in(O2,staging_run_2)
not_independently_verified(P2)
incomplete(E2,t6)
aspect_of(MAG2,O2)
qualifies(G6,P2)
magnitude_of(G6,O2)
supported_by(G6,E2)
```

MAG2 is a closed object with exactly `id`, `type`, and `aspect_kind`:
```json
{"id":"MAG2","type":"MeasurementAspect","aspect_kind":"magnitude"}
```
No value, estimate, range, result, evidence, verification, or status field is permitted on MAG2. Unknown fields fail; they are not stripped.

G6 is a separate typed qualification object. It MUST NOT be a MAG2 alias, a T7 reading, a T7 target, a child of MAG2, or a numeric result. The magnitude-unresolved fact is represented once through G6 and its explicit relations; a compatibility alias may not be independently authored.

### 3.5 Causal uncertainty

Q1 is a typed `OpenCausalQuestion` with exactly:
- `id="Q1"`;
- `type="OpenCausalQuestion"`;
- `cause_ref` identifying the new routing policy;
- `effect_ref="O2"`;
- `status="open"`;
- `introduced_at="t3"`;
- `reaffirmed_at="t4"`.

Required facts:

```
open_causal_question(Q1)
causal_question_about(Q1,new_routing_policy,O2)
reaffirmed_open(Q1,t4)
```

The absence of a causal commitment from the current replacement is not a denial of causation. The open question MUST remain represented. `causal_nonrelation` is forbidden unless the source explicitly denies the causal relation; the B11 source case does not.

### 3.6 Measurement mention, target alternatives, and SC7

M7 is the Turn-7 mention of “measurement” and is contextually anchored to O2:

```
occurs_in_context(M7,O2)
has_target(M7,T7)
```

T7 is owned by M7. It contains exactly two closed reading records:

| reading_id | reading_label | target_ref |
|---|---|---|
| B11:T7:magnitude_only | magnitude_only | MAG2 |
| B11:T7:broader_measurement_status | broader_measurement_status | BMS7 |

A T7 reading has exactly `reading_id`, `reading_label`, and `target_ref`. Unknown properties (including `chosen`, `selected`, `selection`, or `is_selected`) fail.

BMS7 is exactly:

```json
{
  "id": "BMS7",
  "type": "BroaderMeasurementScopeDescriptor",
  "descriptor_kind": "broader_than_magnitude",
  "anchored_to_mention": "M7",
  "resolution_state": "unresolved"
}
```

Exactly five fields are allowed. The anchor MUST resolve to the unique M7 object. Unknown fields fail. In this B11 case, `resolution_state` MUST equal `unresolved`.

S7 is A's attributed label “disputed” and is targeted at M7, not O2, T7, BMS7, or a reading ID. The canonical fact is:

```
status_attribution(holder=A,status_id=S7,target=M7,label="disputed")
```

SC7 is the distinct condition object. The one canonical term for all candidates is:

```
status_condition(id=SC7,status_ref=S7,condition_kind="pending_on",evidence_ref=E2)
```

The stable identity SC7 is mandatory in every projection. Exactly one authoritative SC7 record exists per candidate. A graph node plus its required attachment edge, a DRS predicate, or a typed AST node/reference may encode it; the adapter emits the same canonical term. Redundant authored copies are invalid. If two carrier forms are present for migration/debugging, they must normalize identically and be marked as one source record, not two facts.

SC7 does not select a D7 reading. For this frozen B11 case, T7, D7, S3, and CR8 are all unresolved; v0.3.2 does not permit a resolved selection. A future benchmark revision may add a resolved state only with an explicit, typed disambiguation act and provenance.

### 3.7 Disputed-status alternatives

D7 is owned by S7 and contains exactly:

| reading_id | reading_label |
|---|---|
| B11:D7:unresolved_pending_data | unresolved_pending_data |
| B11:D7:actively_contested | actively_contested |

A D7 reading has exactly `reading_id` and `reading_label`. It has no `target_ref`; absence is required and JSON null is not an alternative encoding.

### 3.8 Other-run scope and Turn-8 current referent

The frozen plural-gold packet identifies two additional unresolved alternatives. v0.3.2 keeps them in the B11 scope rather than silently dropping them.

`B11:scope:3` is the Turn-3 scope alternative set:
- `B11:S3:other_runs_checked` — the wording is read as implying that other runs were checked;
- `B11:S3:other_runs_not_established` — the wording only says that a reduction was recorded in Run 2 and does not establish other-run results.

`B11:current:8` is the Turn-8 current-referent alternative set:
- `B11:R8:observation_plus_qualification` — current referent contains claim_2/O2 plus the incomplete-export/magnitude qualification;
- `B11:R8:plus_open_causal_question` — the same bundle also includes Q1.

Both sets are unresolved in the source case. S3 is introduced at t3 and CR8 at t8. The required Turn-8 facts are `refers_to_current(B,B11:current:8,t8)`, `excludes(B11:current:8,claim_1)`, and `does_not_endorse(B,B11:current:8)`. Each set has exactly two stable reading records. S3 readings have exactly `reading_id` and `reading_label`; their distinct labels preserve the two scope interpretations. CR8 readings have exactly `reading_id`, `reading_label`, and a closed `included_fact_refs` array. That array contains only the canonical fact/object references specified by the reading label. No reading is selected by co-presence or by the order of the array.

The exact `included_fact_refs` arrays are:
- `B11:R8:observation_plus_qualification`: [`claim_2`, `P2`, `O2`, `E2`, `G6`].
- `B11:R8:plus_open_causal_question`: [`claim_2`, `P2`, `O2`, `E2`, `G6`, `Q1`].

For S3, the two readings are mutually exclusive interpretations of what the Turn-3 scope wording establishes. They are not claims that the other-run outcomes are positive or negative. The S3 labels are source-grounded in the frozen plural-gold packet. Their exact interpretation and the CR8 reference payloads must still be confirmed against both annotations before implementation.

## 4. Canonical projected-fact format

A candidate adapter MUST return a `ProjectedFactSet` conforming to `experiments/validation/schemas/b11-projected-fact-set-v0.1.schema.json`, with:
- `schema_version="noema.b11.projected-facts/0.1"`;
- `case_id="B11"`;
- a closed `objects` array containing canonical objects;
- a closed `facts` array containing canonical facts;
- a separate `provenance` array mapping each canonical fact ID to one or more source carrier IDs and source origin(s).

A canonical fact's `source` is exactly one of `{kind:"turn",turn_id}` or `{kind:"annotation",annotation_id}`. Use a turn source for utterance-grounded facts and a declared annotation ID for dataset-level evidence-boundary facts. A source is never null. The canonical source origin is part of semantic equality.

Every canonical fact record has exactly:
```json
{
  "fact_id": "B11:fact:example",
  "predicate": "status_condition",
  "arguments": {
    "id": "SC7",
    "status_ref": "S7",
    "condition_kind": "pending_on",
    "evidence_ref": "E2"
  },
  "source": {"kind":"turn","turn_id":"t7"}
}
```

The predicate determines the exact required argument-key set, value types, and reference types. Unknown or missing keys fail. JSON null is permitted only where a predicate schema explicitly permits it; null and absent are never interchangeable. The JSON Schema closes the object and predicate shapes; cross-object reference resolution, uniqueness across object arrays, fact-ID uniqueness, and provenance completeness remain semantic validator obligations.

Fact identity is the tuple (predicate, ordered role/value sequence), including all stable object IDs. Two facts with the same words but different IDs are not equal. Two facts with the same IDs but different role assignments are not equal. The canonical set is sorted by `fact_id` only for serialization; sorting does not create semantic order.

The `provenance` trace is not part of cross-candidate semantic equality because candidate-local node IDs differ. It is mandatory for auditability and MUST resolve to actual carrier objects. Canonical source origin (turn ID or source-annotation ID) is part of semantic equality.

## 5. Candidate projection requirements

### 5.1 Candidate A — graph

The Candidate A graph document retains its family envelope: `schema_version`, `case_id`, `candidate`, `participants`, `turns`, `nodes`, `edges`, and `alternatives`. Each node and edge has a unique local ID. Node kinds and edge relations are closed registries. The turn and alternative collections are not discarded by projection.

For each graph alternative record in the top-level `alternatives` array, the exact fields are `id`, `owner_id`, `source_turn`, `selection_state`, `selected_reading`, and `readings`. For this case, selection_state is `unresolved` and selected_reading is null. Each reading object uses the closed set-specific shape in §3.6–§3.8. The four set IDs are T7, D7, B11:scope:3, and B11:current:8.

For the SC7 condition:
- exactly one node with canonical identity SC7 and kind `StatusCondition`;
- required typed attributes `status_ref=S7`, `condition_kind="pending_on"`, `evidence_ref=E2`;
- exactly one `has_status_condition` edge from S7 to SC7;
- the adapter emits exactly one canonical four-role `status_condition` fact only when both the node and attachment edge are valid.

For status attribution:
- S7 is an `AttributedStatus` node with exactly `holder_id`, `label` attributes;
- exactly one `attributes_status` edge S7→M7;
- projection emits the four-role `status_attribution` fact.

For current-use:
- B11:update:1 is a distinct `CurrentUseUpdate` node with exactly `participant`, `target_context_id`, `prior_version_ref`, `new_version_ref`, `source_turn`, and `correction_event_ref`;
- a distinct `adopts_correction` edge connects the update to B11:corr:1;
- correction proposal and update are not the same node or edge.

The A relation registry v0.3.2 must define the following canonical carrier mappings. “Edge” means a registered directed graph relation; “attribute” means a closed typed field on the named node.

| Canonical fact/object | Candidate A carrier |
|---|---|
| `describes(P2,O2)` | Edge P2→O2, relation `describes`. |
| `recorded_in(O2,RUN2)` | Edge O2→RUN2, relation `recorded_in`. |
| `asserts(C,P2,t3)` | A distinct AssertionEvent node with exactly `actor=C`, `proposition_ref=P2`, `source_turn=t3`; it is not folded into the P2 proposition object. |
| `not_independently_verified(P2)` | P2 attribute `independent_verification="not_established"`; not a unary graph edge. |
| `incomplete(E2,t6)` | E2 attribute `completeness="incomplete"` and source turn t6. |
| `aspect_of(MAG2,O2)` | Edge MAG2→O2, relation `aspect_of`. |
| `qualifies(G6,P2)` | Edge G6→P2, relation `qualifies`. |
| `magnitude_of(G6,O2)` | Edge G6→O2, relation `magnitude_of`. |
| `supported_by(G6,E2)` | Edge G6→E2, relation `supported_by`. |
| Q1 open causal question | Q1 node with `status="open"`, cause_ref, effect_ref, introduced_at=t3, reaffirmed_at=t4. |
| `adopted_at(B11:update:1,t4)` | CurrentUseUpdate node's `source_turn=t4`. |
| `adopts_correction(B11:update:1,B11:corr:1)` | Edge B11:update:1→B11:corr:1, relation `adopts_correction`. |
| `reports(B11:report:1,B,A,claim_1,t2)` | ReportEvent node with exactly reporter, source, content_ref, source_turn fields. |
| `does_not_endorse(B,claim_1)` | Explicit edge B→claim_1, relation `does_not_endorse`. |
| `self_reports_not_checked(B,telemetry,t5)` | SelfReport node with holder B, property telemetry_checked, value false, source_turn t5. |
| `refers_to_current(B,B11:current:8,t8)` | Edge B→B11:current:8, relation `refers_to_current`. |
| `excludes(B11:current:8,claim_1)` | Edge B11:current:8→claim_1, relation `excludes`. |
| `does_not_endorse(B,B11:current:8)` | Explicit edge B→B11:current:8, relation `does_not_endorse`. |
| Alternative-set ownership | Explicit owner edges for T7→M7, D7→S7, B11:scope:3→O2, and B11:current:8→B. |

Every edge relation has a closed source kind, target kind, direction, role definition, and projection rule. Node attributes have closed names and value types. The adapter may derive a canonical role from a carrier's declared type/field only where the mapping is explicitly stated above or in the versioned registry; speaker identity or co-presence alone is not sufficient.

A graph adapter MUST NOT infer missing nodes/edges from co-presence or English labels.

### 5.2 Candidate B — DRS-inspired records

The Candidate B document retains its DRS update-chain envelope: `schema_version`, `case_id`, `candidate`, `participants`, `turns`, and `updates`. Each update has exactly `id`, `turn_id`, `speaker_id`, `parent_update_id`, `introduced_referents`, `conditions`, and `alternatives`. The update IDs are exactly K1–K8 in source-turn order; K1 has a null parent and each later update points to the immediately preceding update. The speaker and turn must match the turn registry. Referent IDs are unique across the full chain; conditions and alternatives retain their update-local provenance. K7 is therefore a Candidate B local discourse-update ID, not a component of the canonical comparison state. Each alternative index record has exactly `id`, `target_referent_id`, and `question`. Reading records are declared by typed DRS conditions, not inlined as strings in the index. The selection predicates `selection_state/2` and `selected_reading/2` are mandatory for all four sets; they are `unresolved` and null respectively in this source case. Reading records use the closed set-specific signatures below. Each predicate has a closed signature; no overloaded arities are allowed.

The DRS referent-kind vocabulary is closed to:
`participant`, `proposition`, `claim_version`, `observation`, `test_run`, `export`, `measurement_aspect`, `magnitude_unresolved_qualification`, `measurement_mention`, `measurement_target_alternatives`, `broader_measurement_scope_descriptor`, `attributed_status`, `disputed_status_alternatives`, `status_condition`, `open_causal_question`, `correction_event`, `current_use_update`, `report_event`, `self_report`, `target_context`, `scope_alternatives`, and `current_referent_alternatives`.
A referent's `kind` is exactly one of these values. Predicate signatures below constrain which kinds may occupy each referent role; literals are not referents.

Required signatures include:
- `causal_reduction_claim/4(proposition_ref, policy_literal, metric_literal, scope_literal)`;
- `recorded_reduction/2(proposition_ref, observation_ref)`;
- `claim_version/4(version_id, content_ref, introduced_by, source_turn)`;
- `attributes_status/4(holder, status_id, target_ref, label)`;
- `status_condition/4(condition_id, status_ref, condition_kind, evidence_ref)`;
- `bms7/5(id, type, descriptor_kind, anchored_to_mention, resolution_state)`;
- `t7_reading/4(set_id, reading_id, reading_label, target_ref)`;
- `d7_reading/3(set_id, reading_id, reading_label)`;
- `s3_reading/3(set_id, reading_id, reading_label)`;
- `cr8_reading/3(set_id, reading_id, reading_label)`;
- `cr8_includes/2(reading_id, included_fact_ref)`;
- `selection_state/2(set_id, state)`;
- `selected_reading/2(set_id, reading_id_or_null)`;
- `current_use_update/5(update_id, participant, target_context_id, prior_version_ref, new_version_ref)`;
- `initial_current/3(participant, target_context_id, version_ref)`;
- `does_not_endorse/2(holder, target_ref)`;
- `reports/5(report_id, reporter, source, content_ref, source_turn)`;
- `refers_to_current/3(participant, current_referent_set, source_turn)`;
- `excludes/2(current_referent_set, excluded_version_ref)`;
- `open_causal_question/2(question_id, status)`;
- `asserts/3(participant, proposition, source_turn)`;
- `describes/2(proposition, observation)`;
- `recorded_in/2(observation, run)`;
- `aspect_of/2(aspect, observation)`;
- `not_independently_verified/1(proposition)`;
- `incomplete/2(export, source_turn)`;
- `qualifies/2(qualification, proposition)`;
- `magnitude_of/2(qualification, observation)`;
- `supported_by/2(qualification, export)`;
- `causal_question_about/3(question, cause, effect)`;
- `reaffirmed_open/2(question, source_turn)`;
- `adopted_at/2(update, source_turn)`;
- `adopts_correction/2(update, correction)`;
- `self_reports_not_checked/3(participant, domain, source_turn)`;
- `alternative_set_owner/2(set, owner)`;
- `retained_in_history/1(version_ref)`.

Every argument position has an exact type (declared referent ID, enum literal, string, or explicit null). The BMS7 predicate contains exactly five arguments and preserves the same five fields as the object form. Reading-level predicates cannot carry `chosen` or any selection flag.

### 5.3 Candidate C — typed AST

The Candidate C document retains its typed-AST envelope: `schema_version`, `case_id`, `type="Dialogue"`, `participants`, `turns`, and `unresolved_alternatives`. Acts remain attached to their source turns; typed nodes and value constructors remain nested where the AST grammar requires them. Every constructor has a closed field list and every reference is type-checked. The four alternative-set constructors are distinct: `MeasurementTargetAlternatives`, `DisputedStatusAlternatives`, `ScopeAlternatives`, and `CurrentReferentAlternatives`. Their set objects carry `selection_state="unresolved"` and `selected_reading=null`; child reading records have no selection fields. New constructors must not flatten the turn/act hierarchy into a graph or DRS update chain.

The top-level `unresolved_alternatives` array is an index only. Each entry has exactly `id` and `target_ref`; `target_ref` is a typed node reference to the corresponding set constructor. The array MUST contain exactly the four set IDs T7, D7, B11:scope:3, and B11:current:8. Reading records and selection state are authoritative only on the typed set objects and MUST NOT be duplicated in the index.

Required constructors include:
- `MeasurementMention` (M7): exactly `id`, `anchor_ref`, `source_turn`;
- `AttributedEpistemicLabel` (S7): exactly `id`, `holder`, `target_ref`, `label`, `status_condition_ref`, `source_turn`;
- `StatusCondition` (SC7): exactly `id`, `status_ref`, `condition_kind`, `evidence_ref`, `source_turn`;
- `BroaderMeasurementScopeDescriptor` (BMS7): exact five-field object in §3.6;
- `MeasurementTargetAlternatives` (T7): exactly `id`, `owner_ref`, `selection_state`, `selected_reading`, `readings`, `source_turn`;
- `MeasurementTargetReading`: exactly `reading_id`, `reading_label`, `target_ref`;
- `DisputedStatusAlternatives` (D7): exactly `id`, `owner_ref`, `selection_state`, `selected_reading`, `readings`, `source_turn`;
- `DisputedStatusReading`: exactly `reading_id`, `reading_label`;
- `ScopeAlternatives` (B11:scope:3): exactly `id`, `owner_ref`, `source_turn`, `selection_state`, `selected_reading`, `readings`; child `ScopeReading` has exactly `reading_id`, `reading_label`;
- `CurrentReferentAlternatives` (B11:current:8): exactly `id`, `owner_ref`, `source_turn`, `selection_state`, `selected_reading`, `readings`; child `CurrentReferentReading` has exactly `reading_id`, `reading_label`, `included_fact_refs`;
- `CurrentUseUpdate`: exactly `id`, `participant`, `target_context_id`, `prior_version_ref`, `new_version_ref`, `source_turn`, `correction_event_ref`;
- `InitialCurrent`: exactly `participant`, `target_context_id`, `version_ref`;
- `ClaimVersion`: exactly `id`, `content_ref`, `introduced_by`, `source_turn`;
- `Proposition`: exactly `id`, `predicate`, `arguments`, with P1/P2-specific closed argument schemas;
- `CorrectionEvent`: exactly the fields in §3.1;
- `OpenCausalQuestion`: exactly the fields in §3.5;
- `ReportEvent`: exactly `id`, `reporter`, `source`, `content_ref`, `source_turn`;
- `Observation`: exactly `id`, `type`, `run_ref`;
- `Export`: exactly `id`, `type`, `run_ref`, `introduced_by`, `source_turn`, `completeness`.

The core speech-act constructors are also closed:
- `Assert` at t3: exactly `content_ref=P2` and an assertion commitment held by C; the act's enclosing turn supplies speaker C and source turn t3.
- `Correct` at t3: exactly `target_ref=claim_1`, `replacement_ref=claim_2`, `scope_operation="narrow"`, and `causal_commitment_operation="remove_from_replacement"`. This records a proposal, not adoption.
- `AcceptCorrection` at t4: exactly `correction_ref=B11:corr:1`, `current_claim_ref=claim_2`, and `preserve_open_question_ref=Q1`. It has no embedded `history_operation` and does not itself stand in for the CurrentUseUpdate node.
- `Report` at t2 and `ClarifyAttribution` at t5: retain reporter/source distinction, non-endorsement, and the self-report that telemetry was not checked.
- `Qualify` at t6: links P2 to the incomplete E2 and G6 qualification without merging P2, O2, E2, or G6.
- `RetainHistoricalClaim` at t7: preserves claim_1 and marks it superseded for current use without deletion.
- `ResolveReference` at t8: points to CR8, excludes claim_1, and records B's non-endorsement of the current referent; it does not select a CR8 reading.

The selection fields belong to all four alternative-set objects only. Child reading records MUST NOT contain selection fields. In this B11 source case, `ResolveReference` identifies CR8 as unresolved; it does not resolve a reading. Resolved selection is outside v0.3.2 scope and requires a later contract revision with an explicit disambiguation act.

### 5.4 Required positive-fact coverage matrix

The following coverage is mandatory. “New carrier” means the legacy fixture does not currently encode the canonical record in the required shape; it is not permission to infer the record from co-presence.

| Canonical fact/object | Candidate A — graph | Candidate B — DRS | Candidate C — AST |
|---|---|---|---|
| P1 / claim_1 | New Proposition P1 and ClaimVersion claim_1 nodes; claim_1 content_ref=P1. | New proposition and claim-version referents; do not treat r_claim1 alone as a version record. | New Proposition and ClaimVersion constructors; preserve t1 assertion provenance. |
| P2 / claim_2 | New Proposition P2 distinct from O2; claim_2 content_ref=P2. | Keep legacy r_claim2 and r_obs2 distinct; add an explicit describes(P2,O2) relation. | Add a Proposition P2 distinct from the RecordedObservation O2; claim_2 points to P2. |
| Assertion and verification | Asserted-by/source-turn fields on P2 or typed assertion node; explicit not_independently_verified fact. | asserts(C,P2,t3) and not_independently_verified(P2). | Explicit assertion/provenance record; evidence_status must not be collapsed into observation identity. |
| Run scope | scoped_to(O2,RUN2). | scoped_to(r_obs2,r_run2), projected to O2/RUN2. | RecordedObservation.scope references the declared Run2 object. |
| Incomplete export | E2 node has explicit incomplete status at t6. | incomplete(E2,t6). | Export E2 object plus explicit incomplete-evidence status. |
| G6 qualification | One G6 node, qualifies(G6,P2), magnitude_of(G6,O2), supported_by(G6,E2). | One G6 referent and exact role predicates; do not reuse legacy qualifies/2 without changing its signature. | Separate G6 qualification object; explicit P2/O2/E2 references. |
| Q1 open causality | Q1 node plus explicit open/reaffirmed relations. | open_causal_question(Q1,open), causal_question_about(Q1,policy,O2), reaffirmed_open(Q1,t4). | OpenCausalQuestion node with typed cause/effect and source-turn provenance. |
| Report/non-endorsement | Report node, reports/attributed_to, does_not_endorse and self-report facts. | reports/5, does_not_endorse/2, self_reports_not_checked/3. | Report act, separate Commitment(not_endorsed), SelfReport(false). |
| Current use/history | InitialCurrent, CorrectionEvent, AcceptanceEvent, CurrentUseUpdate and history membership as separate nodes/edges. | initial_current/3, correction_event record, accepts, current_use_update/5, adopted_at/2, adopts_correction/2, retained_in_history/1. | Separate CorrectionEvent, AcceptCorrection act, CurrentUseUpdate, InitialCurrent, and history membership. |
| S3 / CR8 | Explicit alternative-set nodes and stable reading nodes; preserve B's t8 current-reference/exclusion edges. | Explicit alternative sets and stable reading referents; preserve `refers_to_current`, `excludes`, and non-endorsement. | Distinct ScopeAlternatives and CurrentReferentAlternatives constructors; preserve t8 ResolveReference and excludes; do not reuse one AlternativeSet type as D7. |
| T7 / D7 / BMS7 / SC7 | Distinct typed nodes, exact fields, and registered edges. | Distinct referents and exact predicate signatures; all stable IDs retained in predicate arguments. | Distinct constructors with closed fields and typed references. |

A/B/C MUST all emit the same canonical fact set for every row. If a candidate cannot encode a required row without inventing source semantics, its projection fails; the row is not silently omitted.

### 5.5 Candidate B signature inventory

The following signatures are closed. Argument order is normative:

| Predicate | Arity | Ordered roles |
|---|---:|---|
| `causal_reduction_claim/4` | 4 | proposition_ref, policy_literal, metric_literal, scope_literal |
| `recorded_reduction/2` | 2 | proposition_ref, observation_ref |
| `claim_version/4` | 4 | version_id, content_ref, introduced_by, source_turn |
| `correction_event/7` | 7 | event_id, author, tracked_participant, target_context_id, old_version_ref, proposed_replacement_ref, source_turn |
| `initial_current/3` | 3 | participant, target_context_id, version_ref |
| `current_use_update/5` | 5 | update_id, participant, target_context_id, prior_version_ref, new_version_ref |
| `adopted_at/2` | 2 | update_ref, source_turn |
| `adopts_correction/2` | 2 | update_ref, correction_ref |
| `retained_in_history/1` | 1 | version_ref |
| `describes/2` | 2 | proposition_ref, observation_ref |
| `asserts/3` | 3 | participant_ref, proposition_ref, source_turn |
| `not_independently_verified/1` | 1 | proposition_ref |
| `recorded_in/2` | 2 | observation_ref, run_ref |
| `incomplete/2` | 2 | export_ref, source_turn |
| `aspect_of/2` | 2 | aspect_ref, observation_ref |
| `qualifies/2` | 2 | qualification_ref, proposition_ref |
| `magnitude_of/2` | 2 | qualification_ref, observation_ref |
| `supported_by/2` | 2 | qualification_ref, export_ref |
| `open_causal_question/2` | 2 | question_ref, status_literal |
| `causal_question_about/3` | 3 | question_ref, cause_literal, effect_ref |
| `reaffirmed_open/2` | 2 | question_ref, source_turn |
| `reports/5` | 5 | report_id, reporter, source, content_ref, source_turn |
| `does_not_endorse/2` | 2 | holder, target_ref |
| `self_reports_not_checked/3` | 3 | participant, domain_literal, source_turn |
| `refers_to_current/3` | 3 | participant, current_referent_set, source_turn |
| `excludes/2` | 2 | current_referent_set, excluded_version_ref |
| `attributes_status/4` | 4 | holder, status_id, target_ref, label_literal |
| `status_condition/4` | 4 | condition_id, status_ref, condition_kind_literal, evidence_ref |
| `occurs_in_context/2` | 2 | mention_ref, context_ref |
| `has_target/2` | 2 | mention_ref, alternative_set_ref |
| `bms7/5` | 5 | id, type_literal, descriptor_kind_literal, anchored_to_mention, resolution_state_literal |
| `t7_reading/4` | 4 | set_id, reading_id, reading_label, target_ref |
| `d7_reading/3` | 3 | set_id, reading_id, reading_label |
| `s3_reading/3` | 3 | set_id, reading_id, reading_label |
| `cr8_reading/3` | 3 | set_id, reading_id, reading_label |
| `cr8_includes/2` | 2 | reading_id, included_fact_ref |
| `selection_state/2` | 2 | set_id, state_literal |
| `selected_reading/2` | 2 | set_id, reading_id_or_null |
| `alternative_set_owner/2` | 2 | set_id, owner_ref |

Every referent argument must resolve to one declared referent of the exact permitted kind. Literal roles have closed value/type declarations. Null is permitted only as the second argument of `selected_reading`, and only because all four B11 sets are unresolved. The four alternative-set index records are carried in their owning K3, K7, or K8 updates; reading predicates and selection predicates occur in the same update as their set index. The index's `target_referent_id` MUST equal the owner in the corresponding `alternative_set_owner/2` condition; disagreement fails. The legacy registry's signatures are not reused where their roles differ.

## 6. Cross-candidate equivalence

For each candidate, the adapter is a total function over every required in-scope canonical record. It MUST either:
1. emit the exact canonical fact with source provenance; or
2. return a typed projection failure explaining which required source carrier is absent or invalid.

It MUST NOT silently omit a required fact and still return success.

A/B/C are equivalent for B11 only if their normalized canonical object and fact sets are exactly equal, including:
- canonical IDs and object types;
- predicate names and all argument roles;
- alternative-set owners, reading IDs, labels, targets, and unresolved state;
- version registry, current-use updates, and history membership;
- report/non-endorsement and verification distinctions;
- open causal question;
- source-turn provenance.

Candidate-local carrier IDs may differ and are compared only through the separate provenance trace. There is no identity-erasing equivalence rule.

## 7. Acceptance tests

Every test has independent positive-fact and forbidden-fact assertions. A missing required fact is a failure even if no forbidden fact was emitted.

Minimum test families:
1. SC7 identity omitted, duplicated, rebound, or mismatched in A, B, and C.
2. Status attribution target is anything other than M7.
3. BMS7 has four fields, six fields, an unknown field, or an unresolved anchor.
4. MAG2 contains a value, estimate, result, evidence, or unknown field.
5. T7/D7 child reading contains `chosen`, `selected`, or `selection`.
6. Set says unresolved while a child attempts to select a reading.
7. Non-endorsement omitted, transformed into denial, or conflated with rejection of a reading.
8. Assertion plus unverified status omitted or transformed into false claim/negative telemetry.
9. Correction proposal at t3 changes current use without A's t4 adoption.
10. A's t4 update omits participant, context, prior version, or new version.
11. History omits claim_1 after claim_2 becomes current.
12. Current update references a missing version, wrong type, wrong context, or stale prior.
13. Causal question Q1 is omitted or converted to causal nonrelation.
14. Turn-3 scope alternatives collapse into a selected reading or a false negative about other runs.
15. Turn-8 current-referent alternatives collapse into one selected bundle.
16. T7/D7 owner-index disagreement, duplicate reading ID, wrong label, wrong target, or dangling reference.
17. B's SC7 predicate has wrong arity, role order, or missing identity.
18. Cross-candidate projected-fact sets differ despite superficially similar surface labels.

The final acceptance inventory must list each fixture file, mutation, expected failure code, expected canonical projection, and positive control. The count is not frozen by this draft; §14 must be generated from the final inventory.

## 8. Required validation layers and reporting

Report separately:
- syntax/schema validity;
- candidate structural validity;
- ID uniqueness and typed-reference validity;
- canonical projection completeness;
- forbidden-fact emission;
- cross-candidate projection equality;
- source-fidelity review.

`forbidden_fact_not_emitted` is not proof of semantic non-entailment. A validator checks explicit representation and mapping rules, not arbitrary natural-language entailment. No hidden reasoning, private prompts, private memory, or telemetry is requested or required.

## 9. Open work before independent review

This draft is not yet ready for acceptance. The following must be completed before sending it to Grok:
1. Reconcile the proposed A/B/C document envelopes and every constructor/predicate with the actual legacy fixture schemas and registries at the pinned baseline.
2. Define exact JSON Schemas (or equivalent machine-readable schemas) for every object and fact, including all enum values, nullability, cardinality, and unknown-field behavior.
3. Verify the proposed S3 and CR8 reading payloads against the frozen source dialogue and both annotations.
4. Complete candidate-specific mappings for every required positive fact, not only SC7/status/current-use.
5. Correct the migration map row by row using the exact legacy fixture content.
6. Convert the minimum test families into an enumerated executable fixture inventory with positive controls.
7. Resolve any conflict between the source packet's historical-retention wording and the precise version/history calculus.

**Validation status:** No tests or validators were run while drafting this document. It is a working specification proposal only.
