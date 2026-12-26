# NOEMA-PARTICIPANT-REGISTRY-LIFECYCLE/0.1 — Design contract

**Status:** experimental design and partial implementation; not ratified. The initial single-root hash-chain verifier and core participant/key transitions exist in tools/noema_sx02_registry.py. This document extends NOEMA-PARTICIPANT-AUTH/0.1 without changing its 0.1 contract.

## 1. Problem

The current authentication module accepts a context-scoped participant registry and authorization policy as trusted external inputs. It verifies event signatures against the supplied snapshot, but does not establish how that snapshot was created, how it changes, or which key was valid when an event was authored.

A mutable JSON object is not a registry lifecycle. This proposal defines the minimum evidence needed to derive and verify registry state over time.

## 2. Trust model: explicit roots, not an implied central service

A registry history MUST be verified from one or more trust anchors supplied independently of the history being verified. A trust anchor may be a single authority public key, a threshold set, or a participant-governed authority set whose changes are authorized by the prior trust policy.

The first implementation MUST support a single externally pinned Ed25519 root as the smallest auditable baseline. The root is a trust assumption, not a claim of decentralization. The format MUST leave room for multiple roots and threshold policy without pretending that threshold governance is already implemented.

No network server, vendor, or global identity provider is required by the data model. Distribution and out-of-band pinning of trust anchors remain deployment responsibilities.

## 3. Append-only lifecycle history

A registry history MUST identify its schema/version, context, trust-anchor identifier and algorithm, and ordered lifecycle events. Every event after genesis MUST carry a stable unique ID, monotonically increasing sequence, predecessor digest, event kind, participant ID where applicable, typed payload, and signature from an authority authorized by the preceding state.

The digest MUST cover the complete event except its signature envelope. Context and schema/domain identifiers MUST be cryptographically bound. Events are never edited or deleted. Competing valid histories from the same predecessor MUST be reported as a fork until an explicit governance rule resolves them.

## 4. Initial event vocabulary

- participant.register: create a participant identity in this context and bind its initial key;
- key.add: add an additional active key to an existing participant;
- key.rotate: authorize a replacement key and prove possession of the new private key;
- key.revoke: revoke a key prospectively;
- participant.deactivate: suspend context membership;
- participant.reactivate: restore membership through an authorized lifecycle event.

Unknown event kinds MUST fail closed. Participant IDs are context-scoped membership identifiers; reuse in another context does not imply shared membership or permissions.

## 5. Key rotation and recovery

A normal rotation SHOULD require both authorization by an active key already bound to the participant and proof of possession by the proposed new key.

If the old key is unavailable or compromised, recovery MUST use an explicitly configured recovery authority/policy. The implementation MUST NOT silently accept a self-asserted replacement key.

Adding a key does not erase prior keys or signatures. Revocation is append-only and does not rewrite history.

## 6. Historical validity semantics

The derived registry snapshot at lifecycle sequence N is the only registry state applicable to events evaluated against that snapshot.

The first implementation SHOULD use explicit lifecycle references rather than wall-clock timestamps: an authenticated NOEMA event declares the registry-history digest and sequence it was evaluated under; the verifier reconstructs that exact snapshot and checks the event signature and membership/key status against it.

An event signed by a key revoked later remains historically verifiable under an earlier snapshot, unless a separately authorized compromise/recovery event explicitly marks an earlier interval suspect. Events claiming a registry state after their signing key was revoked MUST fail.

This avoids allowing current-state revocation to erase valid historical evidence while keeping compromise handling explicit.

## 7. Authorization policy lifecycle

Participant identity and action authorization remain separate. Registry lifecycle establishes membership and keys; a separately versioned policy establishes proposer/acceptor permissions and required rosters.

Policy changes MUST be append-only, authenticated, context-scoped, and version-addressable. Pending resolutions MUST identify which policy version governs proposal eligibility and acceptance. The initial implementation may require one policy version to govern the complete resolution; it MUST NOT silently combine roster fragments from different versions.

## 8. Portability and context boundaries

A participant may present the same public-key-backed identity in multiple contexts, but each context independently controls membership, key status, permissions, recovery authorities, and policy version.

There is no global participant directory and no automatic propagation of revocation between contexts in this version. Cross-context identity proofs may establish key control, not automatic membership.

## 9. Required tests before implementation is considered verified

- valid genesis under a pinned root;
- altered genesis or wrong root rejected;
- valid registration and key addition;
- key rotation requires old-key authorization and new-key proof;
- recovery requires configured authority;
- revoked key cannot sign events under later snapshots;
- prior signatures remain verifiable under the referenced historical snapshot;
- participant deactivation/reactivation is append-only;
- duplicate event IDs, broken predecessor links, sequence gaps, and hash mismatches fail;
- competing histories from one predecessor are reported as forks;
- cross-context replay fails;
- unknown event kinds and malformed payload types fail closed;
- policy-version changes cannot silently change the roster of a pending resolution;
- registry snapshots and signing vectors reproduce identically across implementations.

## 10. Explicit non-goals

This design does not provide consensus, global identity, automatic trust-anchor discovery, key custody, hardware security, universal revocation propagation, semantic truth, or commitment reconciliation. It does not claim that a single pinned authority is decentralized.

## 11. Implementation sequence

1. Implement canonical lifecycle event encoding and hash-chain verification against a caller-pinned root.
2. Implement registration, key-add, rotation, revocation, deactivation, and reactivation transitions.
3. Derive immutable historical snapshots by sequence/digest.
4. Bind authenticated NOEMA events to an explicit registry snapshot.
5. Add cross-language test vectors and adversarial tests.
6. Only then consider multi-authority governance and threshold authorization.

## 12. Current implementation boundary

The current verifier accepts a caller-pinned raw Ed25519 authority public key and key ID. It verifies an append-only, contiguous sequence whose events are signed by that authority and linked by a predecessor digest. It derives snapshots for sequence 0 through the latest event.

Implemented transitions:
- participant registration with new-key proof of possession;
- key addition with new-key proof of possession;
- key rotation requiring both old-key authorization and new-key proof of possession;
- prospective key revocation;
- participant deactivation and reactivation.

The current test suite covers these transitions, historical snapshot preservation, wrong trust roots, payload tampering, broken predecessor links, cross-context replay, sequence gaps, and malformed event/key identifiers. The full NOEMA-SX/0.2 CI suite passed 127 tests on Python 3.12 at commit bed19c141a30578f7e99520cc07dbea80d3bba71.

Not yet implemented: authority-root rotation, threshold/multi-authority governance, automatic comparison/detection of competing valid history branches, and policy-history lifecycle. The new lifecycle-bound authentication API requires each signed NOEMA event to carry an exact registry sequence/hash reference and policy version; it reconstructs that snapshot before verifying the event. The older snapshot-input API remains available for compatibility. These remaining gaps are explicit and are not implied capabilities.


## 13. Historical event binding implementation

The authentication module now exposes verify_authenticated_history_with_lifecycle and merge_authenticated_histories_with_lifecycle. Each event must sign:
- registry_ref.sequence: the exact lifecycle snapshot sequence;
- registry_ref.hash: the corresponding predecessor-chain digest;
- policy_version: the trusted context policy version used for authorization.

The verifier derives the registry history from the externally pinned authority key, checks the referenced sequence/hash pair, then verifies the event against that exact snapshot. It rejects missing references, unknown sequences, mismatched hashes, and policy-version mismatches. This makes revocation prospective by default: a signature remains verifiable against a pre-revocation snapshot, while the revoked key fails against a later snapshot.

Seven dedicated tests cover valid binding, wrong hash, unknown sequence, pre-revocation historical verification, post-revocation rejection, policy-version mismatch, and missing registry reference. The complete CI suite passed 134 tests on Python 3.12 at commit b5d0a004453ed59c72573ad55d44532370240d73.
