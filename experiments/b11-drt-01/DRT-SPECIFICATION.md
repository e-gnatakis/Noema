# Finite B11 migrated DRT-like update carrier /0.1

Proposed distinct ordered update-chain carrier, not the unmerged historical
Candidate B or standards-level DRT semantics. Target is the exact reviewed
finite B11 canonical checkpoint merged at 6b1eeb0531670b300e563deff1c8c3c5c5722fb5,
author fixture SHA256 c24063662c41afb66a1fa7af45058c1d5499ffb04578aa63f99f10d83bc60043.
See [checkpoint written contract](../b11-canonical-01/PROPOSED-CHECKPOINT.md).
The separate graph carrier merged at 9ab031f0e43e07342b311ea734500d868f739fb1
is not an input to this authoring or projection. No candidate ranking or
underlying telemetry is supplied.

## Envelope, identities and ordered scope

Exactly `{"profile":"NOEMA-B11-DRT-CARRIER/0.1","case_id":"B11","header":{...},"updates":[...]}`.
Strict UTF-8/JSON, duplicate keys and nonfinite numbers reject; 1,000,000
bytes max, nesting depth max16, at most256 referents and 1024 conditions
across header and updates. Local header, update, referent and condition IDs
share a unique namespace. IDs and canonical keys use ASCII
`[A-Za-z][A-Za-z0-9:_.-]{0,127}`; canonical keys uniquely declared in
referents, not inferred from local ID, label or position. No source fetching.

Header exactly `id,referents,conditions`. Header referents are Participant,
Turn and SourceAnnotation only, all explicitly declared. Header metadata
predeclares the eight source-turn identities/speakers/numeric sequences
and annotation identities. This does not imply the utterance content is
available before its update. Each update exactly
`id,parent,turn_ref,speaker_ref,referents,conditions`. The update array
has exactly eight elements, meaningful numeric source-turn order 1..8.
First parent=null; later parent is exact immediately previous actual
local update ID. turn_ref refers to header Turn, speaker_ref to header
Participant, agreeing with the Turn object's declared speaker.
Do not sort updates by ID or reorder them. IDs can be entirely renamed.

A referent exactly `id,kind,canonical_key`, where kind is a canonical
object kind, or Fact, or Reading. Only header kinds are allowed in header,
and only nonheader kinds in updates. No hidden object attributes. Every
condition exactly `id,predicate,args`, where args is an array of typed
tokens, each exactly `{"ref":"local-referent-id"}` or
`{"literal":value}` (string, bounded integer or null as permitted by the
exact role; booleans unsupported). Condition argument order and arity are
normative, while the arrays of referent declarations and conditions inside
one scope are unordered sets. Exact duplicate condition terms reject even
if local condition IDs differ.

A reference must resolve to a declared local referent in header,
the same update or an earlier update, never a later update. Each
condition's first argument declares which referent it describes, and
must be declared in that same header/update (no retroactive extra
record). Header conditions can reference only header referents. Current
or earlier references are allowed only with exact role kinds. Source
metadata conditions may reference any declared header turn/annotation:
this is explicit provenance, not forward availability of future
utterance content. No inference from mere introduction or co-presence.

## Closed condition signatures and canonical projection

Canonical output must be reconstructed from declarations and actual
conditions alone, not expected gold. For each canonical object referent
(excluding Reading/Fact) exactly one condition `object:<Kind>`:
first arg ref to that own referent; then the exact additional fields in
the order written in the checkpoint Required Objects table. The following
explicit signature order (excluding first own ref) closes any ambiguity.

| Kind | Ordered remaining fields |
|---|---|
| Participant | none |
| Turn | sequence,speaker_id |
| SourceAnnotation | packet_sections |
| TargetContext | description |
| Proposition | predicate; for causal_reduction policy,metric,scope; for recorded_reduction observation_ref,metric |
| ClaimVersion | content_ref,introduced_by,source_turn |
| Observation | run_ref |
| TestRun | name |
| Export | run_ref,introduced_by,source_turn,completeness |
| MeasurementAspect | aspect_kind |
| MagnitudeUnresolvedQualification | target_proposition_ref,target_observation_ref,evidence_ref,source_turn |
| MeasurementMention | anchor_ref,source_turn |
| BroaderMeasurementScopeDescriptor | descriptor_kind,anchored_to_mention,resolution_state |
| MeasurementTargetAlternatives | owner_ref,selection_state,selected_reading,source_turn |
| AttributedStatus | holder_id,label,target_ref,source_turn |
| DisputedStatusAlternatives | owner_ref,selection_state,selected_reading,source_turn |
| StatusCondition | status_ref,condition_kind,evidence_ref,source_turn |
| CorrectionEvent | author,tracked_participant,target_context_id,old_version_ref,proposed_replacement_ref,source_turn |
| InitialCurrent | participant,target_context_id,version_ref |
| CurrentUseUpdate | participant,target_context_id,prior_version_ref,new_version_ref,source_turn,correction_event_ref |
| ReportEvent | reporter,source,content_ref,source_turn |
| CurrentReportEvent | reporter,content_ref,source_turn |
| OpenCausalQuestion | cause_literal,effect_ref,status,introduced_at,reaffirmed_at |
| ScopeAlternatives | owner_ref,selection_state,selected_reading,source_turn |
| CurrentReferentAlternatives | owner_ref,selection_state,selected_reading,source_turn |

Fields that are checkpoint references must be exact ref tokens targeting
correct local referent kinds. Others are literal tokens (e.g. Q1
cause_literal is literal text, source ReportEvent attribute is participant
reference, selected_reading is null). Proposition arguments reconstruct
a nested arguments object from the positional variant, all other
fields direct. Canonical identity from explicit canonical_key and kind
(Turn uses turn_id without type/id, InitialCurrent exact declared key
B11:initial:A:staging-reduction and no type/id).
Every object also has one or more distinct `object-origin` conditions
with exactly two ref tokens [object, header Turn/SourceAnnotation].
They reconstruct object_origins, never inferred source.

Every Fact referent has exactly one `fact:<predicate>` condition:
first arg own Fact ref; remaining arguments are the exact ordered roles
listed in the checkpoint Required Facts table (left-to-right in Exact
arguments column), typed ref vs literal per the checkpoint shape.
Every Fact also has exactly one `fact-source` condition with two ref
tokens [own Fact, header Turn/SourceAnnotation]. A fact role named source
in reports is a Participant ref, distinct from fact-source condition.
Canonical fact_id is declared canonical_key; no inferred fact or argument.

Each alternative object has exactly two distinct `reading-member`
conditions [set ref, Reading ref] in its own update. Reading referents
must be in that same update, each belongs to one set only. Each Reading
has exactly one `reading:T7`, `reading:D7`, `reading:S3` or
`reading:CR8` condition matching its owner's kind. Arguments:
own Reading ref, literal reading_label, and (T7 only) typed target_ref
to MeasurementAspect or BroaderMeasurementScopeDescriptor. For CR8,
one or more distinct `reading-includes` conditions [Reading ref,
included canonical object ref] of allowed checkpoint types. No child
selection, no independent reading origins. Reading IDs come from their
declared canonical keys, provenance solely from owning set. Distinct reading
roles and membership preserved; order does not select. Other conditions,
unconsumed/extra records, duplicate/missing condition, invalid
arity/literal/ref types fail, not silently discarded.

## Finite case placement and chain rules

Header contains the 3 Participant, 8 Turn and 2 SourceAnnotation objects
as above. Exact explicit source-case placement for nonheader objects:
t1 TargetContext, P1, claim_1, InitialCurrent; t2 B11:report:1;
t3 P2, claim_2, O2, RUN2, B11:corr:1, Q1, B11:scope:3;
t4 B11:update:1; t6 E2,MAG2,G6;
t7 M7,BMS7,T7,S7,D7,SC7; t8 B11:current:8,B11:report:2.
Object declarations with explicit source_turn must agree with their
placement; Q1 introduced_at=t3. Reading declarations have owning set's
update. No new object from a future update can be used as if already
available, even when its canonical ID happens to be known.

All Fact conditions with source.kind=turn belong to that turn's update
(explicit source metadata must match). Annotation-origin fact placement:
independent-check-absent and scope-owner in t3; measurement-context,
measurement-target,target-owner,disputed-owner in t7; current-owner in t8
(all suffixes B11:fact:...). An annotation fact remains annotation-grounded,
not utterance-grounded; placement is a declared discourse checkpoint,
not a new source origin. Nonheader object canonical key not in placement
table is unsupported by this finite carrier. Header extra well-formed
referents can structurally project but canonical completeness must reject.
Fact extra with supported predicate and a Turn origin may project; canonical
completeness must reject. Missing facts may project incomplete content
only where all declared referents/conditions resolve and consume exactly;
canonical validator must reject completeness. No auto-fill.

## Trace and report

Every projected canonical object/fact has exact trace keyed by canonical
key with fields:
- record_referent: actual local referent ID;
- scope_id: actual header or update local ID holding its declaration;
- referent_ids: sorted set of record referent, all directly used ref
  arguments including source and member Reading referents, and ref
  arguments of owned Reading conditions;
- condition_ids: sorted exact consumed local condition IDs, including
  membership and nested Reading conditions in the owning object trace;
- source_referent_ids: sorted exact object-origin or fact-source targets.

No facts or sources inferred from labels. Every local referent (including
readings) is consumed by exactly one top-level object/fact record or owned
reading, every condition consumed exactly once, every header/update included
in an explicit chain trace listing header ID and ordered actual update
{id,parent,turn_ref,speaker_ref}; trace referent IDs may recur as references.
All references and scope/role/cardinality are verified. Trace binds exact
raw carrier SHA256, not authentication. Projection and trace never access
canonical author gold; separate canonical source-case comparison can reject
source role, missing/extra records, current-use or provenance.

Report structure, identity, ordered chain, typed mapping/coverage and
actual local trace separately from canonical acceptance. On invalid
carrier no projection or trace; on well-formed but incorrect finite
projection trace can be local-resolved while canonical validation rejects.
Preserve meaningful update and turn order, only canonical unordered-set
normalization is permitted. Independent author actual carrier (migration
from reviewed checkpoint, not blind inference), trace targets and exact
mutation input inventory must freeze before adapter code. Include meaningful
condition role/arity/tag/type/order, broken parent/turn/speaker, future
reference, placement, provenance, reading membership, omitted fact,
duplicate/extra, local ID renaming preserving ordered updates, and malformed
inputs. No old Candidate B compatibility, DRT standards, scientific
causation, general model/provider ranking or ratification claim.
