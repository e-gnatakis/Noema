# NOEMA-SX/0.2 Unified Candidate — Preflight Audit

**Status:** Living research audit of PR #28 branch; no ratification or full conformance claim.
**Scope:** Static review of the checked-in unified candidate, its examples, its initial validator/tests, and the Gemini Stage A.2 proposal.

## Findings requiring repair before independent Stage B decoding

### A1 — Malformed NOEMA-001 import example

In section 10, the `act_c01` form is not closed after its `body` field before the next `act` begins. The body and predicate close, but the enclosing act remains open. As written, the following `act_c02` is parsed as nested content of `act_c01`, not as a sibling act. This invalidates the example as a frame-level conformance fixture.

**Required repair:** close `act_c01` explicitly and parse the complete frame with the reference parser. Do not rely on visual inspection alone.

### A2 — Grammar is not normative enough to validate the authored corpus

Section 12 calls the EBNF a structural sketch, and it does not define operation-specific field cardinalities or allowed field names. The same document's semantic rules nevertheless claim rejection of unknown fields, malformed quotes, invalid qualification direction, role-schema violations, and lexical-closure violations. Those checks cannot be derived from the current grammar sketch alone.

**Required repair:** define a closed AST/schema for each operation and nested record type, including quote, qualify, relation, role_map, map, alt, request, and constraints. State which references may be forward references and which must resolve in the current frame/context history.

### A3 — The checked-in validator is a subset preflight, not the validator described by the draft

The Python validator currently handles ASSERT, OPEN, REPORT, ADOPT, SUPERSEDE, RETRACT, DENY, ASK, and REPLY at a shallow top-level level. It does not implement QUOTE as an operation, nested quote validation, qualification, relation role schemas, role_map alternatives, lexical registry validation, epistemic consistency, or a closed allowed-field schema. It also does not validate all required fields and field cardinalities for every operation. The tests cover parser nesting and a few identity/reference cases only.

**Required repair:** either narrow the specification's claims to exactly the implemented subset, or implement the missing schema and semantic checks. Keep the tool's output explicitly labelled as subset validation until then.

### A4 — The conformance corpus is not yet executable evidence

Section 14 labels cases V01–I14 as specification expectations, not test results. The checked-in unit tests do not cover most of those cases. The tests must be run against the exact checked-in files and the corpus expanded to include the semantic distinctions the draft promises.

**Required repair:** convert every normative positive/negative case into a fixture; run `python -m unittest` and record the actual command, environment, and result. Add malformed-frame and full NOEMA-001 import/response fixtures.

## Gemini proposal: useful contribution and fidelity hazards

Gemini's strongest contributions are explicit statement delimiters, disjoint participant/item/context/message namespaces, named predicate roles, a versioned lexical registry, and a clear separation of speech-act, truth/value, and candidate-set layers. These are compatible with the unified candidate's direction, though its syntax was not adopted wholesale.

Two parts of Gemini's own NOEMA-001 encoding should not be carried into the unified candidate without correction:

1. Gemini decomposes the source's `cause=rp_new` attached to c1 into a new item `#c1_cause`. This can be a valid normalized representation only if the import explicitly records the structural transformation and preserves the relation's attachment to c1. Treating it as an independent source assertion risks changing the source's proposition boundaries.
2. Gemini adds typed qualifications (`evidence_incomplete` and `magnitude_unknown`) between c4 and c2, although the original b-report only supplies an untyped `qualifier=#c4`. It also encodes a response with `endorse=1` for c4 and `verify=0`, and attaches `verify=0` to c2. Those stance/verification values are not stated for c's original assertion of c2 or c4. They must not be inferred from authorship or from the existence of an incomplete export.

The unified candidate correctly leaves the c2 qualification type and attachment layer as `not_asserted`; it should continue to avoid importing Gemini's extra stance and verification claims.

## Semantic invariants to retain

- c1's cause relation belongs to c1; c3 separately leaves the cause of c2 unknown.
- c2 is c's observation; it is not proof of c1's cause claim.
- c4 says the run-2 export is incomplete and c2's magnitude is unknown; it does not negate c2's occurrence.
- a's adoption/supersession is local to a; no other participant's store is inferred.
- c5 preserves both status alternatives and both role-map alternatives.
- c6 preserves both target alternatives and remains separate from c5.
- b's reports preserve original authorship, non-endorsement, and non-verification exactly where stated; these attributes must not be transferred to a or c.
- The response must not infer a participant's private state or an unstated endorsement/verification status.

## Gate recommendation

Do not merge PR #28 or launch Stage B decoding yet. First repair A1, make the schema/grammar/validator contract internally consistent (A2–A3), execute an expanded test suite (A4), and then freeze a candidate hash for independent decoding.

### A5 — QUOTE is simultaneously described as an operation and as an inert nested record

Section 4.1 lists `QUOTE` alongside top-level speech-act operations. Section 7.2 instead defines `(quote ...)` as an embedded data object with `executes no`, and section 11 nests such objects under `(quotes ...)` inside a REPLY. The validator rejects QUOTE as an unsupported top-level operation and does not validate nested quote records.

This is not just implementation incompleteness: the semantic category is ambiguous. A quotation can be (a) a communicative act performed by a speaker, and (b) an inert representation of the quoted source content. These should be separate layers.

**Required repair:** define a top-level act such as `REPORT` or `QUOTE_ACT` that contains one or more inert `quoted_record` values; reserve `quote` for the non-executable embedded record. Specify whether the quote act itself makes any fidelity/endorsement claim, and ensure the embedded record cannot mutate source authorship or execute its embedded operation.


## Repair status after validator implementation pass

The following status reflects commits on `research/noema-sx-02-unified-candidate` after the original audit findings:

| Finding | Current status | Evidence / remaining work |
|---|---|---|
| A1 malformed import act boundary | **Repaired and exercised** | The complete NOEMA-001 import is now a checked-in fixture parsed and validated in CI. |
| A2 grammar/schema gap | **Partially repaired** | Closed top-level operation fields and an executable initial registry now exist. Predicate/relation role schemas and role-map alternatives are checked for the supplied `net_ops_02` registry. The EBNF remains a permissive sketch and the registry is illustrative, not complete. |
| A3 validator undercoverage | **Partially repaired** | In addition to top-level and reference checks, an optional lexical pass validates declared predicate/function names, relation names, named roles, required/optional cardinality, argument types, nested predicate terms, alternatives, and role-map alternatives against a supplied registry. It does not yet validate every semantic position, all cross-frame state/commitment synchronization, or complete qualification semantics. Quote payload/source equivalence is now checked for same-frame acts and imported acts carrying a complete context-registry record. |
| A4 test evidence | **Partially repaired; CI verified** | GitHub Actions on Python 3.12 passed 52 tests, including same-frame and imported quote payload fidelity, partial-quote identity preservation, cross-frame REPLY and clarification-ASK resolution, malformed registry rejection, argument-type rejection, and the complete NOEMA-001 import fixture with the typed `net_ops_02` registry. This is bounded executable evidence, not full conformance. |
| A5 quotation category ambiguity | **Repaired in draft; implementation strengthened** | QUOTE was removed from the top-level operation list. `quote` is inert. The validator now compares faithful payloads exactly against source act records; partial/uncertain payloads must be unchanged ordered subsets and preserve available identity metadata. Cross-frame sources require complete context records. |

### Additional implementation constraints discovered

1. **Context-spanning references:** the response frame quotes source acts and answers an ASK from an earlier message in the same context. The validator needs an explicit, typed context registry to validate those references; a single-frame-only lookup is insufficient.
2. **Clarification ASK:** the response example uses `in_reply_to` and `about` on a follow-up ASK. The operation schema now marks these as optional clarification fields, but cross-frame parent-ASK resolution is not yet implemented.
3. **Backward-reference enforcement:** the specification requires backward references, but the validator's current reference pass still needs explicit definition-position checks for every item/act reference.
4. **Semantic commitment rule:** ASSERT adds its item to the speaker's local commitment store; OPEN does not. This rule was added to make SUPERSEDE/RETRACT transitions operationally well-defined. It must be independently reviewed rather than treated as settled doctrine.
5. **Lexicon completeness:** `lexicons/net_ops_02.json` now supplies a machine-readable experimental registry. Its coverage is deliberately limited to the vocabulary and signatures needed by the current NOEMA-001 import fixture; it is not a complete language lexicon, and lexical validation is opt-in through the validator API/CLI.

**Current gate:** the initial lexical/role-schema slice, full import fixture, same-frame and context-backed quote-fidelity checks, and context-backed ASK/REPLY resolution are executable and CI-tested. Continue expanding semantic-position coverage, cross-frame state/commitment synchronization, qualification semantics, and the conformance corpus. Do not merge or freeze for Stage B yet.

