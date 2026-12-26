# Experimental NOEMA-DISCOURSE/0.3 — occurrence and observation act

**Status:** proposed minimal experimental profile extension, not a ratified NOEMA standard. Existing DISCOURSE/0.1 and /0.2 profiles, code, canonical bytes and fixtures remain unchanged.

## Expressive gap

The original [typed discourse](../discourse-01/README.md) distinguishes speaker, attributed actor, scope, source, reported stance, conflicts and history. The [exact quantity extension](../discourse-02/SPECIFICATION.md) adds an exact signed reduced rational with unit and uncertainty. Neither explicitly distinguishes the content of a claim that an event occurred from the content of a claim that an observer performed an observation act about an event description. A negative observation-act report is not a negative event-occurrence report.

[Run 002](../language/run-002/README.md) motivated the separation of event descriptions and observation-act descriptions with optional independent observation scope. Its recursive schema remains a separate experiment. This proposal is a smaller bounded native discourse grammar: a description with opaque predicate/subject and explicit prior event scope; a reported occurrence or reported observation act involving that description. It does not import arbitrary recursive propositions, persistent event IDs, causal relation, observation truth, or event co-reference. Identical event descriptions are not assertions of identical real-world event identity.

## Syntax and normalized contract

Use header `(hello NOEMA-DISCOURSE/0.3 CONTEXT PARTICIPANT PARTICIPANT...)`. The canonical frame, ID, text, URL, source, scope, reference, resource, count, fact, quantity and uncertainty grammar/rules of /0.2 are unchanged. Add:

```
EVENT_DESCRIPTION = (event PREDICATE SUBJECT EVENT_SCOPE_ID)
STATEMENT = existing count | existing fact | existing quantity
          | (occurrence EVENT_DESCRIPTION affirm|deny)
          | (observation OBSERVER OBS_SCOPE_ID EVENT_DESCRIPTION affirm|deny)
QUERY = existing count/fact/quantity query
      | (occurrence EVENT_DESCRIPTION)
      | (observation OBSERVER OBS_SCOPE_ID EVENT_DESCRIPTION)
```

PREDICATE and SUBJECT are the existing bounded exact text atoms. EVENT_SCOPE_ID and OBS_SCOPE_ID, when present, are **explicit prior scope record IDs** (required fields for their respective forms). The outer claim or question's existing scope is independently retained. These scope references may identify the same or different existing scope; the grammar never silently substitutes one for another. Do not invent a scope if the source did not supply an intended one; a narrower task can ask for clarification instead. The OBSERVER is an exact ID, not an authenticated identity or required session participant; it is distinct from the transmitting speaker and attributed actor even if their supplied labels happen to be equal.

The nested event is an inert description, not by itself a claim and not a persistent event identifier. Its enclosing occurrence polarity refers to the **reported occurrence** of an event satisfying that description in the event scope; the enclosing observation polarity refers to the **reported occurrence of the specified observation act** by the observer in observation scope about the event description. Neither makes a world-state determination or proves the event or observation occurred. An observation-act denial does not entail an occurrence denial; observation affirmation does not establish occurrence truth, causation, raw measurement validity or independent verification.

Normalization uses exact closed JSON shapes:

```json
{"kind":"occurrence","event":{"kind":"event_description","predicate":"p","subject":"x","scope":"s2"},"polarity":"affirm"}
{"kind":"observation","observer":"Lab","observation_scope":"s3","event":{"kind":"event_description","predicate":"p","subject":"x","scope":"s2"},"polarity":"deny"}
```

Queries have the same kind and nested fields with no polarity field. No guessed event ID, implicit observer identity, extra fields or nested source reference is synthesized. The original outer claim fields (mode, reported certainty, exact actor, transmitting speaker, claim scope and prior source evidence) still apply.

## Ledger rules

All /0.2 legacy rules are preserved in mixed transcripts. For occurrence and observation statements, the event predicate, subject and event_scope are exact parts of their signatures. The signatures are type-specific:

- Occurrence: (occurrence, event predicate, event subject, event scope).
- Observation: (observation, observer, observation scope, event predicate, event subject, event scope).

In both cases the outer claim/question scope is checked separately, as in previous profiles. Different kinds, observers, event scopes, observation scopes, predicate or subject cannot be treated as the same signature.

Conflict requires distinct active claims with the same outer scope and exact type-specific signature and differing reported polarity; it records disagreement only. Occurrence versus observation is not a conflict of the same kind. A correction requires earlier active old and later active replacement with same attributed actor, outer scope and exact signature, changing reported polarity, mode or certainty. An attempted scope/observer/type change is a different claim, not a valid correction under this profile. Withdrawal retains the existing actor check and exact old claim reference.

A matching open query can receive an explicit answer pointing to an active certain claim of the same outer scope and exact type-specific signature. An answer with reported denial may resolve the recorded question just as an affirmative reported answer may; this does not assert event/act occurrence. Correction/withdrawal can make the answer stale, and only an explicit matching new answer renews it. Event and observation claims cannot directly satisfy `all-pass` (count only) or `affirm` (fact only) dependencies. Only the existing explicit matching question resolution can serve as a `resolved` dependency. The existing unknown conditions and exact-reference state semantics apply; no event equivalence, co-reference substitution, causal or statistical inference is added.

Invalid, undeclared/forward scope references or wrong reference kinds are rejected in both claims and queries. No source URL is opened, no event or actor authenticated, no scientific truth/proof established and `authorization_established=false` remains.

Fictional example with explicit separate roles/scopes:

```
(hello NOEMA-DISCOURSE/0.3 demo a b)
(scope s1 b report statement-context)
(scope s2 b event occurrence-scope)
(scope s3 b observation observation-scope)
(source e1 b https://example.org/report)
(claim c1 b Team reported s1 certain (occurrence (event changed sample s2) affirm) (evidence e1))
(claim c2 b Team reported s1 certain (observation Lab s3 (event changed sample s2) deny) (evidence e1))
```

Here the reported occurrence and the denied observation act coexist without inventing a conflict, because the two claims are of different kinds. A receiving system must not silently collapse these into one fact.

## Actual public reported occurrence example

The [pinned public Palmer packet](https://raw.githubusercontent.com/e-gnatakis/LibraryOfAlexandriAI/1efe8a604721ebebbf52550a5b05a233077bb992/examples/research_packets/palmer.json), SHA-256 `3c69208b6bccae510ce8b732b79f50104259196b9c156a8156db28b5455dfeaa`, contains `local_descriptive_calculation.status = "MATCHES_PINNED_RESULT"`. The following authored report represents only the recorded local descriptive recomputation status:

```
(hello NOEMA-DISCOURSE/0.3 palmer a b)
(scope s1 b packet claim-palmer-penguin-sample-body-mass)
(scope s2 b sample palmer-local-descriptive-calculation)
(source e1 b https://raw.githubusercontent.com/e-gnatakis/LibraryOfAlexandriAI/1efe8a604721ebebbf52550a5b05a233077bb992/examples/research_packets/palmer.json)
(claim c1 b Library reported s1 certain (occurrence (event local-descriptive-calculation-matched-pinned-result palmer-sample-calculation s2) affirm) (evidence e1))
```

The packet reports its own bounded recomputation status; the attributed project label is not an authenticated observer. The NOEMA representation does not perform that calculation, raw measurement replication, AXIOM replay or canonical promotion. Any observation-act examples are fictional rather than inventing a real observer, and any independently executed arithmetic requires its own separate evidence.

## Compatibility and acceptance

Version-specific decoders reject unknown versions and unsupported constructs. /0.3 can project to /0.2 only when all records and queries are previous-profile constructs, replacing only the exact header version and validating equality of complete normalized records and ledger state apart from profile identifier. If any occurrence or observation statement/query exists anywhere in history, including inactive claims, projection fails closed. Projection to /0.1 is an additional explicit /0.2 legacy-only projection; quantities are also rejected. No lossy representation as an opaque fact, count, quantity or causal claim. Original /0.1 and /0.2 fixtures remain unchanged.

Before implementation, independently author and freeze valid/invalid cases and expected normalized new statements/queries and ledger state from this written grammar. Include distinction of occurrence vs act and denial scope, explicit event and observation scope (same or different), observer distinct from actor/speaker, conflicts with same versus different signatures, invalid scope-kind/forward references, correction/withdrawal/history and stale/reanswer, direct dependency refusal and exact legacy projections, plus sourced occurrence and fictional observable-act examples. Preserve any mismatch between independent expected contract and implementation. Passing this bounded conformance is not evidence of scientific truth, model superiority or an external cross-provider result.
