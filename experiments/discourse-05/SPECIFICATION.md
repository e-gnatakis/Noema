# Experimental NOEMA-DISCOURSE/0.5: exact attributed causal claims and open causal questions

Status: proposed bounded experimental extension of /0.4. This grammar specifies
transported assertions and questions, not a theory, inference engine or
scientific causal-validation procedure. It addresses the distinction between
a recorded occurrence and an unresolved causal question in B11 and Run 002.
It does not implement B11's candidate A/B/C canonical contract, correction
proposal/adoption distinction or plural alternatives; those remain separate.

## Wire and normalized form

All /0.4 framing, lexical limits, canonical encoding, prior references, and
record semantics apply unchanged except that the header is
`(hello NOEMA-DISCOURSE/0.5 CONTEXT SPEAKER SPEAKER [...])` and the existing
`claim` statement and `open` question alternatives each gain one form:

```
(claim ID SPEAKER ACTOR MODE OUTER_SCOPE CERTAINTY
  (causal CAUSE_CLAIM EFFECT_CLAIM POLARITY) (evidence SOURCE [...]))
(open ID SPEAKER OUTER_SCOPE (causal CAUSE_CLAIM EFFECT_CLAIM) REASON)
```

These displayed line breaks are illustrative only; canonical syntax uses one
record per line and single spaces. `POLARITY` is exactly `affirm` or `deny`;
all other enclosing record fields are identical to /0.4. The causal statement
object has exactly the keys and values
`{"kind":"causal","cause_claim":"c1","effect_claim":"c2","polarity":"affirm"}`
with validated IDs and polarity. A causal query has exactly
`{"kind":"causal","cause_claim":"c1","effect_claim":"c2"}`.
There is no causal strength/probability, mediation, necessary/sufficient cause,
correlation, timestamp, recursive causal endpoint or inferred direction.

Both endpoint IDs must resolve to **distinct, strictly prior claim records**,
each having statement kind `occurrence` and reported polarity `affirm`. Their
outer claim scopes must both exactly equal the causal claim or question's outer
scope ID. Each endpoint retains its own prior validated event-description scope
(no requirement that these embedded scopes equal each other). Neither an
observer act, a source, a fact, a quantity, another causal claim, nor a stance is
an occurrence endpoint. An occurrence with reported polarity deny is outside
this syntax's domain; rejection of a denied anchor is not proof of causal
falsity. A future/nonexistent claim ID, wrong kind, wrong outer scope, identical
endpoint ID or unbound source is invalid.

Both historical and active affirmed occurrence claims are eligible; the
reference identifies its exact immutable report, not a physical event identity.
Endpoint actors, modes, certainty and embedded scopes are not copied into the
relation. The causal claim has its own transmitting SPEAKER, ACTOR, MODE,
CERTAINTY, OUTER_SCOPE and distinct prior evidence source IDs. A source
reference is syntactic, not authenticated testimony. Affirm/deny describes the
causal relation as reported by that actor, **not** the occurrence polarities.
Neither relation nor endpoints become true by being transported. Multiple
reports with equal event descriptions are not co-referenced.

## State and explicit update rules

The causal signature is the ordered tuple (causal, cause_claim, effect_claim).
Swapping endpoint IDs is a different signature even if both descriptions are
identical. Causal claims use the existing claim-state machine. A conflict
record requires active causal claims with exactly the same ordered pair and
outer scope, differing polarity; none is inferred. A correction requires
the same active kind, ordered pair, outer scope and actor, prior ordering,
a change to polarity, mode or certainty, and explicit evidence as in /0.4.
A withdrawal requires the active claim and matching actor. A later superseding
or withdrawal of an endpoint does not silently replace the endpoint or change
the relation's own state. The original occurrence claim remains in history.

A prior causal open question is unresolved until an explicit answer record
references an active certain causal claim with exactly its ordered pair and
outer scope; no answer is inferred merely from the presence of that claim.
A changed or withdrawn answering causal claim makes the answer stale, and
only an explicit new compatible answer resolves it again. Endpoint lifecycle
alone does not change relation/answer state. A resolved-question dependency
retains prior explicit semantics (met when the question has an active
certain matching answer, otherwise unknown). Direct all-pass or affirm
dependencies on a causal claim remain unsupported, even when it is certain.
This is discourse resolution, not scientific validation or authority.

An explicit stance may target a causal claim under existing same-scope prior
claim rules; it does not change the causal claim's polarity or state.

When any causal statement/query occurs, state additionally includes exactly
`causal_endpoint_states`, a map keyed by ID of each causal claim or causal open
question. Each value has exactly `{"cause":"active","effect":"superseded"}`
with final claim-state labels `active`, `superseded`, or `withdrawn` for the
two original occurrence claim IDs. This map never adds successor IDs,
inferred relations, transitive closure, or inferred truth or authorization.
The field is absent entirely when no causal claim/query occurs.
Every inherited state view retains its prior definition. In particular
`authorization_established` remains false.

## Compatibility

A transcript containing any causal statement or query is incompatible with
all earlier profiles and cannot be projected there. Otherwise replace only
the exact version header with /0.4, require exact normalized records and state
apart from profile label, and emit the unchanged earlier canonical bytes.
Further projection to /0.3, /0.2 or /0.1 must also pass each earlier explicit
projection rule. Earlier profiles still reject a /0.5 header.
No best-effort or lossy translation. Resource bounds remain /0.4.
