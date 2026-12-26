# Finite B11 migrated Candidate-A graph carrier /0.1

**Proposed finite carrier**, not the historical unmerged v0.3.2 Candidate A
schema nor a claim of AMR/UMR standards conformance. The canonical target is
the independently reviewed source-case checkpoint merged at
`6b1eeb0531670b300e563deff1c8c3c5c5722fb5` (see
[b11-canonical-01/PROPOSED-CHECKPOINT.md](../b11-canonical-01/PROPOSED-CHECKPOINT.md)).
Its immutable authored fixture SHA256 is
`c24063662c41afb66a1fa7af45058c1d5499ffb04578aa63f99f10d83bc60043`.
This new graph migration explicitly supports the reviewed additive roles;
there is no automatic conversion from the old candidate or claim of
ratified B11. The source remains a synthetic dialogue, no telemetry.

## Graph envelope and identities

UTF-8 strict JSON object with exactly
`{"profile":"NOEMA-B11-GRAPH-CARRIER/0.1","case_id":"B11","nodes":[...],"edges":[...]}`.
Input at most 1,000,000 bytes, depth at most 16, 1..256 nodes, 0..1024 edges.
Unknown fields, duplicate JSON names, invalid Unicode/nonfinite values and
local/global identity collisions fail. Local IDs are ASCII
`[A-Za-z][A-Za-z0-9:_.-]{0,127}`; node and edge IDs share a unique local
namespace. Canonical keys use the same syntax, uniquely declared among
nodes; they are explicit attributes, never inferred from local IDs or
position. Local IDs need not resemble canonical keys. Node/edge order
is not semantic, turn sequence remains numeric. No source URL fetching.

A node has exactly `id,kind,canonical_key,attributes`. Its kind is one of
the canonical object kinds, or `Fact`, or `Reading`. For example:
```json
{"id":"nQ","kind":"OpenCausalQuestion","canonical_key":"Q1","attributes":{"cause_literal":"new_routing_policy","status":"open"}}
```
An edge has exactly `id,kind,from,to,role`. Kind is `role`,
`object_origin`, or `fact_source`. from/to are actual local node IDs.
For example:
```json
{"id":"eQ1","kind":"role","from":"nQ","to":"nObservation","role":"effect_ref"}
```
Local node IDs and edge IDs are disjoint, dangling endpoints reject,
unknown kind/role reject, and duplicate (kind,from,to,role) rejects even
with distinct edge IDs. Self-edge for a canonical annotation's own origin
is permitted because it references that declared packet annotation. No
arbitrary graph closure or implied fact.

## Total projection from local carrier

Use the closed object/reference and fact-role shapes documented in the
checkpoint. Projection does not read the expected canonical fixture or
fill missing values from expected records. The separate canonical validator
may compare the completed projection against its independently authored
gold. Actual content comes only from graph nodes and edges.

### Object nodes and role edges

For ordinary checkpoint object, node kind = exact canonical type,
canonical_key = exact object id. Its projected object has id=canonical_key,
type=kind. Turn node kind Turn has projected turn_id=canonical_key and
omits type/id. InitialCurrent node kind InitialCurrent has key exactly
B11:initial:A:staging-reduction, projects only participant,
target_context_id,version_ref, with no type/id. Object fields other than
identity have one of the following carriers:
- All literal fields appear exactly in attributes (e.g. sequence numeric
  integer, status label, completeness, predicate, metric, policy, selected
  null). Unknown or missing attributes reject. No canonical reference
  field may appear literally in attributes.
- Every reference field is exactly one kind=role edge whose role is the
  canonical field name. Target node must have allowed canonical object
  kind and supplies its explicit canonical_key. References use the
  checkpoint's typed roles, not labels. Wrong kind, missing or multiple
  singleton edge, or forbidden extra edge rejects. No inferred edges.
- Proposition node attributes have predicate, and literal argument
  fields flattened as `arguments.policy`, `arguments.metric`,
  `arguments.scope`. Recorded-reduction's observation_ref is a role edge
  named `arguments.observation_ref`. Predicate determines exact closed
  fields as in checkpoint. The adapter reconstructs arguments object,
  never a shadow nested argument object.
- Each alternative set carries literal selection_state and selected_reading
  (= null), source_turn and owner_ref as role edges, and exactly two
  kind=role edges with role `readings` to distinct Reading nodes. Reading
  node canonical_key = reading_id; its attributes exactly reading_label.
  A Reading belongs to exactly one alternative object. T7 Reading carries
  exactly one role edge target_ref to MeasurementAspect or
  BroaderMeasurementScopeDescriptor. D7 and S3 Reading has no role
  edges. CR8 Reading carries one or more distinct role edges
  included_fact_refs to permitted canonical object kinds. No child
  selection, no inferred resolution, no selected state.
- Every object node, including turns, participants, annotation and initial
  record, carries one or more distinct edges kind=object_origin, role
  exactly `origin`, to Turn or SourceAnnotation nodes. Each target supplies
  the exact supported canonical origin (turn_id or annotation_id); these
  form its object_origins entry. Reading origins are derived solely from
  owning alternative (no independent origin edges or source annotations).
  This is explicit source-reference carriage, not external authentication.

Reference fields are exactly the checkpoint's closed shapes; examples:
ClaimVersion.content_ref→Proposition, introduced_by→Participant,
source_turn→Turn; Observation.run_ref→TestRun; G6 target_proposition_ref,
target_observation_ref,evidence_ref→Proposition,Observation,Export;
CorrectionEvent tracked/author→Participant and versions→ClaimVersion;
SC7.status_ref→AttributedStatus,evidence_ref→Export; Q1.effect_ref→Observation,
introduced_at/reaffirmed_at→Turn; cause_literal is a literal (not reference);
CurrentReportEvent.content_ref→CurrentReferentAlternatives, no source field;
Reading target/included role types as above. All other fields follow the
one authoritative checkpoint shape and typed references.

### Reified facts

A Fact node kind Fact has canonical_key equal to its fact_id,
attributes contain exactly predicate and its literal argument fields
(flattened `arguments.<role>`), and each typed reference argument uses
exactly one kind=role edge with role `arguments.<role>`. Target kind must
agree with the checkpoint fact signature. An argument role named source
in `reports` is a Participant reference, NOT the evidence origin edge.
Every Fact node independently carries exactly one kind=fact_source,
role `source` edge to a Turn or SourceAnnotation node. Reconstruction
emits exact fact_id,predicate,arguments,source. No fact arises merely
from presence of objects or links not declared as a Fact. Facts are reified
because their roles can be n-ary, distinct from raw binary graph edges.
No hidden source, factual denial, event identity or causal closure.

All nodes and edges must be consumed by the projection. Every Reading
node is owned by exactly one alternative and no orphan/extra edge may
be dropped. Missing ordinary object/fact nodes may yield a well-formed
but incomplete projection only if no dangling or required edge remains;
the canonical validator must reject completeness. Unknown predicates
and kinds reject graph structural mapping. A graph may contain actual
extra well-formed canonical records; the finite canonical validator
must reject those extra identities. No autofill.

## Carrier trace and stage outcomes

For every projected canonical object/fact record, emit a trace keyed by
its canonical ID (including synthetic InitialCurrent key):
- record_node: actual local node ID;
- node_ids: exactly local record node plus all directly used role/ref/source
  edge target node IDs, including owned reading nodes, and reading role
  targets for a nested alternative;
- edge_ids: exactly local edge IDs used for this record (including
  nested reading role edges and ownership edges for an alternative);
- source_node_ids: exactly object-origin targets or fact-source target.

Collections are duplicate-free sets sorted by local ID. Readings are
traced inside their owning object, not as separate top-level canonical
records. The graph-wide aggregate of trace record nodes and embedded
reading nodes covers all local nodes; edge IDs cover all local edges
exactly once (referenced target nodes may recur in multiple traces).
Each ID must resolve to an actual graph node/edge and edge direction
and role verified; source-node kind is verified. Trace is derived from
actual consumed carrier records, never generated from a canonical
expected fixture. Report graph byte SHA256 for exact input binding;
a self-hash is not authentication. Canonical objects, facts and origins
are deterministically normalized only by the checkpoint's unordered set
rules (no order normalization of turn sequence).

Report graph structure, identity, typed mapping/coverage and actual
local carrier trace separately from canonical source-case acceptance.
A valid graph can project an incomplete/incorrect finite case and have
resolved local trace; that does not make canonical completeness or
source role correct. If graph fails mapping, no projection/trace is
claimed. A successful graph projection with accepted canonical check
is finite source-case graph-carrier conformance only. No scientific
truth, underlying telemetry, general semantic fidelity, blind model
reconstruction or candidate superiority is established.

## Preimplementation evidence requirement

Before adapter implementation, an independent author constructs an
actual migrated graph using reviewed source-case fixture and written
graph grammar. This is an authored encoding, not blind inference.
Freeze graph bytes, independent mapping provenance and expected exact
canonical output (the prior author fixture). Freeze mutation input bytes
and expected stages before code; test complete local-ID rename and
unordered permutation (same canonical content, different trace), omitted
required node/fact, dangling/wrong/multiple role/source edges, unconsumed
extra/orphan, invented provenance, swapped role, selected child, CR8
bundle, numeric turn order, malformed inputs and pin failures. No
unsupported historical candidate conversion or ranking.
