# NOEMA Governance Checkpoints 0.1

**Status:** experimental implementation; not ratified.

## 1. Purpose

This profile adds an externally witnessed freshness anchor to a threshold-governed participant-registry history. It addresses one narrow failure mode: a history can be internally valid while being an old prefix or a different valid branch from the one a caller is expected to accept.

A checkpoint pins the exact governance history head by context, sequence, and hash. Verification requires an exact match; a valid prefix, an uncheckpointed extension, and a divergent head are all rejected.

## 2. Independent trust input

The caller supplies a checkpoint witness configuration out-of-band:

- authorities: a non-empty list of Ed25519 key_id/public_key entries;
- threshold: the number of distinct valid witness signatures required.

This witness set is not derived from the participant-registry governance history. Its secure distribution and independence from the governance authorities are operational trust assumptions, not properties established by this module.

## 3. Checkpoint envelope

Schema: NOEMA-GOVERNANCE-CHECKPOINT/0.1.

Fields:
- schema;
- context;
- sequence, a non-negative integer;
- head_hash, the 64-character lowercase hexadecimal governance snapshot hash;
- auth.signatures, distinct key_id/signature Ed25519 entries.

Witnesses sign the complete checkpoint body excluding auth, using the domain-separated NOEMA participant-auth signing profile.

## 4. Verification

verify_governance_history_checkpoint(history, context, genesis, checkpoint, witness_trust):

1. Fully verifies the supplied governance history against its external genesis configuration.
2. Verifies the checkpoint schema, context, sequence, hash format, witness identities, signatures, and threshold.
3. Requires the checkpoint sequence to equal the derived history's latest sequence.
4. Requires the checkpoint hash to equal the derived history head hash.

The exact-head rule means:
- a history ending before the trusted checkpoint is rejected as stale or incomplete;
- a checkpoint older than the supplied history is rejected as stale;
- a same-sequence divergent branch is rejected by hash mismatch.

The result reports history_verified and exact_head_pinned only after all checks pass.

## 5. Executed tests

Tests cover:
- valid genesis checkpoint;
- rejection of stale/incomplete history prefixes;
- rejection of stale checkpoints against newer histories;
- rejection of divergent heads at the same sequence;
- context mismatch;
- checkpoint payload tampering;
- insufficient witness threshold;
- unknown witnesses;
- duplicate witness IDs;
- malformed sequence types.

## 6. Limitations

- This is an experimental profile, not a ratified NOEMA standard.
- The checkpoint witness set and threshold are external trust anchors. This module cannot prove that the configured witnesses are independent, honest, or correctly distributed.
- The caller must obtain and supply the latest trusted checkpoint. A stale checkpoint can still be replayed if the caller's trust-distribution process fails to advance or pin the expected checkpoint.
- Checkpoints do not establish a social or semantic fork winner; they only attest that a configured witness threshold signed one exact history head.
- Checkpoint publication, witness rotation, revocation, transparency logs, gossip, checkpoint consistency proofs, and witness equivocation detection are not implemented.
- This profile pins the governance history head only. It does not automatically checkpoint participant event histories, policy histories, or cross-context state.
- The implementation does not prove that the governance history is globally complete or that no other valid fork exists.
- Passing tests establish only the bounded properties exercised by those tests.
