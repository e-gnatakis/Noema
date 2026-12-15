# NOEMA Participant Registry Governance 0.1

**Status:** experimental implementation; not ratified.

This extension adds threshold-authorized governance to the append-only participant registry lifecycle. It does not silently replace the single-root NOEMA-PARTICIPANT-REGISTRY-HISTORY/0.1 verifier. It is a separate profile with an explicit external genesis trust configuration.

## 1. Goals

- Avoid permanent dependence on one operational authority key.
- Permit normal authority-set rotation under the currently active threshold.
- Permit emergency recovery through a separately pinned recovery threshold.
- Preserve historical authority sets and registry snapshots.
- Detect two independently valid histories that diverge from the same genesis.
- Never choose a fork winner automatically.

## 2. External genesis trust configuration

The caller supplies, out-of-band:

- authorities: initial list of {key_id, public_key} Ed25519 keys;
- threshold: number of distinct valid signatures required for normal events;
- recovery_authorities: separate initial recovery key set;
- recovery_threshold: number of distinct valid recovery signatures required for emergency recovery.

The genesis configuration is not read from the history being verified. The caller must obtain and authenticate it through an independent trust-distribution process. This implementation does not solve trust bootstrap or secure distribution.

## 3. History envelope

Schema: NOEMA-PARTICIPANT-REGISTRY-GOVERNANCE/0.1.

The history contains a context and an ordered events array. Every event has:
- unique event_id;
- contiguous integer seq, starting at 1;
- previous_hash, equal to the prior event digest (the first event uses 64 zeroes);
- kind;
- payload;
- auth.signatures, a list of {key_id, signature} entries.

Each event is signed over its complete content excluding auth, using the existing domain-separated NOEMA participant-auth signing profile and the history context. Signature entries must identify distinct trusted keys. The threshold is evaluated against the authority set active immediately before the event.

## 4. Governance transitions

### authority.rotate

Requires the currently active normal authority threshold. Its payload replaces the normal authority set and threshold. The new set governs subsequent events, not the event authorizing its own installation.

### authority.recover

Requires the separately pinned recovery threshold. Its payload replaces both the normal authority set/threshold and the recovery authority set/threshold. Recovery is an explicit trust-root recovery procedure, not a bypass: the recovery keys must remain independently protected and distributed.

### Participant lifecycle events

The existing participant registration, key addition/rotation/revocation, and membership activation events can be carried in this history. They require the currently active normal authority threshold and are applied using the existing lifecycle transition rules.

## 5. Historical snapshots

The verifier derives a snapshot after every event. Each snapshot contains:
- participant registry state;
- active normal authority set and threshold;
- active recovery authority set and threshold;
- sequence-addressable event-chain hash.

Old snapshots are retained. Authority rotation changes the authority set for later events; it does not rewrite which authorities authorized earlier events.

## 6. Fork analysis

compare_governance_histories(left, right, context, genesis) independently verifies both histories under the same external genesis configuration. It compares their event digests and reports:
- same_history;
- left_is_prefix;
- right_is_prefix;
- divergent_valid_forks.

For divergent valid forks, it reports the common prefix and both heads. automatic_winner is always null. A fork report does not establish which branch is socially, legally, or semantically authoritative. Participants or an independently defined governance process must resolve that question.

## 7. Implemented tests

The experimental test suite exercises:
- genesis trust configuration;
- threshold authorization of authority rotation;
- new authority keys governing subsequent events;
- insufficient threshold rejection;
- separate emergency recovery threshold;
- unknown signer rejection;
- duplicate signer rejection;
- rejection of normal-authority signatures as recovery authorization;
- tampered payload rejection;
- two valid divergent branches detected without automatic winner.

## 8. Security and remaining limitations

- The genesis and recovery trust configurations remain external trust anchors.
- If the normal threshold is compromised, an attacker may authorize a malicious rotation. Recovery is only safe if the recovery threshold is independently protected.
- If both normal and recovery thresholds are compromised, this profile cannot restore trust.
- No hardware-backed key custody, distributed trust-anchor discovery, consensus, gossip protocol, fork-choice protocol, or automatic conflict resolution is implemented.
- No proof is provided that a caller has received the globally latest history. A valid but stale prefix can still verify; applications need an independent freshness/checkpoint mechanism.
- The profile uses the current restricted canonical JSON signing subset. Cross-language test vectors and independent implementation interoperability remain open.
- Policy-history versioning and pending-decision semantics remain separate work.
- This is not a production-ready decentralized identity system and is not a ratified NOEMA standard.
