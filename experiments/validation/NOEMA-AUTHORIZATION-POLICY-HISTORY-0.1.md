# NOEMA Authorization Policy History 0.1

**Status:** experimental implementation; not ratified.

## 1. Purpose

This profile makes authorization policy changes append-only and historically verifiable. A participant event must identify the exact policy version and digest under which it was authorized. Later policy changes do not silently rewrite the meaning of earlier events.

The profile builds on the threshold-governed participant registry. Policy updates are authorized by the normal authority threshold active at the governance snapshot explicitly referenced by the update.

## 2. Trust inputs

The verifier receives these inputs independently:

- the policy history;
- the initial policy (version 1);
- the threshold-governance history;
- the external governance genesis configuration;
- the participant registry used to verify participant event signatures.

The verifier never trusts an initial policy, authority set, or participant registry merely because it appears inside the history being checked.

## 3. Policy shape

A policy snapshot uses NOEMA-AUTHORIZATION-POLICY/0.1 and contains:

- context;
- policy_version;
- required_participants;
- authorized_proposers;
- permissions, mapping event kinds/actions to permitted participant IDs.

The resolve permission must include every authorized proposer. The accept_resolution permission must include every required participant. Lists are non-empty, unique string lists. This profile does not discover participants or establish that a roster is socially complete; participant existence and active status are checked against the supplied trusted participant registry when events are verified.

## 4. Policy history

Schema: NOEMA-AUTHORIZATION-POLICY-HISTORY/0.1.

Version 1 is the externally supplied genesis policy. Each subsequent append-only event has:

- unique event_id;
- contiguous seq, starting at 1;
- previous_hash, initially the digest of the genesis policy;
- kind: policy.update;
- governance_ref: { sequence, hash };
- payload, the complete replacement policy body;
- auth.signatures, distinct Ed25519 authority signatures.

The referenced governance snapshot must exist, must be the latest verified governance snapshot supplied to the verifier, and its hash must match exactly. This prevents a policy update from being authorized with a superseded authority set when the caller has supplied a newer governance history. The event must satisfy the normal authority threshold active at that snapshot. The policy update takes effect as the next version; it does not authorize itself under the new policy.

The policy event digest binds its signed content and sorted signature entries. Each derived policy version has an immutable digest.

## 5. Participant event binding

Every event checked by verify_policy_bound_history must include a policy_ref containing version and hash.

The verifier resolves that exact snapshot, checks the digest, applies the permissions for the event kind, and verifies the participant's Ed25519 signature and the existing proposer/acceptor authorization rules.

Unknown versions, wrong hashes, missing references, unauthorized actions, invalid signatures, and malformed histories fail closed.

## 6. Pending resolution semantics

A resolve proposal is evaluated under the policy version it pins. Each accept_resolution event must pin the exact same version and hash as its proposal and must match the proposal's decision.

A later policy update does not retroactively change the proposal's required roster. A proposal remains pending until every participant required by its pinned policy has accepted; it becomes accepted when that exact roster has accepted. An acceptance cannot switch to a newer policy to evade or replace the proposal's original terms.

This profile reports policy-bound acceptance status. Causal ancestry, same-item constraints, overlapping proposal contention, and conflict-pair resolution remain the responsibility of NOEMA-CONTEXT-EVENTS/0.1 and its merge evaluator. The policy verifier does not replace those checks or materialize item state.

## 7. Executed tests

The test suite covers:
- genesis policy version and digest;
- append-only policy version advancement and preservation of old snapshots;
- threshold authorization of policy updates;
- governance snapshot hash binding and rejection of superseded authority snapshots;
- unknown policy versions and policy digest mismatch;
- permission changes affecting later events;
- pending proposals retaining their historical policy after an update;
- rejection of acceptances that switch policy versions;
- completion of an older proposal under its original policy after a later update;
- required-participant and permission consistency.

## 8. Limitations

- This is an experimental profile, not a ratified NOEMA standard.
- Governance genesis and recovery trust anchors remain externally supplied. Freshness still depends on the caller supplying the latest governance history; a stale but internally valid governance history cannot be detected without an independent checkpoint.
- The policy history is a single append-only chain. Competing policy histories, fork comparison, policy-history merge, and a social fork-choice process are not implemented.
- Policy payloads are complete replacements; there is no patch language or policy inheritance.
- Permission values are participant-ID allowlists, not a general-purpose capability or attribute-based authorization language.
- The verifier requires the caller to supply a trusted participant registry. This version does not automatically bind participant registry snapshots to each policy update.
- Pending-resolution reporting checks policy-version continuity and participant acceptances, but does not independently re-run the causal DAG conflict evaluator. Applications must combine both validation layers.
- No revocation, cancellation, timeout, or supersession procedure for pending proposals is defined. A future explicit event profile is needed rather than silently changing the required roster.
- No consensus, global freshness checkpoint, authority discovery, or proof of roster completeness is provided.
- Passing tests establish only the bounded properties exercised by those tests.
