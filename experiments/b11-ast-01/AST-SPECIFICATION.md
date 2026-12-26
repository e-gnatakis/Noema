# Finite B11 migrated typed AST carrier /0.1

Proposed distinct recursive constructor tree, not the unmerged historical
Candidate C schema or a ratified semantic language. Target is the exact
reviewed B11 finite canonical checkpoint merged at
6b1eeb0531670b300e563deff1c8c3c5c5722fb5 with independent author fixture
SHA256 c24063662c41afb66a1fa7af45058c1d5499ffb04578aa63f99f10d83bc60043.
See [written checkpoint contract](../b11-canonical-01/PROPOSED-CHECKPOINT.md).
Previous migrated graph and DRT adapters are not input to this authoring
or projection. The dialogue is synthetic, no telemetry.

## Tree envelope and node identity

Strict UTF-8/JSON, 1,000,000 bytes max, depth max24 (recursive constructor
nesting), 1..2048 AST nodes, duplicate JSON names/invalid Unicode/nonfinite
numbers reject. Every AST node has globally unique local id
ASCII `[A-Za-z][A-Za-z0-9:_.-]{0,127}`. This includes containers, turn
metadata references, record constructors, role children, literals,
references, origins, reading and argument structures. Canonical keys use
same syntax and are uniquely declared on canonical record/reading nodes;
they are not inferred from local IDs, labels, position or tree paths.
No source URL fetching, no unknown fields or constructors.

Root exactly `id,ctor,profile,case_id,children`, ctor="Case",
profile="NOEMA-B11-AST-CARRIER/0.1", case_id="B11"; children exactly
[Header,Discourse] in that order. Header and Discourse exactly
`id,ctor,children`. Header children are Participant,Turn,SourceAnnotation
record constructors only. Discourse children exactly eight TurnBlock
nodes in meaningful numeric turn order 1..8. TurnBlock exactly
`id,ctor,turn,speaker,children`; turn and speaker are explicit Ref nodes
targeting header Turn and Participant record node IDs, agreeing with the
declared Turn numeric sequence and speaker. Header metadata predeclares
turn identities but does not make future utterance content available.
TurnBlock children are nonheader objects and facts. No sorting meaningful
Block or root order. Header record children, block record children, named
Role/Origin collections and reading/ref sets are unordered by meaning.

Canonical object constructor node exactly
`id,ctor,canonical_key,children` with ctor="Object:<Kind>" where Kind is
the exact checkpoint object type. Fact constructor node same shape with
ctor="Fact:<predicate>". Reading constructor node same shape with
ctor="Reading:T7", "Reading:D7", "Reading:S3", or "Reading:CR8".
Every record/reading's canonical identity is explicit canonical_key.
Record object kind determines exact closed children and fields.
Canonical Turn uses turn_id without id/type; InitialCurrent uses exact
key B11:initial:A:staging-reduction without id/type; others id/type.

Role node exactly `id,ctor,role,value` with ctor="Role", role exact
named canonical field in that parent, value typed subtree. Exactly one
Role per expected field. Literal node exactly `id,ctor,value` with
ctor="Literal", scalar string, bounded integer or null as permitted by
that role (no booleans). Ref node exactly `id,ctor,target` with ctor="Ref",
target actual local canonical object record node id, not canonical_key.
Each ref must resolve correct declared kind in header or same/prior
TurnBlock, never later block content. Header refs only header. Local
record IDs are not references to physical entities or authenticated actors.

Origin node exactly `id,ctor,value` with ctor="Origin", value a Ref
to a header Turn or SourceAnnotation record. Object constructor has
one or more distinct Origin children forming object_origins entry.
Fact constructor exactly one Origin child forming fact.source. Reading
has no Origin children (inherits owning set). Origin references are
metadata to predeclared turns/annotations; later source turn metadata is
allowed in earlier record origin only where the actual carrier states it,
not earlier availability of that utterance.

## Closed constructor fields and typed subtrees

Every object uses the exact field names and types of the checkpoint
Required Objects table, excluding id/type/turn_id synthetic identity
fields. A literal role uses a Literal node; typed reference role uses
a Ref node only. Argument structure nodes are explicitly recursive:
Proposition has Role predicate→Literal and Role arguments→
`{"id":...,"ctor":"Arguments","children":[Role,...]}`, whose exact Role
names and typed values follow the selected checkpoint predicate
(causal_reduction policy,metric,scope literals; recorded_reduction
observation_ref Ref and metric Literal). No raw argument JSON object,
no hidden field or duplicate role. Q1 cause_literal is literal
policy description, not event ref. ReportEvent.source is Participant
Ref distinct from Origin, CurrentReportEvent has no source role.

Fact:<predicate> ctor's children contain exactly one Role per named
canonical argument from the checkpoint Required Facts table, correct
literal or typed Ref, and exactly one Origin. The predicate is explicit
constructor type; no fact emitted merely from co-presence/other subtrees.
No invented source, denial, causal inference or closure.

Alternative constructor carries exact owner_ref Ref, selection_state
Literal, selected_reading Literal(null), source_turn Ref, and Role
readings→`{"id":...,"ctor":"Readings","children":[Reading,...]}`
with exactly two distinct Reading nodes of exact owner-specific ctor.
The Reading has one Role reading_label→Literal; T7 also target_ref→Ref
to MeasurementAspect/BroaderMeasurementScopeDescriptor; D7/S3 have no
additional role; CR8 also included_fact_refs→
`{"id":...,"ctor":"RefSet","children":[Ref,...]}` with one or more
distinct typed object targets of allowed checkpoint kinds. All readings
owned inside their actual tree, globally unique canonical key, no
separate reading origin, no selection from order or inferred values.
No automatic latest successor reference, no duplicate reading membership
or duplicate RefSet target.

Every declared canonical object/fact/reading constructor is consumed,
and every AST container/Role/value/Ref/Origin/nested child consumed
exactly once; no unknown/unconsumed subtree or missing required child
may be dropped or filled. Unknown kind/predicate/role, wrong child count,
wrong literal/ref/constructor, wrong target kind, unresolved local ref,
duplicate ids or role, invalid placement/source, and excess limits reject.
A removed complete fact constructor can yield a well-formed incomplete
canonical projection; canonical completeness must reject, not fill.
A well-formed extra header object or supported fact may similarly project
and be rejected separately as extra canonical record.

## Finite source-case placement

Header Participant,Turn,SourceAnnotation. Nonheader object canonical key
placement: t1 TargetContext (B11:claim-slot:staging-reduction), P1,claim_1,
InitialCurrent; t2 B11:report:1; t3 P2,claim_2,O2,RUN2,B11:corr:1,Q1,
B11:scope:3; t4 B11:update:1; t6 E2,MAG2,G6; t7 M7,BMS7,T7,S7,D7,SC7;
t8 B11:current:8,B11:report:2. Object source_turn must agree with own
block, Q1 introduced_at=t3. Reading constructor belongs to actual
nested owning set in same block. Nonheader unknown canonical object key
unsupported by this finite carrier.
Fact Origin kind Turn must match block. Annotation-origin facts:
independent-check-absent,scope-owner in t3; measurement-context,
measurement-target,target-owner,disputed-owner in t7; current-owner in t8
(all suffixes B11:fact:...). Annotation origin is preserved, not converted
to utterance source. This explicit placement declares discourse availability;
header future-turn references are source metadata only. Numeric turn order
and earlier/same content rules are mandatory.

## Projection and actual local trace

Project canonical records from tree roles only; do not read expected
canonical fixture during projection. Canonical comparison is separate
finite checkpoint validation. Normalize only the checkpoint's unordered
set fields. Exact trace for every projected canonical object/fact keyed by
its canonical key:
- record_node: actual local record constructor ID;
- scope_id: actual Header or TurnBlock id;
- record_path: exact JSON Pointer path to actual constructor in input tree
  (root path "", e.g. /children/1/children/0/children/0);
- node_ids: sorted set of all actual AST IDs consumed in that record subtree
  (including named Role, Literal, Ref, Origin, Arguments, Readings, nested
  Reading and RefSet descendants, not referenced record targets);
- ref_target_ids: sorted set of actual local target record IDs of all
  Ref nodes in that subtree;
- source_target_ids: sorted set of target record IDs from Origin refs.

Separate structure trace lists exact root/header/discourse IDs and ordered
block metadata (block_id,turn_ref_node,speaker_ref_node,turn_target,
speaker_target). The structure_node_ids set is root/header/discourse,
every actual TurnBlock, and its two metadata Ref node IDs; the union with
all disjoint record subtree nodes covers **every AST node exactly once**.
Reference target IDs may recur, but not counted as duplicate consumption.
Exact raw carrier SHA256 binds the projection/trace, not authenticity.
Renaming local IDs or reordering unordered siblings may change trace
IDs or paths while preserving canonical content, never meaningful order.
Typed tree/identity/ordered chain/mapping failures produce no trace;
well-formed local trace can resolve while canonical semantic roles or
completeness reject. Report these layers separately.

An independently authored actual tree migration (from reviewed pinned case,
not blind reconstruction) and independent selected exact local trace
records plus exact mutation input hashes must freeze before adapter code.
Negatives include omitted complete facts/roles, duplicate/unknown local ID
or constructor/role, wrong nested constructor or type, dangling and forward
refs, wrong order/turn/speaker/placement, source roles, reading and RefSet
scope/targets, unconsumed subtree, malformed/oversize input. Positive
local ID rename/valid unordered sibling permutation retains order and
canonical content. No historical Candidate C or general language conformance,
scientific evidence, causality, authority or candidate ranking.
