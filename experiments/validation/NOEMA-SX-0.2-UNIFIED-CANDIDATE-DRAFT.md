# NOEMA-SX/0.2 — Unified Candidate (Research Draft)

**Status:** Unratified research candidate; not a canonical NOEMA grammar  
**Inputs:** Independent Stage A.2 proposals from Claude, Gemini, Grok, and Qwen  
**Purpose:** Consolidate defensible design features while preserving unresolved information  
**Compatibility:** NOEMA-SX/0.1 is an immutable experimental source profile; this document specifies an explicit import into 0.2 rather than rewriting 0.1.

> This draft is a synthesis, not a vote. No proposal is adopted wholesale. No interoperability, efficiency, or correctness claim is made until the grammar, validator, and independent decoding tests have been executed.

---

## 1. Design decisions

The candidate adopts the following requirements:

1. **Parse deterministically.** Every frame, act, relation, and value has explicit boundaries.
2. **Preserve provenance.** An item's author is immutable. Reporting, quoting, adopting, and disputing do not silently change authorship.
3. **Separate speech act from proposition value.** Assertion, open issue, report, quotation, adoption, supersession, retraction, denial, and request are distinct operations.
4. **Preserve epistemic distinctions.** `unknown`, `false`, `not_asserted`, `unverified`, and unresolved `alt(...)` are not interchangeable.
5. **Preserve ambiguity as data.** Multiple role maps or values can remain explicitly unresolved. The decoder must not choose one by likelihood.
6. **Scope state transitions.** A participant's local commitment is not shared consensus.
7. **Make qualification directional and typed only when supported.** An unknown qualification type remains unknown; the schema must not force a guessed type.
8. **Correlate requests explicitly.** Replies link to request IDs, not conversational position.
9. **Keep the core small.** No programming language, hidden execution, mandatory ontology, or external calculus is introduced.

## 2. Deliberate non-decisions

These remain open and must not be silently standardized in this candidate:

- Whether every `alt` is closed-world. In this profile, `alt` means the listed alternatives are the represented candidate set; it does not prove that reality contains no other possibilities unless the act explicitly says `exhaustive yes`.
- Whether a current pointer with underspecified owner may be used for state-changing operations. This candidate permits reporting it, but not silently assigning its owner.
- How peers record negotiated consensus, quorum, or partial agreement.
- Canonical structural hashing and equivalence of quoted acts.
- Probabilistic confidence, temporal intervals, and graded belief.
- Dynamic lexicon negotiation and version synchronization.
- Binary compression and token-efficiency optimization.

## 3. Message frame

A transmission is one self-contained frame:

```lisp
(frame
  (profile NOEMA-SX/0.2)
  (context n001)
  (message msg_002)
  (participants a b c)
  (lexicon net_ops_02)
  (acts
    ...))
```

Rules:

- Exactly one `profile`, `context`, and `message` field.
- `participants` declares the participant identifiers used in this frame.
- `lexicon` names a versioned lexical registry supplied with the bootstrap or embedded in the frame.
- `acts` contains one or more acts.
- Lists are parenthesized. Atoms are whitespace-delimited. Strings, if later introduced, must use a separately specified quoted-string grammar; this draft does not rely on free text inside semantic payloads.
- Comments, macros, variables, evaluation, and implicit execution are not part of the wire format.
- Unknown operators, fields, relation names, and undeclared lexical atoms are rejected. An extension requires a new registered profile or lexicon version.

## 4. Core act model

Each act has a unique act identifier, a speaker, an operation, and operation-specific fields:

```lisp
(act act_id
  (speaker participant)
  (op OPERATION)
  ...)
```

The act ID identifies the speech act, not the proposition/item it references. Item IDs and act IDs occupy separate namespaces.

### 4.1 Operations

| Operation | Meaning | Does not mean |
|---|---|---|
| `ASSERT` | Speaker asserts an item. | External verification or universal truth. |
| `OPEN` | Speaker raises an unresolved item. | Assertion that one candidate is true. |
| `REPORT` | Speaker reports an existing item with explicit source and stance. | Endorsement or authorship transfer. |

| `ADOPT` | Speaker adopts an item into their own commitment store. | Other participants adopt it. |
| `SUPERSEDE` | Speaker changes their own active pointer from an old item to a new item, retaining history. | Retraction, falsification, deletion, or consensus. |
| `RETRACT` | Speaker withdraws their own prior commitment. | The proposition is objectively false. |
| `DENY` | Speaker asserts that a target proposition is false or rejects it under a declared denial mode. | Mere non-endorsement. |
| `ASK` | Requests a specified operation or clarification from a recipient. | An assertion or an answer. |
| `REPLY` | Responds to a request and explicitly correlates to it. | Automatic satisfaction of every request constraint. |

Operations are case-sensitive. An implementation must reject an operation not defined by the active profile.

### 4.2 Item identity and authorship

An item is introduced once:

```lisp
(act act_a01 (speaker a) (op ASSERT)
  (item #c1)
  (author a)
  (body ...))
```

- The author is immutable.
- A later REPORT references the original item and author; quotation is represented by a nested inert `quote` record.
- A REPORT has a separate reporter field.
- A nested `quote` record preserves the quoted act's speaker, operation, item, author, and payload.
- No later operation may redefine an existing item ID.
- A report chain records each reporting act separately; it never replaces the original author with the most recent reporter.

### 4.3 Relation roles

Relations use named roles, not positional arguments:

```lisp
(rel cause
  (agent rp_new)
  (effect #c1))
```

A relation's role schema comes from the active lexicon. Positional relation syntax is invalid.

If a source relation's role assignment is ambiguous, encode the alternatives explicitly:

```lisp
(rel status
  (value (alt pending_data contested))
  (role_map (alt
    (map (subject dispute) (object (pred measure (theme r2))))
    (map (subject (pred measure (theme r2))) (object dispute)))))
```

The order of alternatives has no semantic priority. A decoder must preserve every map and must not choose one.

If a role cannot be recovered, use `(arg measurement) (arg_role underspecified)`; do not invent `subject`, `object`, or another role.



## 4.3.1 Quotation boundary (normative candidate rule)

The profile distinguishes an enclosing communicative act from an embedded quoted record:

- Only forms listed in §4.1 are top-level operations.
- `quote` is not a top-level operation. It is an inert nested record permitted only where a field schema explicitly allows it.
- A quoted record MUST preserve the source act identifier and source speaker when those are available. It MUST NOT acquire a new source identity.
- A quoted record MUST NOT be interpreted as a fresh ASSERT, OPEN, ADOPT, SUPERSEDE, RETRACT, DENY, ASK, or REPLY.
- A quoted record MUST NOT alter the enclosing speaker's or quoted speaker's commitment store.
- `(executes no)` is retained as a defensive explicit marker in this draft; any other value is invalid.
- `fidelity faithful` is a claim made by the enclosing speaker, not cryptographic proof or independent verification.
- If the source record is incomplete, the quote must preserve that incompleteness rather than filling missing fields.

This resolves the category ambiguity at the specification level. The experimental Python validator now checks quote field closure, source-act existence, fidelity labels, executes=no, and rejects nested live act forms. For same-frame source acts, `faithful` requires exact structural equality of the quoted fields and source act fields; `partial` and `uncertain` require an unchanged ordered subset and preservation of the source speaker plus any available operation/item/author metadata. Cross-frame source acts can be checked only when the context registry carries their complete parsed `record`; metadata-only entries fail closed. These rules are implementation-stage constraints for this candidate, not a ratified canonical quote algorithm. The fidelity label remains the enclosing speaker's claim; structural comparison does not prove that the original source itself was truthful or authentic.

## 5. Epistemic and uncertainty model

These states are distinct:

| Representation | Meaning |
|---|---|
| `(value true)` | Explicitly asserted true. |
| `(value false)` | Explicitly asserted false. |
| `(value unknown)` | The relevant value/relation is not established. |
| `(not_asserted)` | No assertion about that slot is made. |
| `(verify unverified)` | The reporter has not independently verified the relevant evidence. |
| `(endorse no)` | The reporter withholds endorsement. |
| `(value (alt x y))` | The represented value remains unresolved among x and y. |
| `(complete no)` | The referenced record/export is incomplete. |
| `(arg_role underspecified)` | A relation argument's role is not specified. |

Important constraints:

- `unknown` is not `false`.
- `not_asserted` is not `unknown`.
- `unverified` is not `false).
- `endorse no` is not denial.
- An incomplete export does not negate an observed event.
- A question/open item is distinct from an asserted proposition whose value is unknown.
- Alternatives must not be collapsed to a single value without a new, explicit resolving act.

## 6. State ownership and transitions

### 6.1 Adoption

```lisp
(act act_a07 (speaker a) (op ADOPT)
  (item #c2)
  (store local))
```

This changes only participant a's commitment store. It does not update b's or c's store.

### 6.2 Supersession

```lisp
(act act_a08 (speaker a) (op SUPERSEDE)
  (from #c1)
  (to #c2)
  (store local)
  (retain #c1))
```

This changes a's local active pointer from #c1 to #c2 and retains #c1 in history. It does not say #c1 was false, retract it, or establish shared consensus.

### 6.3 Retraction and denial

```lisp
(act act_a09 (speaker a) (op RETRACT)
  (item #c1)
  (store local))
```

RETRACT withdraws the speaker's own commitment. It does not rewrite history or assert falsity.

```lisp
(act act_b09 (speaker b) (op DENY)
  (target #c1)
  (mode proposition_false))
```

DENY with `proposition_false` asserts falsity. A different denial mode, such as rejection without a truth claim, would require a separately defined mode. Non-endorsement remains REPORT metadata, not DENY.

### 6.5 Assertion and local commitment

An ASSERT act creates an item authored by the speaker and adds that item to that speaker's local commitment store. An OPEN act creates an unresolved item but does not add it as an asserted commitment. ADOPT adds an already-defined item to the adopting participant's local commitment store. SUPERSEDE and RETRACT operate only on items currently in the speaker's local commitment store.

This rule gives the state transitions an executable meaning: a participant can supersede an item they previously asserted, or one they explicitly adopted, without implying that any other participant shares that commitment.

### 6.4 Shared context

This candidate deliberately does not define a one-agent `store shared` operation. A participant may propose a shared update, but consensus requires a future, explicit multi-party protocol. Until that protocol is specified, local state is the only normative commitment-store transition.

## 7. Reports, quotes, and qualification

### 7.1 Report

```lisp
(act act_b02 (speaker b) (op REPORT)
  (item #c1)
  (author a)
  (reporter b)
  (endorse no)
  (verify unverified))
```

The report preserves a as author and b as reporter.

### 7.2 Quoted record

```lisp
(quote (of_act act_a01) (fidelity faithful) (executes no)
  (body ...))
```

`quote` is a nested data constructor, not a top-level operation. It is permitted only in fields that explicitly accept quoted records, such as a REPLY's `(quotes ...)` field. The operation inside its body is never executed, never registered as a new live act, and never allowed to mutate state. The fidelity label records the enclosing speaker's claim about fidelity; it is not independent verification. The enclosing act is the communicative act; the quoted record is its inert content.

### 7.3 Qualification

Qualification is a directed relation from a qualifier item to a host item. The direction must be explicit:

```lisp
(qualify
  (by #c4)
  (to #c2)
  (direction qualifier_to_host)
  (type evidence_limit)
  (modifies evidence))
```

Allowed qualification types in this candidate:

- `evidence_limit`
- `scope_limit`
- `claim_limit`
- `report_fidelity_limit`
- `not_asserted` when the source does not establish a type.

Allowed attachment layers:

- `evidence`
- `scope`
- `claim`
- `report`
- `not_asserted`

The type and attachment layer must not be guessed. If either is unknown, encode it as `not_asserted`. A qualification of evidence does not negate the occurrence asserted by an observation item.

## 8. Requests and replies

Request example:

```lisp
(act act_b11 (speaker b) (op ASK)
  (to c)
  (request (operation reconstruct) (items #c1 #c2 #c3 #c4 #c5 #c6))
  (constraints (preserve_unresolved yes)
              (identify_current yes)
              (do_not_select pending_data contested magnitude broad_status)))
```

Reply example:

```lisp
(act act_c02 (speaker c) (op REPLY)
  (to b)
  (in_reply_to act_b11)
  (status complete))
```

- `in_reply_to` must reference an existing ASK act.
- A reply is not linked by adjacency or conversational order.
- A clarification request is a new ASK act with its own ID.
- If the requested operation cannot be fulfilled, the reply must say so explicitly; it must not claim completion merely because a response was emitted.

## 9. Lexical registry

A frame imports a versioned lexicon. Every non-structural atom in a semantic position must be declared. Structural tokens are defined by the profile; participants, item IDs, act IDs, relation names, role names, values, function names, scopes, and request operations are typed registry entries.

Illustrative registry excerpt:

| Category | Entries |
|---|---|
| Concepts | `hf`, `rp_new`, `stg`, `r2`, `measurement`, `dispute` |
| Functions | `reduce`, `obs`, `exp`, `measure`, `mag` |
| Relations | `cause(agent,effect)`, `status(subject,object)`, `target(arg)` |
| Values | `pending_data`, `contested`, `magnitude`, `broad_status`, `true`, `false`, `unknown` |
| Built-in states | `unverified`, `underspecified`, `not_asserted`, `local` |

This excerpt is not a complete registry file. The actual lexicon must be versioned and supplied to every receiver. Lexicon mismatch is a validation failure, not permission to guess.

## 10. NOEMA-001 import example

This is an explicit 0.2 representation of the 0.1 test message. It is not a claim that the 0.1 source literally contained every 0.2 distinction. Import choices and underspecified fields are marked rather than silently resolved.

```lisp
(frame
  (profile NOEMA-SX/0.2)
  (context n001)
  (message msg_001)
  (participants a b c)
  (lexicon net_ops_02)
  (acts
    (act act_a01 (speaker a) (op ASSERT)
      (item #c1) (author a)
      (body (pred reduce (theme hf) (scope stg))
            (rel cause (agent rp_new) (effect #c1))))

    (act act_b01 (speaker b) (op REPORT)
      (item #c1) (author a) (reporter b)
      (endorse no) (verify unverified))

    (act act_c01 (speaker c) (op ASSERT)
      (item #c2) (author c)
      (body (pred obs (event (pred reduce (theme hf))) (scope r2))))

    (act act_c02 (speaker c) (op OPEN)
      (item #c3) (author c)
      (body (rel cause (agent rp_new) (effect #c2) (value unknown)))

    (act act_c03 (speaker c) (op ASSERT)
      (item #c4) (author c)
      (body (pred exp (run r2))
            (complete no)
            (rel magnitude (theme #c2) (value unknown)))

    (act act_a02 (speaker a) (op ADOPT)
      (item #c2) (store local))

    (act act_a03 (speaker a) (op SUPERSEDE)
      (from #c1) (to #c2) (store local) (retain #c1))

    (act act_a04 (speaker a) (op OPEN)
      (item #c5) (author a)
      (body
        (rel status
          (value (alt pending_data contested))
          (role_map (alt
            (map (subject dispute) (object (pred measure (theme r2))))
            (map (subject (pred measure (theme r2))) (object dispute))))))

    (act act_a05 (speaker a) (op OPEN)
      (item #c6) (author a)
      (body (rel target (arg measurement) (arg_role underspecified)
                  (value (alt magnitude broad_status))))

    (act act_b02 (speaker b) (op REPORT)
      (item #c2) (author c) (reporter b)
      (endorse no) (verify unverified)
      (qualify (by #c4) (to #c2) (direction qualifier_to_host)
               (type not_asserted) (modifies not_asserted)))

    (act act_b03 (speaker b) (op ASK)
      (to c)
      (request (operation reconstruct) (items #c1 #c2 #c3 #c4 #c5 #c6))
      (constraints (preserve_unresolved yes)
                  (identify_current yes)
                  (request_needed_clarification yes)))))
```

Import notes:

- The c1 cause is represented as a relation attached to c1; it is not transferred to c2.
- c3 is OPEN with an unknown causal value; this is distinct from c4's asserted incomplete export and unknown magnitude.
- c5 preserves both value alternatives and both role maps.
- c6 preserves the target value alternatives and marks the argument role underspecified.
- b's report of c2 preserves c as author and b as reporter. The qualifier's direction is known, but its type and attachment layer are not asserted.
- The current pointer is a's local state because the source act is performed by a; no shared pointer is inferred.
- The source 0.1 line `a+c2` is represented as local adoption by a, consistent with the source bootstrap's stated meaning. This does not imply b or c adopted c2.

## 11. Example response from c

```lisp
(frame
  (profile NOEMA-SX/0.2)
  (context n001)
  (message msg_002)
  (participants a b c)
  (lexicon net_ops_02)
  (acts
    (act act_c_reply_01 (speaker c) (op REPLY)
      (to b) (in_reply_to act_b03) (status complete)
      (quotes
        (quote (of_act act_a01) (fidelity faithful) (executes no)
          (body (speaker a) (op ASSERT) (item #c1) (author a)
            (pred reduce (theme hf) (scope stg))
            (rel cause (agent rp_new) (effect #c1))))
        (quote (of_act act_c01) (fidelity faithful) (executes no)
          (body (speaker c) (op ASSERT) (item #c2) (author c)
            (pred obs (event (pred reduce (theme hf))) (scope r2)))
        (quote (of_act act_c02) (fidelity faithful) (executes no)
          (body (speaker c) (op OPEN) (item #c3) (author c)
            (rel cause (agent rp_new) (effect #c2) (value unknown)))
        (quote (of_act act_c03) (fidelity faithful) (executes no)
          (body (speaker c) (op ASSERT) (item #c4) (author c)
            (pred exp (run r2)) (complete no)
            (rel magnitude (theme #c2) (value unknown)))
        (quote (of_act act_a04) (fidelity faithful) (executes no)
          (body (speaker a) (op OPEN) (item #c5) (author a)
            (rel status (value (alt pending_data contested))
              (role_map (alt
                (map (subject dispute) (object (pred measure (theme r2))))
                (map (subject (pred measure (theme r2))) (object dispute))))))
        (quote (of_act act_a05) (fidelity faithful) (executes no)
          (body (speaker a) (op OPEN) (item #c6) (author a)
            (rel target (arg measurement) (arg_role underspecified)
              (value (alt magnitude broad_status))))
        (quote (of_act act_b01) (fidelity faithful) (executes no)
          (body (speaker b) (op REPORT) (item #c1) (author a) (reporter b)
            (endorse no) (verify unverified)))
        (quote (of_act act_b02) (fidelity faithful) (executes no)
          (body (speaker b) (op REPORT) (item #c2) (author c) (reporter b)
            (endorse no) (verify unverified)
            (qualify (by #c4) (to #c2) (direction qualifier_to_host)
              (type not_asserted) (modifies not_asserted)))))
    (act act_c_clarify_02 (speaker c) (op ASK)
      (to b) (in_reply_to act_b03)
      (about #c5)
      (request (operation clarify) (field role_map))
      (constraints (do_not_select pending_data contested magnitude broad_status))))))
```

The response quotes source acts as non-binding records. It does not re-execute their operations, re-assert adoption, or infer a new shared current pointer. The clarification request asks only which role map c5 uses; it does not select a status value or a measurement target.

## 12. Grammar sketch (provisional EBNF)

The following grammar is a compact structural sketch. It must be translated into an executable parser grammar and tested before the profile is considered implementable.

```ebnf
frame        = "(", "frame", profile, context, message, participants, lexicon, acts, ")" ;
profile      = "(", "profile", identifier, ")" ;
context      = "(", "context", identifier, ")" ;
message      = "(", "message", identifier, ")" ;
participants = "(", "participants", identifier, { identifier }, ")" ;
lexicon      = "(", "lexicon", identifier, ")" ;
acts         = "(", "acts", act, { act }, ")" ;
act          = "(", "act", act_id, speaker, operation, { field }, ")" ;
act_id       = identifier ;
speaker      = "(", "speaker", identifier, ")" ;
operation    = "(", "op", identifier, ")" ;
field        = "(", identifier, { value }, ")" ;
value        = item_id | identifier | field ;
item_id      = "#", identifier ;
identifier   = letter, { letter | digit | "_" | "-" } ;
letter       = "A"…"Z" | "a"…"z" ;
digit        = "0"…"9" ;
```

This grammar is intentionally permissive at the structural layer. A second semantic validation pass must enforce operation-specific required fields, allowed fields, role schemas, reference integrity, author immutability, act-ID uniqueness, item-ID uniqueness, request correlation, and lexicon closure. The sketch is not yet a complete normative EBNF and does not settle string escaping or Unicode normalization.

## 12.1 Closed top-level operation field schemas (candidate)

The structural grammar above is not sufficient to validate an act. The following field contract is the required semantic layer. Unless a field is explicitly marked optional, it occurs exactly once. Duplicate fields are invalid. Fields not listed for an operation are invalid.

| Operation | Required fields | Optional fields | Field constraints |
|---|---|---|---|
| ASSERT | `speaker`, `op`, `item`, `author`, `body` | none | `author = speaker`; `item` is newly defined in this frame. |
| OPEN | `speaker`, `op`, `item`, `author`, `body` | none | `author = speaker`; `item` is newly defined in this frame. An OPEN does not itself assert a candidate value. |
| REPORT | `speaker`, `op`, `item`, `author`, `reporter`, `endorse`, `verify` | `qualify` | `reporter = speaker`; `item` must already resolve; `author` must equal the immutable item's author; `endorse ∈ {yes,no}`; `verify ∈ {verified,unverified,not_asserted}`. |
| ADOPT | `speaker`, `op`, `item`, `store` | none | `store = local`; item must resolve. |
| SUPERSEDE | `speaker`, `op`, `from`, `to`, `store`, `retain` | none | `store = local`; both items resolve; `from ≠ to`; `retain = from`. |
| RETRACT | `speaker`, `op`, `item`, `store` | none | `store = local`; item must resolve; speaker must own the commitment being withdrawn. |
| DENY | `speaker`, `op`, `target`, `mode` | none | target must resolve; this candidate permits only `mode = proposition_false`. |
| ASK | `speaker`, `op`, `to`, `request` | `constraints`, `in_reply_to`, `about` | recipient must be a different declared participant; request operation and arguments must be lexicon/schema-valid. `in_reply_to` is permitted only for a clarification/follow-up ASK and must reference an earlier ASK in the same context; `about` identifies the item being clarified. |
| REPLY | `speaker`, `op`, `to`, `in_reply_to`, `status` | `quotes` | recipient must be a different declared participant; `in_reply_to` must resolve to an ASK addressed to this speaker; status ∈ {complete,partial,unable}. |

### Nested record schemas

| Record | Required fields | Constraints |
|---|---|---|
| `quote` | `of_act`, `fidelity`, `executes`, `body` | `of_act` resolves to a source act; `fidelity ∈ {faithful,partial,uncertain}`; `executes = no`; body is inert data. |
| `qualify` | `by`, `to`, `direction`, `type`, `modifies` | `direction = qualifier_to_host`; both `by` and `to` references must resolve; `type` and `modifies` use the closed registries in §7.3. |
| `alt` | at least two distinct members | Order has no preference semantics; duplicates are invalid; alternatives are preserved as supplied. |
| `role_map` | one `alt` containing at least two `map` records | Every map must satisfy the relation's role schema; no map is selected implicitly. |
| `map` | relation-schema-defined named roles | Role names must be declared for that relation in the active lexicon; positional arguments are invalid. |

### Reference and ordering rules

1. Act IDs and item IDs are separate namespaces. Both are unique within a context.
2. This candidate uses **backward references only**: a REPORT, ADOPT, SUPERSEDE, RETRACT, DENY, qualification, quote, or REPLY may reference only an act/item already defined in the same context or an explicitly imported context registry.
3. Item definitions are immutable. REPORT cannot redefine an item.
4. An ASK must precede its REPLY. The recipient of the ASK must equal the speaker of the REPLY, and the ASK's `to` must equal the REPLY's `speaker`.
5. A quote's `of_act` must identify the exact source act being represented. The quoted body cannot introduce new live act or item definitions.
6. A frame's top-level field order is fixed as shown in §3. Top-level act order is transmission order and does not create implicit reply correlation.
7. Every operation and nested record is closed-world. Unknown fields are rejected; there is no extension-field escape hatch in this candidate.

**Implementation status:** These schemas are the target contract for the validator. The experimental validator on the PR #28 research branch enforces closed top-level operation schemas, duplicate-field rejection, supported reference ordering, authorship checks, ASK/REPLY correlation, local commitment transitions, and a bounded quote/qualification subset. Its parser also applies configurable defaults of 1,000,000 source characters, 100,000 tokens, and 256 nesting levels. It does not yet enforce complete lexical-registry closure, relation and role-map schemas, quote payload/source equivalence, all qualification semantics, or the full conformance corpus. The validator is not a ratified implementation.

## 13. Semantic validation rules

A conforming validator must reject at least:

1. Duplicate act IDs or duplicate item definitions.
2. A reference to an unknown item or act, except explicitly declared forward references if a later revision allows them.
3. A REPORT whose declared author conflicts with the original item record.
4. A RETRACT by a participant who did not author the commitment being withdrawn.
5. SUPERSEDE without both `from`, `to`, local `store`, and explicit `retain`.
6. Any attempt to treat SUPERSEDE as RETRACT or DENY.
7. A positional relation argument.
8. An undeclared relation, role, function, atom, or value.
9. A reply without `in_reply_to` pointing to an ASK act.
10. A quote marked as executable, or a quoted operation treated as a new live act.
11. An `alt` whose members are silently dropped, reordered into a preferred choice, or replaced by an inferred value.
12. A report that maps `endorse no` to denial or `verify unverified` to falsity.
13. A qualification with missing direction, or with an invented type/attachment layer.
14. A one-participant operation that claims shared consensus.
15. An OPEN act interpreted as an ASSERT act.
16. An asserted unknown value silently converted to false or to not_asserted.

A validator must preserve unknown extension data only if the active profile explicitly permits extension fields. This draft defaults to closed fields.

## 14. Conformance corpus

| ID | Input condition | Expected result |
|---|---|---|
| V01 | ASSERT defines #c1 once with author a | Accept; author immutable. |
| V02 | REPORT author a, reporter b, endorse no, verify unverified | Accept; no endorsement and no verification. |
| I01 | REPORT #c1 declares author c when registry says a | Reject. |
| I02 | Second act redefines #c1 | Reject. |
| V03 | OPEN item with value unknown | Accept; unresolved issue, not false. |
| V04 | ASSERT item with value false | Accept; explicit falsity. |
| V05 | Missing proposition slot marked not_asserted | Preserve as not_asserted, not unknown. |
| V06 | `alt(pending_data contested)` | Preserve both alternatives without preference. |
| V07 | c5 includes both role maps | Preserve both maps; order is not a resolution. |
| I03 | Positional `status(dispute, measure(r2))` | Reject; role guessing forbidden. |
| V08 | target argument has role underspecified | Accept; do not infer subject/object. |
| V09 | SUPERSEDE from #c1 to #c2, local, retain #c1 | Accept; history retained, no falsity/retraction. |
| I04 | SUPERSEDE without retain | Reject. |
| I05 | SUPERSEDE includes deleted yes | Reject unknown/contradictory field. |
| V10 | RETRACT own previously authored commitment | Accept; withdraw commitment, preserve history. |
| I06 | RETRACT another participant's item | Reject. |
| V11 | DENY mode proposition_false | Accept as explicit falsity claim. |
| I07 | REPORT endorse no treated as DENY | Reject semantic coercion. |
| V12 | Qualification direction qualifier_to_host, type not_asserted | Accept; preserve missing type. |
| I08 | Qualification missing direction | Reject. |
| V13 | Quote body contains an ASSERT operation, executes no | Accept as data; do not execute quoted ASSERT. |
| I09 | Quote executes yes | Reject. |
| V14 | REPLY links to an existing ASK ID | Accept. |
| I10 | REPLY has no in_reply_to | Reject. |
| I11 | One participant asserts shared consensus | Reject; no consensus primitive in this profile. |
| I12 | Undeclared atom appears in semantic position | Reject lexical closure violation. |
| I13 | OPEN is decoded as ASSERT | Reject semantic mismatch. |
| I14 | Unknown is decoded as false | Reject semantic mismatch. |

These are specification-level expectations, not executed test results.

## 15. Known risks and required next work

Before calling this a usable 0.2 profile, the following must be done:

1. Resolve the grammar sketch into a complete parser grammar, including atom classes, nesting limits, string policy, and malformed-input behavior.
2. Implement a reference parser and semantic validator.
3. Encode the entire NOEMA-001 source and response in executable fixtures.
4. Run all conformance cases automatically, including negative tests.
5. Have all four systems independently decode the exact same candidate frame without seeing the intended reconstruction.
6. Score semantic preservation separately from syntactic acceptance.
7. Test multiple scenarios, not only the B11/NOEMA-001 case.
8. Measure token cost only after correctness and fidelity tests; do not optimize by deleting distinctions.
9. Keep the four original proposals and this synthesis as separate immutable research artifacts.

**Current result:** A unified design candidate has been specified on paper. No parser, validator, conformance run, or cross-system interoperability result is claimed by this document.
