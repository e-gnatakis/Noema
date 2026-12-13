# B11 Candidate A–C Normalization Contract v0.1

**Status:** Proposed experimental serialization contract for encoder review.  
**Parent evidence:** B11 v0.3 four-candidate packet and DialogueFrame 0.1 implementation.  
**Architecture decision:** None. This document does not select a candidate or claim conformance to AMR/UMR, DRT, or a standardized AST language.

## 1. Purpose and boundary

This contract turns the first-pass A, B and C sketches into inspectable, machine-validatable encodings. The purpose is to remove underspecified identifiers and implicit reference conventions before any blind reconstruction experiment.

The three candidates remain distinct:

- **A — Graph:** explicit nodes, directed typed edges and alternative-reading records.
- **B — DRS-inspired:** ordered discourse updates, introduced referents, conditions and accessibility.
- **C — Typed AST:** recursive typed nodes with stable node identifiers and typed references.

The contract validates representation structure. It does not establish that an encoding preserves the dialogue's meaning, that a participant's assertion is objectively true, or that one representation family is superior.

## 2. Frozen B11 information boundary

All candidates must represent the same eight turns and participants A, B and C. They must preserve these four unresolved readings without selecting one:

1. Turn 7 “disputed”: unresolved pending data, or actively contested.
2. Turn 3 other-run coverage: other runs were checked, or other-run results are not established.
3. Turn 8 “current claim”: observation plus measurement qualification, or that bundle plus the open causal question.
4. Turn 7 “measurement”: magnitude only, or broader measurement status.

Turn 6 explicitly qualifies the magnitude of the recorded reduction because the run-2 export is incomplete. This is separate from Turn 7's ambiguity about the target of “measurement”.

No telemetry is supplied. Every candidate must distinguish participant assertion/report from independent verification. No candidate may promote a participant's statement into verified telemetry.

## 3. Shared identifier and reference rules

### 3.1 Identifier namespaces

Use stable, case-local identifiers. Recommended patterns:

- participant IDs: A, B, C;
- turn IDs: t1 through t8;
- graph node IDs: lowercase snake_case;
- DRS update IDs: K1 through K8;
- DRS referent IDs: lowercase snake_case with an r_ prefix;
- AST node IDs: lowercase snake_case with a c_ prefix;
- alternative IDs: lowercase snake_case with an alt_ prefix.

An identifier is declared exactly once in its namespace. Reuse of a human-readable label does not create identity.

### 3.2 References

- References must be typed by namespace: participant, turn, graph node, DRS referent/update, or AST node.
- Every resolved reference must point to a declared identifier of the correct namespace.
- No path-string references such as t3.replacement, t6.qualification, or t3.additional_content are permitted in normalized data.
- A reference to a turn is not a reference to an AST node contained by that turn.
- Unresolved references must be represented explicitly; they must not contain a guessed target.
- Never resolve an ambiguous reading merely to satisfy a validator.

### 3.3 Evidence and commitment

Each observation/claim must preserve:
- who uttered or reported it;
- whose claim is being conveyed, if different;
- whether the speaker endorses it;
- whether the evidence is a participant assertion, a report, an observation, or independently verified evidence;
- whether independent verification is absent, not established, or actually supplied.

“Not established” is not equivalent to “false”. “Not checked by B” is B's self-report, not proof that no one checked.

## 4. Candidate A — Graph serialization

### 4.1 Top-level shape

A normalized graph document contains:

- schema_version;
- case_id;
- participants;
- turns;
- nodes;
- edges;
- alternatives.

Each participant has a unique id and participant type. Each turn has a unique id, integer sequence, and speaker_id. Each node has a unique id, a declared node kind, optional turn_id/speaker_id provenance, and an attributes object when claim-specific evidence or qualification metadata is needed. Each edge has a unique id, source_id, relation, target_id and asserted_at_turn. Each alternative record has an id, introduced_at_turn, target_id, a question, and at least two readings.

### 4.2 Required graph invariants

1. Every edge source_id and target_id resolves to a declared graph node or participant/turn entity.
2. Every asserted_at_turn and introduced_at_turn resolves to one of t1–t8.
3. Every speaker_id resolves to A, B or C.
4. Edge relations come from a closed, versioned relation vocabulary. Initial required relations include: reports, does_not_endorse, does_not_verify, asserts, corrects, replaces_for_current_use, narrows_scope_to, removes_causal_commitment, leaves_causality_unknown, accepts, preserves_as_open, qualifies, retains_historically, marks_superseded, attributes_status, refers_to_current, excludes_from_current_reference.
5. The graph must contain explicit alternative records for all four readings in section 2.
6. Alternative records are annotation possibilities, not assertions by a dialogue participant. Their target node kinds are fixed by the alternative: disputed status → epistemic-status attribution; other-run coverage → observation; current-claim scope → discourse reference; measurement target → a distinct measurement-target node. The measurement-target alternative must not target the disputed-status node.
7. Candidate A's run-2 observation node must state participant_assertion_only and independent_verification=not_established; its Turn 6 qualification must explicitly state magnitude_unresolved. No edge may imply independent verification unless evidence is supplied.

### 4.3 Semantic cautions

Edges are directed. A relation does not imply its converse. A graph edge labelled does_not_verify records the represented discourse claim; it is not an assertion that verification is impossible. A graph node labelled disputed must not collapse the two disputed-status readings.

## 5. Candidate B — DRS-inspired serialization

### 5.1 Top-level shape

A normalized DRS document contains:

- schema_version;
- case_id;
- participants;
- turns;
- updates.

Each update contains:
- id (K1–K8);
- turn_id;
- speaker_id;
- parent_update_id (null only for K1);
- introduced_referents;
- conditions;
- alternatives.

Updates are deltas, not independent full snapshots. The discourse state after K_n is the state inherited from its parent plus the referents, conditions and alternatives introduced in K_n.

### 5.2 Referents and condition arguments

Each introduced referent has a unique id, a declared type, and an introduction update. Condition arguments must be explicitly typed as either:
- referent: a referent_id; or
- literal: a JSON scalar or string.

A string that resembles an identifier is not implicitly a referent. Conditions use a predicate/operator from a versioned vocabulary. Operators must not be overloaded with informal meanings.

### 5.3 Accessibility and update invariants

1. K1 has no parent; K2–K8 each point to the immediately preceding update.
2. Turn order is strictly t1 through t8, one update per source turn unless a separately documented split is approved.
3. Referent IDs are globally unique across the DRS document.
4. A condition may refer only to a referent introduced in its own update or an ancestor update.
5. A child update inherits accessible referents and conditions from its parent; it does not delete history.
6. Negation is explicit and scoped. A condition meaning “not asserted across staging as a whole” must not be interpreted as a verified negative result for other runs.
7. UPDATE and “+” are not executable operators until their semantics are defined. The normalized form uses explicit parent_update_id and delta arrays instead.
8. All four B11 alternatives must be represented without selecting a reading. The measurement-target alternative must point to a dedicated measurement-target referent, not the disputed-status referent.

### 5.4 Minimum predicate vocabulary

The first encoder-review vocabulary must define, at minimum: speaker, asserts, reports, attributes, does_not_endorse, self_reports, corrects, scope, unknown_causal_relation, accepts, current_claim, supersedes_for_current_use, retains_in_history, qualifies, incomplete, unresolved, attributes_status, pending, excludes, and alternative_reading.

Every predicate definition must state argument arity, argument types, whether it introduces a referent, and whether it changes commitment or only records attributed content. A single predicate name must not be used with different arities unless the specification explicitly defines an overload set. In particular, distinguish a three-place report attribution from the two-place act of referring to a current discourse item.

## 6. Candidate C — Typed AST serialization

### 6.1 Top-level shape

The AST document retains case_id, type=Dialogue, participants, turns and unresolved_alternatives. Each turn has a stable turn id, speaker id and typed act. Typed AST nodes use explicit type discriminators and required fields.

### 6.2 Stable node identity

Every AST node that can be the target of another reference must carry a stable node_id. In particular, the normalized B11 AST must assign stable IDs to:

- the run-2 RecordedObservation replacement introduced in t3;
- the UnknownCausalRelation introduced in t3;
- the IncompleteEvidence qualification introduced in t6;
- the attributed disputed-status node introduced in t7;
- the alternative referent node introduced in t8.

References to those nodes must use typed node-reference objects, not dotted paths. The original turn IDs t1–t8 remain turn references and must not be repurposed as AST node IDs.

### 6.3 Required normalization of current shorthand

Replace every occurrence of:
- t3.replacement;
- t3.additional_content;
- t6.qualification;
- t7.additional_content;
- t7.additional_content.target;
- t8.act.referent;

with typed references to the stable node IDs declared above. The exact node IDs may be chosen by the encoder, but they must remain stable within the artifact and be declared exactly once.

### 6.4 AST invariants

1. Every node has a recognized type discriminator and the fields required by that type.
2. Every node_id is unique.
3. Every typed node reference resolves to a declared node of a compatible type.
4. Every turn reference resolves to t1–t8; every participant reference resolves to A, B or C.
5. The t3 observation retains evidence_status equivalent to “asserted in dialogue, not independently verified”.
6. The t6 consequence remains unresolved magnitude due to incomplete run-2 export.
7. The t7 measurement target remains an unresolved alternative between magnitude-only and broader measurement status.
8. The t8 current-claim referent remains an unresolved alternative between the two readings in section 2.
9. No nested path expression is accepted as a substitute for a declared reference.

## 7. Validation layers and acceptance criteria

Validation is staged. Passing one layer does not imply passing later layers.

| Layer | Requirement | Evidence |
|---|---|---|
| 1. JSON syntax | Strict JSON; no duplicate keys or non-standard constants | Parser result |
| 2. Shape | Required fields, types, enums and no unknown fields | Candidate-specific schema/validator |
| 3. Identity | Unique IDs in each namespace | Validator tests |
| 4. References | All declared references resolve to the correct namespace/type | Cross-reference tests |
| 5. Temporal/update semantics | Turn order, parent chain and DRS accessibility are valid | Candidate-specific semantic validator |
| 6. B11 preservation | Attribution, non-endorsement, correction, history, causal uncertainty, evidence status and all four alternatives remain represented | Invariant tests |
| 7. Round-trip | Canonical serialization preserves the parsed structure | Encoder/decoder tests |

A, B and C are not ready for blind reconstruction until all seven layers pass and an independent encoder reviewer confirms that the validators implement the written contract rather than merely accepting the supplied fixture.

## 8. Explicit non-goals

This contract does not:
- select a winner;
- claim standards conformance for A or B;
- define a universal NOEMA ontology;
- add hidden reasoning, private prompts, private memory or internal-state fields;
- certify telemetry or external facts;
- begin blind C0/C1 trials;
- change DialogueFrame 0.1 or merge PR #7 / PR #12.

## 9. Next work

1. Encode Candidate A as a graph document satisfying section 4.
2. Encode Candidate B as eight ordered DRS deltas satisfying section 5.
3. Normalize Candidate C with stable node IDs and typed references satisfying section 6.
4. Implement dependency-free structural and semantic validators plus negative tests for each candidate.
5. Obtain independent encoder review before blind reconstruction.
