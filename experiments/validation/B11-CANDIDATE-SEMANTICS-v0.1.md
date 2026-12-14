# B11 Candidate A–C Interpretation Semantics v0.1

**Status:** Proposed, candidate-specific semantic contract for independent review.  
**Scope:** The supplied B11 fixtures and their versioned registries only.  
**Parent:** B11 Candidate A–C Normalization Contract v0.1 and closed-schema hardening.  
**Decision boundary:** This document does not select a candidate, establish equivalence with AMR/UMR, DRT, or a general AST calculus, or claim that the rules have been implemented in a validator.

## 1. Purpose

The closed schemas answer whether a representation is structurally admissible. This document proposes what an admissible B11 representation means.

The target is a small, inspectable interpretation contract that independent encoders and decoders can implement without relying on undocumented intuition. It is intentionally limited to the B11 dialogue. It is not a universal ontology, a complete discourse logic, or a final NOEMA semantics.

The three candidates retain different semantic machinery:

- **A — Graph:** a typed directed graph whose edges assert explicitly named relations between entities.
- **B — DRS-inspired updates:** an ordered sequence of discourse-state deltas, with referent introduction and accessibility.
- **C — Typed AST:** typed communicative acts and recursive semantic objects, linked by declared references.

Their surface structures need not be isomorphic. Their interpretations should preserve the same source-supported discourse facts and unresolved alternatives.

## 2. Shared interpretation target

For comparison, each candidate is interpreted into an abstract B11 discourse state:

`D = (P,T,C,A,E,K,H,R,Q,U)`

where:

- `P`: participants and their attributed roles;
- `T`: ordered source turns and speakers;
- `C`: propositions, observations, reports, corrections and qualifications;
- `A`: attribution and endorsement relations;
- `E`: evidence provenance and verification status;
- `K`: participant commitments and non-commitments;
- `H`: historical claims and supersession relations;
- `R`: discourse references and their extensions;
- `Q`: open causal questions;
- `U`: unresolved alternative readings.

This tuple is an evaluation abstraction, not a required serialized format.

### 2.1 Epistemic separation

Every interpretation must preserve the following distinctions:

1. **Content**: what proposition or observation is represented.
2. **Attribution**: who said, reported, or introduced it.
3. **Endorsement**: which participant, if any, commits to it.
4. **Evidence status**: whether it is an assertion, report, observation, or independently verified result.
5. **Current discourse status**: whether it is currently used, historically retained, or superseded for current use.
6. **Uncertainty**: which readings remain possible and unresolved.

A participant assertion is not independent verification. A report of a proposition is not endorsement of that proposition. Absence of established verification is not evidence that the proposition is false. A correction does not itself prove its replacement true.

### 2.2 Non-destructive history

A current-discourse update may change which proposition is used going forward. It must not erase the earlier proposition, its attribution, or the fact that a correction occurred. “Superseded for current use” does not mean “false”, “retracted from history”, or “never asserted”.

### 2.3 Alternatives

An unresolved alternative set denotes a set of candidate interpretations, not a disjunction asserted by a speaker and not a choice made by the encoder. Unless the source dialogue resolves an alternative, the interpretation function must preserve every required reading and leave selection unresolved.

## 3. Candidate A — Graph interpretation

### 3.1 Denotation

Candidate A denotes a finite directed, typed multigraph:

`G = (V,E_g,	au_V,ho,pi)`

- `V` is the set of declared participants, turns and semantic nodes.
- `E_g` is the set of directed edges.
- `tau_V` assigns each node its declared kind.
- `rho` assigns each edge its registered relation.
- `pi` records provenance such as asserted-at turn and node attributes.

An edge `(x,r,y)` means only the registered relation `r(x,y)`. It does not imply the converse, transitive closure, or any unregistered relation.

### 3.2 Relation interpretation rules

The following rules define the B11 interpretation of the current relation registry. “Add” means add the stated fact to the interpreted discourse state; it does not assert objective truth about the external world.

| Relation | Interpretation effect |
|---|---|
| `reports(report, content)` | Record that the report contains the target content. Do not infer endorsement. |
| `attributed_to(report, participant)` | Attribute the report's represented content to that participant. |
| `does_not_endorse(report, content)` | Record explicit non-endorsement by the report's source. Do not negate the content. |
| `does_not_verify(report, evidence)` | Record that this report does not establish verification from that evidence source. Do not infer falsity or universal absence of verification. |
| `scoped_to(observation, run)` | Restrict the observation's represented scope to that run. |
| `corrects(event, proposition)` | Record the correction target. This alone does not choose a replacement or establish its truth. |
| `replaces_for_current_use(event, observation)` | Set the observation as the current replacement associated with the correction event. Preserve the target historically. |
| `narrows_scope_to(event, run)` | Record the correction's scope restriction to the named run. |
| `removes_causal_commitment(event, proposition)` | Remove the identified causal commitment from the corrected current claim. Preserve the earlier commitment as historical discourse. |
| `leaves_causality_unknown(observation, question)` | Keep the causal relation open; infer neither causation nor non-causation. |
| `accepts(event, correction)` | Record acceptance of the correction, attributed to the acceptance event's source. |
| `preserves_as_open(event, question)` | Preserve the question as unresolved after acceptance. |
| `qualifies(qualification, observation)` | Attach a qualification to the observation; do not replace the observation. |
| `supported_by(qualification, evidence)` | Record cited evidence provenance only. Do not infer independent audit. |
| `retains_historically(update, proposition)` | Retain the proposition in history. |
| `marks_superseded(update, proposition)` | Mark the proposition superseded for current use; do not delete or negate it. |
| `current_replacement(update, observation)` | Identify the observation used as the current replacement. |
| `attributes_status(attribution, observation)` | Attribute the status to the observation in discourse; do not promote it to objective fact. |
| `pending_on(status, evidence)` | Record the stated dependency of the status on that evidence. |
| `refers_to_current(report, reference)` | Record the report's current discourse reference without resolving its scope alternatives. |
| `excludes_from_current_reference(report, proposition)` | Exclude the proposition from that current reference; historical retention may still hold. |
| `magnitude_unresolved(qualification, observation)` | Record unresolved magnitude for the observation. This is distinct from the Turn 7 ambiguity about what “measurement” targets. |

The registry's `commitment_effect` field is a classification aid. It is not by itself an executable update rule; the rules in this section define the proposed effects.

### 3.3 Graph interpretation procedure

1. Validate identifiers, node kinds, relation IDs, endpoints and turn provenance.
2. Create the discourse entities without assigning external truth values.
3. Interpret each edge using only its registered rule.
4. Preserve edge direction and source provenance.
5. Apply current-discourse effects only for relations explicitly defined to have them.
6. Retain all historical and alternative records.
7. Reject or mark underdetermined any inference that requires an unregistered relation or missing provenance.

The graph is not interpreted by treating every edge as a truth-functional assertion about the external world.

## 4. Candidate B — DRS-inspired update interpretation

### 4.1 Discourse state

A B state is an ordered sequence of update deltas `K1 ... K8`. Let the state before update `K_i` be:

`S_i = (Refs_i, Cond_i, Attr_i, Commit_i, Hist_i, Current_i, Open_i, Alt_i)`

The update function is:

`S_i = Apply(S_parent(i), K_i)`

For B11, `parent(K1) = null` and each later update inherits from the immediately preceding update. The update contributes its newly introduced referents, conditions and alternatives. It does not replace the inherited history.

### 4.2 Referent accessibility

A referent is accessible in update `K_i` iff it was introduced in `K_i` or in an ancestor update. A condition may not use a referent introduced only in a later or sibling update.

This is the B11 linear-update accessibility rule. It is not a complete DRT treatment of negation, implication, quantification, subordination or embedded DRS accessibility. The current fixture does not justify claiming those broader semantics.

### 4.3 Predicate interpretation

| Predicate | Interpretation effect |
|---|---|
| `asserts(participant, proposition)` | Attribute an assertion commitment to the participant. Do not mark the proposition independently verified. |
| `causal_claim(policy, metric, environment)` | Record that the source dialogue contains a causal commitment connecting those referents, attributed through its update/speaker context. |
| `reports(reporter, proposition, source)` | Record reporter, reported content and attributed source as three distinct roles. Do not infer reporter endorsement. |
| `refers_to_current(participant, reference)` | Record the participant's current discourse reference without selecting its scope. |
| `does_not_endorse(participant, target)` | Record explicit non-endorsement; do not negate target content. |
| `self_reports(participant, property, boolean)` | Record a participant's self-report. This is not external verification. |
| `scoped_to(observation, run)` | Restrict observation scope to the run. |
| `corrects(participant, old, replacement)` | Record the correction relation. Current-state replacement requires an explicit current-use update. |
| `unknown_causal_relation(policy, observation)` | Preserve the causal relation as unknown/open. |
| `not_independently_verified(proposition)` | Record an evidence boundary, not falsity. |
| `accepts(participant, correction)` | Record acceptance by the participant. |
| `current_claim(participant, proposition)` | Set the participant's current claim reference to the proposition. |
| `supersedes_for_current_use(new, old)` | Mark old as superseded by new for current use while retaining old in history. |
| `retains_in_history(proposition)` | Retain proposition in historical state. |
| `preserves_as_open(question)` | Keep the causal question unresolved. |
| `clarifies_report(participant, report, source)` | Clarify attribution without changing the report's embedded content. |
| `incomplete(export)` | Mark the export incomplete. |
| `qualifies(proposition, export)` | Attach the export qualification to the proposition. |
| `unresolved_magnitude(observation)` | Mark magnitude unresolved, separately from measurement-target ambiguity. |
| `attributes_status(participant, status, label)` | Attribute the label to the participant's discourse; do not make it an objective status. |
| `pending(status, export)` | Record the status dependency on the export. |
| `excludes(reference, proposition)` | Remove the proposition from the extension of that discourse reference; do not delete it from history. |

Argument positions and types are exactly those in the versioned B predicate registry. A predicate's signature is a structural constraint; the interpretation rule above supplies its B11 meaning.

### 4.4 Update and commitment discipline

- Conditions in an update are interpreted in that update's speaker context unless the predicate explicitly carries another participant.
- The speaker of an update is not automatically the holder of every reported proposition's commitment.
- A `reports` condition must preserve the reporter/content/source triple.
- A self-report remains a self-report even when its boolean value is false.
- A correction condition does not itself mutate current state; `current_claim` and `supersedes_for_current_use` express the current-use change.
- An alternative record adds unresolved readings to `Alt_i`; it does not select a reading or assert that all readings are simultaneously true.

## 5. Candidate C — Typed AST interpretation

### 5.1 Denotation

Candidate C denotes a typed tree or directed object graph whose constructors represent communicative acts, semantic objects, references and alternative sets. A constructor's `type` determines its interpretation. A `node_id` provides identity for cross-references; it is not itself semantic content.

The C type registry specifies required/optional fields, child constructors and reference namespaces. Those constraints govern admissible structure. This section specifies the intended B11 interpretation of the principal constructors.

### 5.2 Constructor interpretation

| Constructor | Interpretation effect |
|---|---|
| `Assert(content, commitment)` | Record content as asserted by the commitment holder. Do not infer independent verification. |
| `CausalClaim(cause, effect)` | Represent the causal proposition as a participant commitment, not an externally verified causal fact. |
| `Report(source, content, commitment, additional_content)` | Distinguish current speaker, reported source, reported content and reporter commitment. |
| `Commitment(holder, status)` | Attribute the specified commitment status only to the holder. |
| `SelfReport(holder, property, value)` | Record the holder's self-report; do not upgrade it to verified telemetry. |
| `Correct(target, replacement, scope_operation, causal_commitment_operation)` | Record a correction of the target turn. Apply only the explicit scope and causal-commitment operations to the current replacement. |
| `RecordedObservation(event, scope, source, evidence_status)` | Represent an attributed observation with explicit run scope and evidence status. |
| `UnknownCausalRelation(cause, effect)` | Represent an open causal question, not a negative causal finding. |
| `AcceptCorrection(correction, current_claim, history_operation, open_question)` | Record acceptance, set the current claim, preserve old history, and retain the open question. |
| `ClarifyAttribution(target, source, endorsement, self_report)` | Clarify who was reported and the reporter's endorsement without changing the original utterance. |
| `Qualify(target, qualification, consequence)` | Attach a qualification and its stated consequence to the target. |
| `IncompleteEvidence(evidence, status)` | Record the named evidence as incomplete. |
| `Unresolved(MagnitudeOf(observation))` | Mark magnitude unresolved. Do not conflate this with the separate Turn 7 measurement-target alternatives. |
| `RetainHistoricalClaim(claim, status, replacement)` | Retain the earlier claim while marking it superseded for current use. |
| `AttributedEpistemicLabel(holder, label, target, condition)` | Attribute a label to a participant and preserve its condition; do not assert it as an objective fact. |
| `AlternativeTarget(selection, readings)` | Preserve alternative readings for the measurement target with no selection. |
| `ResolveReference(expression, referent, excludes, reporter_commitment)` | Record the discourse expression and its unresolved referent alternatives; the constructor name does not mean the alternatives have been resolved. |
| `AlternativeSet(selection, readings)` | Preserve the alternative scope of the current-claim reference without selection. |

### 5.3 Reference interpretation

A typed reference identifies an existing object in the declared namespace. A reference does not copy, merge or reinterpret its target. A `turn_ref` identifies a source turn; a `node_ref` identifies a semantic object. They are not interchangeable.

A successful type check establishes only that the reference points to a permitted target type. It does not prove that the target is the correct interpretation of the source dialogue. That requires the semantic conformance checks below.

### 5.4 Recursive structure

The current B11 AST uses recursive children and cross-references. The interpretation is defined over the finite object graph after reference resolution, not by recursively duplicating referenced nodes. A cycle policy is not yet specified by the current C registry; encoders must not introduce cycles in B11 fixtures. A future general AST specification must decide whether cycles are forbidden, guarded, or represented through explicit references.

## 6. Four mandatory B11 ambiguity invariants

All three candidates must preserve these exact alternative sets. Their order is stable for fixture comparison but does not indicate preference.

| ID | Target | Reading 1 | Reading 2 | Must not infer |
|---|---|---|---|---|
| `alt_disputed_status` | Turn 7 attributed status | `unresolved_pending_data` | `actively_contested` | That “disputed” has only one of these meanings. |
| `alt_other_run_coverage` | Turn 3 observation/report scope | `other_runs_checked` | `other_run_results_not_established` | That other runs were checked, or that they were not checked. |
| `alt_current_claim_scope` | Turn 8 discourse reference | `observation_plus_measurement_qualification` | `observation_plus_measurement_qualification_plus_open_causal_question` | Whether the open causal question is inside the current-claim referent. |
| `alt_measurement_target` | Turn 7 measurement target | `magnitude_only` | `broader_measurement_status` | That Turn 7 “measurement” has a single settled target. |

Additional invariant: Turn 6 explicitly says the magnitude of the recorded reduction remains unresolved because the run-2 export is incomplete. This is a separate fact from Turn 7's ambiguity about the referent of “measurement”. No encoding may use the Turn 7 alternative to erase or weaken the Turn 6 magnitude qualification.

## 7. Cross-candidate semantic conformance

A, B and C are observationally conformant for B11 only if their interpreted discourse states agree on all source-supported facts and preserve the same unresolved alternatives. Structural similarity is not required.

At minimum, a conformance comparison must test:

1. Same participant and turn ordering.
2. Same speaker attribution for each assertion, report, correction and qualification.
3. Same separation of reporter, reported source and embedded content.
4. Same endorsement/non-endorsement commitments.
5. Same distinction between participant assertion and independent verification.
6. Same run-2 observation scope.
7. Same correction target and replacement.
8. Same current-use supersession and historical retention.
9. Same incomplete-export qualification and unresolved magnitude.
10. Same open causal question, without inferring causation or non-causation.
11. Exact preservation of all four ambiguity IDs, targets and reading labels.
12. Same exclusion of the earlier claim from the current reference where specified, without deleting it from history.

A mismatch on any item is a semantic conformance failure even if all three JSON documents pass their structural validators.

## 8. Proposed conformance tests

The following tests should be implemented as a separate semantic test layer, not folded into the structural validator:

- **Attribution test:** a report by B of A's proposition must not transfer A's commitment to B.
- **Non-endorsement test:** `does_not_endorse` must not produce the negation of the target proposition.
- **Evidence test:** `not_independently_verified` and `self_reports(..., false)` must not produce a false proposition or verified negative telemetry.
- **Correction test:** correcting an earlier proposition must not erase its historical record.
- **Scope test:** the replacement observation must remain scoped to run 2.
- **Causality test:** removing a causal commitment from the current replacement must not imply that the causal relation is false; the causal question remains open.
- **Magnitude test:** incomplete export entails unresolved magnitude in this dialogue, not a numerical estimate or a conclusion about all measurement status.
- **Alternative integrity test:** deleting, renaming, re-targeting, selecting or substituting any mandatory alternative must fail conformance.
- **Reference test:** a turn reference and a semantic-node reference must not be interchanged even if their string identifiers happen to match.
- **History/current test:** excluding a proposition from the current reference must not remove it from historical discourse.

Each test should include a valid positive fixture and at least one mutation that is structurally valid but semantically wrong. This is essential: a semantic test suite that only rejects malformed JSON would duplicate structural validation rather than test meaning.

## 9. Limits and unresolved design questions

This proposal deliberately does not define:

- A complete truth-conditional model of every proposition in the source dialogue.
- General DRT semantics for negation, implication, quantification or subordinate DRSs.
- A universal graph ontology or inference closure for Candidate A.
- General recursive/cyclic AST semantics for Candidate C.
- Automatic natural-language parsing or generation.
- Canonical serialization beyond the existing JSON interchange contract.
- A general participant identity, authentication, transport or permission model.

Open questions for review:

1. Should “commitment” be represented as a participant-relative set of commitments, or as a richer modal/attitude structure?
2. Should Candidate A's relation effects be represented by a separate machine-readable effect calculus rather than this interpretation table?
3. Does Candidate B need explicit scope operators and subordinate DRS objects before any broader dialogue is attempted?
4. Which C constructors should be decomposed into more primitive typed nodes, and which are acceptable B11-level semantic acts?
5. What is the smallest common abstract semantic state that can compare A/B/C without imposing one candidate's ontology on the others?

## 10. Acceptance boundary

This document is ready for independent semantic review, not for blind reconstruction.

Before blind reconstruction:

1. Independently review and revise these interpretation rules.
2. Implement semantic conformance tests using structurally valid but semantically mutated fixtures.
3. Demonstrate that A, B and C map to the same B11 abstract discourse state on the frozen fixture, while preserving all four alternatives.
4. Define canonical serialization and deterministic identity rules for each candidate.
5. Build at least two independent encoder/decoder paths and test preservation through encode/decode.
6. Freeze the reviewed specification, fixtures, validators and test suite by exact commit.

No candidate is preferred by this document. No claim of semantic superiority, cross-model fidelity, or blind reconstruction success is made.
