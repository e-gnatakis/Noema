# Proposed finite canonical B11 source-case contract /0.1

**Preimplementation proposal; not ratified.** This is a separate finite
checkpoint for the eight-turn synthetic B11 source case, based on the exact
historical packet, draft and discrepancy register. It is not compliance with
the unmerged v0.3.2 draft, a candidate selection, a general semantic model,
or evidence that any claimed telemetry or causality is true.

## Envelope and roles

A candidate-independent checkpoint JSON object has exactly
`profile` = `NOEMA-B11-CANONICAL-CHECKPOINT/0.1`, `case_id` = `B11`,
`objects` (array), `facts` (array), and `object_origins` (array). All
objects are closed (no unknown fields), JSON duplicate names reject, malformed
UTF-8 and nonfinite numbers reject. Integers only for turn sequences. At most
1,000,000 bytes input, no arbitrary nesting beyond depth 16, finite source
case record counts bounded by the lists below. Unicode text has exact code
points; no normalization. Source evaluation is literal finite membership,
not model interpretation.

Each object has exactly the fields shown below. Object identity is its
`id`, except a turn uses `turn_id` and InitialCurrent uses synthetic object
key `B11:initial:A:staging-reduction` for the tuple
(participant,target_context_id). This key is checkpoint indexing, not a new
source assertion. Nested alternative reading IDs share the global identity
namespace, cannot collide with object or fact IDs and are unique. All fact
IDs are fixed as below. Every object and fact is required; extras fail.

Every object origin record has exactly `object_key` and `origins` (nonempty
array of source objects). Each origin is either
`{"kind":"turn","turn_id":"tN"}` or
`{"kind":"annotation","annotation_id":"..."}`. Origins use the exact list
below. Same source shapes for facts (one `source` each). A source annotation
is a declared public packet evidence/interpretation boundary, not a speaker
or telemetry. Provenance here checks explicit canonical source origins and
exact mapping. Candidate-local carrier origin traces are not present or
validated by this checkpoint. A later adapter must independently bind each
canonical record to actual carrier IDs and source origin(s).

Top-level collections and nested reading/origin/included-ref collections
are unordered sets keyed by stable identity/value; duplicates reject before
comparison. Canonical display may sort by stable ID/source lexically.
Turn order is the numeric sequence, not serialization order or label order.
The exact CR8 reference sets are listed below. No alias, case-folding,
co-presence inference or missing-field default. JSON null permitted only
for selected_reading on unresolved alternative sets.

## Required objects and object source origins

Notation: for ordinary object rows, `id`, `type`, and the listed fields are
exact; values are literal strings unless explicitly number/null/array.
Origin `tN` means the matching turn object; `pg` means
`B11:plural-gold-v0.1`; `eb` means `B11:evidence-boundary-v0.1`.
No object may infer a source different from those listed. Where an enclosing
turn's speaker is factual metadata, it remains separate from attributed
author, reporter or other roles.

| Object key | Type and exact additional fields | Origins |
|---|---|---|
| A, B, C | Participant; no additional fields | A: t1,t4,t7; B: t2,t5,t8; C: t3,t6 |
| t1–t8 | Turn shape **only** turn_id,sequence,speaker_id; sequence exact 1..8, speakers A,B,C,A,B,C,A,B | respective turn |
| B11:plural-gold-v0.1 | SourceAnnotation; packet_sections="I,III,IV" | pg |
| B11:evidence-boundary-v0.1 | SourceAnnotation; packet_sections="I" | eb |
| B11:claim-slot:staging-reduction | TargetContext; description="claim-slot-for-staging-reduction-correction-chain" | t1,t3,t4 |
| P1 | Proposition; predicate="causal_reduction", arguments={policy:"new_routing_policy",metric:"failed_handshakes",scope:"staging"} | t1 |
| P2 | Proposition; predicate="recorded_reduction", arguments={observation_ref:"O2",metric:"failed_handshakes"} | t3 |
| claim_1 | ClaimVersion; content_ref=P1,introduced_by=A,source_turn=t1 | t1 |
| claim_2 | ClaimVersion; content_ref=P2,introduced_by=C,source_turn=t3 | t3 |
| O2 | Observation; run_ref=RUN2 | t3 |
| RUN2 | TestRun; name="staging_run_2" | t3 |
| E2 | Export; run_ref=RUN2,introduced_by=C,source_turn=t6,completeness="incomplete" | t6 |
| MAG2 | MeasurementAspect; aspect_kind="magnitude" | t6 |
| G6 | MagnitudeUnresolvedQualification; target_proposition_ref=P2,target_observation_ref=O2,evidence_ref=E2,source_turn=t6 | t6 |
| M7 | MeasurementMention; anchor_ref=O2,source_turn=t7 | t7,pg |
| BMS7 | BroaderMeasurementScopeDescriptor; descriptor_kind="broader_than_magnitude",anchored_to_mention=M7,resolution_state="unresolved" | pg |
| T7 | MeasurementTargetAlternatives; owner_ref=M7,selection_state="unresolved",selected_reading=null,source_turn=t7,readings as below | t7,pg |
| S7 | AttributedStatus; holder_id=A,label="disputed",target_ref=M7,source_turn=t7 | t7 |
| D7 | DisputedStatusAlternatives; owner_ref=S7,selection_state="unresolved",selected_reading=null,source_turn=t7,readings as below | t7,pg |
| SC7 | StatusCondition; status_ref=S7,condition_kind="pending_on",evidence_ref=E2,source_turn=t7 | t7 |
| B11:corr:1 | CorrectionEvent; author=C,tracked_participant=A,target_context_id=B11:claim-slot:staging-reduction,old_version_ref=claim_1,proposed_replacement_ref=claim_2,source_turn=t3 | t3 |
| B11:initial:A:staging-reduction | InitialCurrent shape **only** participant=A,target_context_id=B11:claim-slot:staging-reduction,version_ref=claim_1 (no type/id) | t1 |
| B11:update:1 | CurrentUseUpdate; participant=A,target_context_id=B11:claim-slot:staging-reduction,prior_version_ref=claim_1,new_version_ref=claim_2,source_turn=t4,correction_event_ref=B11:corr:1 | t4 |
| B11:report:1 | ReportEvent; reporter=B,source=A,content_ref=claim_1,source_turn=t2 | t2 |
| B11:report:2 | CurrentReportEvent; reporter=B,content_ref=B11:current:8,source_turn=t8 (source field absent) | t8 |
| Q1 | OpenCausalQuestion; cause_literal="new_routing_policy",effect_ref=O2,status="open",introduced_at=t3,reaffirmed_at=t4 | t3,t4 |
| B11:scope:3 | ScopeAlternatives; owner_ref=O2,selection_state="unresolved",selected_reading=null,source_turn=t3,readings as below | t3,pg |
| B11:current:8 | CurrentReferentAlternatives; owner_ref=B,selection_state="unresolved",selected_reading=null,source_turn=t8,readings as below | t8,pg |

Exact reading records (fields exactly reading_id,reading_label and listed
third field only where present):

| Set | reading_id | reading_label | Additional field |
|---|---|---|---|
| T7 | B11:T7:magnitude_only | magnitude_only | target_ref=MAG2 |
| T7 | B11:T7:broader_measurement_status | broader_measurement_status | target_ref=BMS7 |
| D7 | B11:D7:unresolved_pending_data | unresolved_pending_data | absent |
| D7 | B11:D7:actively_contested | actively_contested | absent |
| B11:scope:3 | B11:S3:other_runs_checked | other_runs_checked | absent |
| B11:scope:3 | B11:S3:other_runs_not_established | other_run_results_not_established | absent |
| B11:current:8 | B11:R8:observation_plus_qualification | observation_plus_qualification | included_fact_refs=[claim_2,P2,O2,E2,G6] |
| B11:current:8 | B11:R8:plus_open_causal_question | observation_plus_qualification_plus_open_causal_question | included_fact_refs=[claim_2,P2,O2,E2,G6,Q1] |

Labels follow the pinned schema, preserving both readings without assigning
a truth value or selection. No other-run outcome is asserted. CR8 historical
field name included_fact_refs refers to the listed object IDs. Readings'
source provenance is bound by owning set origins; they are not independent
source utterances.

## Required facts (exact inventory)

Every fact is exactly `{"fact_id":"B11:fact:<suffix>","predicate":"...","arguments":{...},"source":{...}}`.
Role names and values are exact, and all values in this table are literal
strings. The origin suffix pg/eb has the annotation shape; tN the turn shape.
No fact may be inferred merely from presence of its corresponding objects.

| suffix | predicate | Exact arguments | Origin |
|---|---|---|---|
| broad-content | causal_reduction_claim | proposition_ref=P1,policy_literal=new_routing_policy,metric_literal=failed_handshakes,scope_literal=staging | t1 |
| broad-assertion | asserts | participant=A,proposition=P1,source_turn=t1 | t1 |
| initial-current | initial_current | participant=A,target_context_id=B11:claim-slot:staging-reduction,version_ref=claim_1 | t1 |
| initial-report | reports | report_id=B11:report:1,reporter=B,source=A,content_ref=claim_1,source_turn=t2 | t2 |
| not-checked-t2 | self_reports_not_checked | participant=B,domain=telemetry,source_turn=t2 | t2 |
| narrow-content | recorded_reduction | proposition_ref=P2,observation_ref=O2 | t3 |
| narrow-assertion | asserts | participant=C,proposition=P2,source_turn=t3 | t3 |
| describes-observation | describes | proposition=P2,observation=O2 | t3 |
| run-scope | recorded_in | observation=O2,run=RUN2 | t3 |
| recorded-scope-limit | reported_recording_scope_limited_to | proposition=P2,observation=O2,run=RUN2 | t3 |
| independent-check-absent | not_independently_verified | proposition=P2 | eb |
| correction-proposal | correction_proposed | event_id=B11:corr:1,author=C,tracked_participant=A,target_context_id=B11:claim-slot:staging-reduction,old_version_ref=claim_1,proposed_replacement_ref=claim_2,source_turn=t3 | t3 |
| causal-open | open_causal_question | question=Q1,status=open | t3 |
| causal-about | causal_question_about | question=Q1,cause=new_routing_policy,effect=O2 | t3 |
| scope-owner | alternative_set_owner | set_id=B11:scope:3,owner_ref=O2 | pg |
| current-update | current_use_update | update_id=B11:update:1,participant=A,target_context_id=B11:claim-slot:staging-reduction,prior_version_ref=claim_1,new_version_ref=claim_2 | t4 |
| adoption-turn | adopted_at | update_id=B11:update:1,source_turn=t4 | t4 |
| adoption-proposal | adopts_correction | update_id=B11:update:1,correction_ref=B11:corr:1 | t4 |
| causal-reaffirmed | reaffirmed_open | question=Q1,source_turn=t4 | t4 |
| nonendorsement-original | does_not_endorse | participant=B,target=claim_1 | t5 |
| not-checked-t5 | self_reports_not_checked | participant=B,domain=telemetry,source_turn=t5 | t5 |
| incomplete-export | incomplete | export=E2,source_turn=t6 | t6 |
| magnitude-aspect | aspect_of | aspect=MAG2,observation=O2 | t6 |
| magnitude-qualification | qualifies | qualification=G6,proposition=P2 | t6 |
| magnitude-of | magnitude_of | qualification=G6,observation=O2 | t6 |
| magnitude-evidence | supported_by | qualification=G6,export=E2 | t6 |
| retained-history | retained_in_history | version_ref=claim_1 | t7 |
| measurement-context | occurs_in_context | mention=M7,context=O2 | pg |
| measurement-target | has_target | mention=M7,alternative_set=T7 | pg |
| target-owner | alternative_set_owner | set_id=T7,owner_ref=M7 | pg |
| disputed-owner | alternative_set_owner | set_id=D7,owner_ref=S7 | pg |
| attributed-status | status_attribution | holder=A,status_id=S7,target=M7,label=disputed | t7 |
| status-condition | status_condition | id=SC7,status_ref=S7,condition_kind=pending_on,evidence_ref=E2 | t7 |
| current-owner | alternative_set_owner | set_id=B11:current:8,owner_ref=B | pg |
| current-reference | refers_to_current | participant=B,current_referent_set=B11:current:8,source_turn=t8 | t8 |
| excludes-original | excludes | current_referent_set=B11:current:8,excluded_version_ref=claim_1 | t8 |
| nonendorsement-current | does_not_endorse | participant=B,target=B11:current:8 | t8 |
| current-report | reports_current | report_id=B11:report:2,reporter=B,content_ref=B11:current:8,source_turn=t8 | t8 |

The reported_recording_scope_limited_to fact preserves C's explicit t3
recording-scope restriction (Run 2 only, not across staging); it cannot
assert no actual reduction in another run or resolve other-run alternatives.
This additional source distinction was identified independently during
preimplementation review and was added before author fixture creation.

Explicit roles of object references, case-local identity, fixed exact values
and source origins in these tables are validation requirements. Predicates
are not general logical inference. The fact table includes the stronger
checkpoint-only proposal for correction proposal and t8 report; historical
carrier mappings cannot be assumed.

## Derived current-use view

From one InitialCurrent object and fact, A's version for the declared
target context is claim_1 at t1–t3; the correction proposal at t3 does not
change it. At t4 the explicit CurrentUseUpdate must agree with the
CorrectionEvent roles and declared adoption turn/facts. Its prior version
is the then-current version, new is the exact proposal, adoption speaker
equals tracked participant, and numeric adoption sequence follows proposal.
At t4–t8 current becomes claim_2. Both ClaimVersion objects remain;
retained_in_history fact at t7 independently establishes the recorded
retention directive (not reversal, falsification or deletion). The derived
current-use timeline, retained history, and four unresolved alternative IDs
can be reported only for an accepted checkpoint. No inferred endorsement
from update, negative evidence from non-endorsement, causal truth from Q1,
or authorization is established.

## Acceptance and report boundary

Freeze an independently authored source-case fixture and explicit mutations
before any validation code. Expected accepted fixture matches structural
shape, exact role/reference/ID/source completeness and derived view. Missing
required records, extra forbidden or unsupported facts, duplicate IDs, wrong
roles/provenance, invalid parent/child selection, history mismatch, missing
or stale adoption, false denial and other-run inference must fail. Report
structural/schema validation separately from exact canonical completeness,
typed reference and provenance validation. If an actual carrier trace is
not provided by a candidate adapter, report it as not evaluated, never
passed. Validation verifies a finite representation against a reviewed
proposal, not the underlying truth or general B11 model/provider semantics.
