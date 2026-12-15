# NOEMA-PARTICIPANT-AUTH/0.1 — Authenticated participant identity and authorization

**Status:** design contract; experimental and not ratified. No cryptographic verifier is implemented by this document.

## 1. Purpose

The conflict-resolution candidate currently treats `actor` as an asserted string and accepts `required_participants` from the proposal itself. This contract specifies the trust boundary needed before those fields can be used as evidence of participant-authored agreement.

Authentication, authorization, and semantic truth are separate:
- authentication establishes that a signature verifies under a registered public key;
- authorization establishes that the authenticated participant is permitted to perform the action in this context;
- neither establishes that the signed claim is true, complete, or wise.

## 2. Identity registry

A verifier MUST receive a trusted participant registry from outside the event history being evaluated. An event or its proposer MUST NOT be able to introduce or replace the registry used to validate that same event.

The registry is scoped to a context and has:
- an explicit schema/version and context identifier;
- a monotonically increasing registry version;
- participant IDs mapped to one or more key records;
- key IDs, public-key material, algorithm identifiers, validity state, and optional validity bounds;
- explicit participant membership state;
- explicit permissions for proposing and accepting conflict resolutions.

Unknown participants, unknown keys, revoked keys, inactive members, unsupported algorithms, and missing registry data MUST fail closed.

A key rotation MUST preserve historical verification information or provide a separately authenticated revocation/rotation record. A current key MUST NOT silently rewrite the identity of an earlier event.

## 3. Signature envelope

The authenticated event profile MUST bind at least:
- protocol and signature-profile version;
- context ID;
- event ID;
- event kind;
- item ID;
- actor ID;
- source-act ID;
- parent event IDs;
- the complete event payload;
- key ID and algorithm identifier.

The signature MUST cover all event fields whose alteration could change meaning, causal placement, identity, or authorization. The signature field itself is excluded from the signed bytes.

The implementation MUST define an interoperable deterministic signing representation. It MUST NOT rely on incidental dictionary insertion order, whitespace, platform defaults, or an unspecified JSON serializer. Until a canonical representation is selected and implemented, no implementation may claim cross-language signature interoperability.

Signatures are detached evidence attached to immutable event records. Editing any covered field invalidates the signature.

## 4. Cryptographic requirements

The initial implementation target is Ed25519 with a maintained, audited cryptographic library. The protocol MUST identify the exact algorithm and public-key encoding. It MUST reject malformed key and signature lengths and malformed encodings.

A test-only fake verifier is not cryptographic evidence and MUST NOT be presented as production authentication. A home-grown signature algorithm is prohibited.

The private key MUST remain outside the repository and outside public event histories. The verifier needs only public keys.

## 5. Trusted authorization policy

The required participant set MUST be supplied by a trusted, context-scoped authorization policy independent of the proposal event. It may be a fixed roster or a policy-derived set, but the policy source and version MUST be explicit.

A proposal's `required_participants` field, if retained for audit/readability, is only a claim. It MUST exactly match the policy-derived set; it MUST NOT define that set.

The policy MUST define:
- who may propose a resolution;
- who must accept it;
- whether the proposer must also accept;
- whether membership/permissions are evaluated at proposal time, acceptance time, or both;
- how policy changes affect pending proposals.

No default quorum or roster-completeness assumption is implied by this contract.

## 6. Proposal and acceptance verification

A `resolve` event is eligible for evaluation only if:
1. its event signature verifies;
2. the signing key belongs to the event's `actor`;
3. the actor is active and authorized to propose under the trusted policy;
4. its declared required participants match the independently derived set;
5. the existing conflict-resolution structural and causal checks pass.

An `accept_resolution` event is eligible only if:
1. its event signature verifies;
2. the signing key belongs to its `actor`;
3. the actor is in the trusted required-participant set and is authorized to accept;
4. it references the exact proposal and decision;
5. its causal ancestry checks pass.

Only eligible acceptance events count toward agreement. Invalid or unverifiable events MUST be rejected or explicitly reported as invalid; they MUST NOT be silently ignored while reporting unanimous acceptance.

## 7. Replay, scope, and history

A signature is bound to the context and event ID, preventing a valid event from being transplanted into another context or substituted for a different event. Exact replay of the same immutable event ID and payload may be deduplicated under the existing event-DAG rules. Same-ID/different-payload records remain fatal collisions.

The verifier MUST distinguish:
- invalid signature;
- unknown identity or key;
- revoked/inactive identity or key;
- unauthorized action;
- policy mismatch;
- valid authenticated event.

Original signed events remain immutable. Key revocation does not erase historical events; policy MUST state whether a revoked key invalidates only future events or also affects historical acceptance.

## 8. Trust model and non-goals

Even fully authenticated unanimous acceptance proves only that the required registered participants signed the specified decision under the applicable policy. It does not prove:
- that the roster includes every relevant participant;
- that the selected event is factually correct;
- that the participant's key was not compromised;
- that participants reasoned independently;
- distributed consensus, liveness, or resistance to coercion;
- automatic item-state projection or commitment reconciliation.

Those properties require separate models and evidence.

## 9. Required adversarial tests before implementation can be called verified

- missing registry and missing policy fail closed;
- unknown participant and unknown key;
- signature missing, malformed, or invalid;
- actor substitution and key-to-actor mismatch;
- mutation of every signed field, including context, item, parents, payload, and event ID;
- revoked key and inactive membership;
- unauthorized proposer and unauthorized acceptor;
- proposer-supplied roster omission/addition/reordering mismatch;
- acceptance from a participant outside the trusted roster;
- cross-context replay and event-ID substitution;
- key rotation and historical verification;
- exact replay versus same-ID/different-payload collision;
- pending proposal under a changed policy;
- invalid acceptance cannot contribute to an accepted status.

## 10. Implementation gate

This contract is not implemented by adding signature-shaped fields or a mock verifier. Before claiming authenticated resolution, the repository must contain:
- a selected interoperable signing-byte representation;
- a maintained Ed25519 implementation;
- a trusted registry and policy input boundary;
- production verification code;
- adversarial tests above;
- documented key lifecycle and historical-verification semantics.

Until then, NOEMA-CONFLICT-RESOLUTION/0.1 remains an assertion-based experimental mechanism.
