"""Append-only authorization policy history with historical event binding (experimental 0.1).

Policy updates are authorized by the threshold-governed registry snapshot they
explicitly reference. Participant events pin an immutable policy version/hash.
"""
from __future__ import annotations

import hashlib
from copy import deepcopy

from tools.noema_sx02_auth import (
    ParticipantAuthError, POLICY_SCHEMA, _canonical, signing_bytes,
    verify_authenticated_history,
)
from tools.noema_sx02_governance import (
    GovernanceError, _normalize_authorities, _verify_threshold,
    derive_governed_registry,
)

POLICY_HISTORY_SCHEMA = "NOEMA-AUTHORIZATION-POLICY-HISTORY/0.1"
POLICY_UPDATE_KIND = "policy.update"


class PolicyHistoryError(ValueError):
    """Raised when policy history, authority binding, or event authorization fails."""


def _validate_policy(context, version, payload):
    if not isinstance(payload, dict) or set(payload) != {
        "required_participants", "authorized_proposers", "permissions"
    }:
        raise PolicyHistoryError("policy requires required_participants, authorized_proposers, and permissions")
    for field in ("required_participants", "authorized_proposers"):
        values = payload[field]
        if (not isinstance(values, list) or not values
                or any(not isinstance(value, str) or not value for value in values)
                or len(values) != len(set(values))):
            raise PolicyHistoryError(f"{field} must be a non-empty unique string list")
    permissions = payload["permissions"]
    if not isinstance(permissions, dict) or not permissions:
        raise PolicyHistoryError("permissions must be a non-empty action-to-participant map")
    for action, actors in permissions.items():
        if (not isinstance(action, str) or not action
                or not isinstance(actors, list) or not actors
                or any(not isinstance(actor, str) or not actor for actor in actors)
                or len(actors) != len(set(actors))):
            raise PolicyHistoryError("each permission must map an action to unique participant IDs")
    if not set(payload["authorized_proposers"]).issubset(set(permissions.get("resolve", []))):
        raise PolicyHistoryError("authorized_proposers must be permitted to resolve")
    if not set(payload["required_participants"]).issubset(set(permissions.get("accept_resolution", []))):
        raise PolicyHistoryError("required participants must be permitted to accept resolutions")
    return {
        "schema": POLICY_SCHEMA, "context": context, "policy_version": version,
        "required_participants": list(payload["required_participants"]),
        "authorized_proposers": list(payload["authorized_proposers"]),
        "permissions": {key: list(value) for key, value in sorted(permissions.items())},
    }


def _policy_digest(policy):
    return hashlib.sha256(_canonical(policy).encode("utf-8")).hexdigest()


def _event_digest(context, event):
    unsigned = {key: value for key, value in event.items() if key != "auth"}
    message = signing_bytes(context, unsigned)
    signatures = event["auth"]["signatures"]
    return hashlib.sha256(
        message + _canonical(sorted(signatures, key=lambda item: item["key_id"])).encode("utf-8")
    ).hexdigest()


def derive_policy_history(history, context, genesis_policy, governance_history, governance_genesis):
    """Verify policy updates and derive immutable, version-addressable policy snapshots.

    Genesis policy is supplied out-of-band. Each update is signed by the normal
    authority threshold active at its referenced governed-registry snapshot.
    """
    if not isinstance(history, dict) or history.get("schema") != POLICY_HISTORY_SCHEMA:
        raise PolicyHistoryError(f"history must use {POLICY_HISTORY_SCHEMA}")
    if not isinstance(context, str) or not context or history.get("context") != context:
        raise PolicyHistoryError("policy history context mismatch")
    try:
        governance = derive_governed_registry(governance_history, context, governance_genesis)
    except GovernanceError as exc:
        raise PolicyHistoryError(f"governance history verification failed: {exc}") from exc

    initial = _validate_policy(context, 1, genesis_policy)
    initial_hash = _policy_digest(initial)
    snapshots = {1: deepcopy(initial)}
    hashes = {1: initial_hash}
    previous = initial_hash
    seen = set()
    events = history.get("events")
    if not isinstance(events, list):
        raise PolicyHistoryError("policy history events must be a list")

    for seq, event in enumerate(events, 1):
        if not isinstance(event, dict):
            raise PolicyHistoryError("policy history events must be objects")
        event_id = event.get("event_id")
        if not isinstance(event_id, str) or not event_id or event_id in seen:
            raise PolicyHistoryError("policy event IDs must be unique non-empty strings")
        seen.add(event_id)
        if event.get("kind") != POLICY_UPDATE_KIND:
            raise PolicyHistoryError(f"unsupported policy history event kind: {event.get('kind')}")
        if (not isinstance(event.get("seq"), int) or isinstance(event.get("seq"), bool)
                or event["seq"] != seq):
            raise PolicyHistoryError("policy sequence must be contiguous from 1")
        if event.get("previous_hash") != previous:
            raise PolicyHistoryError(f"broken policy predecessor at {event_id}")

        reference = event.get("governance_ref")
        if not isinstance(reference, dict) or set(reference) != {"sequence", "hash"}:
            raise PolicyHistoryError(f"policy event {event_id} requires exact governance_ref")
        authority_sequence = reference.get("sequence")
        if not isinstance(authority_sequence, int) or isinstance(authority_sequence, bool):
            raise PolicyHistoryError("governance reference sequence must be an integer")
        expected_authority_hash = governance["snapshot_hashes"].get(authority_sequence)
        if expected_authority_hash is None or reference.get("hash") != expected_authority_hash:
            raise PolicyHistoryError(f"policy event {event_id} governance snapshot reference mismatch")
        if authority_sequence != governance["latest_version"]:
            raise PolicyHistoryError(
                f"policy event {event_id} must reference the latest verified governance snapshot")
        authority_snapshot = governance["snapshots"][authority_sequence]
        authorities, threshold = _normalize_authorities(
            authority_snapshot["authorities"], authority_snapshot["threshold"], "authorities")
        try:
            _verify_threshold(context, event, authorities, threshold, "policy authority")
        except GovernanceError as exc:
            raise PolicyHistoryError(str(exc)) from exc

        policy = _validate_policy(context, seq + 1, event.get("payload"))
        previous = _event_digest(context, event)
        snapshots[seq + 1] = policy
        hashes[seq + 1] = previous

    return {
        "schema": "NOEMA-AUTHORIZATION-POLICY-SNAPSHOTS/0.1",
        "context": context, "latest_version": len(events) + 1,
        "head_hash": previous, "snapshots": snapshots, "snapshot_hashes": hashes,
    }


def sign_policy_event(context, event, authority_private_keys):
    """Sign a policy update with the supplied authority private keys (client/test helper)."""
    from copy import deepcopy as _copy
    unsigned = _copy(event)
    unsigned.pop("auth", None)
    message = signing_bytes(context, unsigned)
    unsigned["auth"] = {"signatures": [
        {"key_id": key_id, "signature": __import__("base64").b64encode(
            authority_private_keys[key_id].sign(message)).decode("ascii")}
        for key_id in sorted(authority_private_keys)
    ]}
    return unsigned


def verify_policy_bound_history(history, participant_registry, policy_history,
                                genesis_policy, governance_history, governance_genesis):
    """Verify participant signatures against each event's exact historical policy.

    A resolution proposal and all its acceptances must pin the same policy snapshot.
    Later policy updates do not retroactively alter an already-created proposal.
    """
    context = history.get("context") if isinstance(history, dict) else None
    derived = derive_policy_history(policy_history, context, genesis_policy,
                                    governance_history, governance_genesis)
    if not isinstance(history, dict) or history.get("schema") != "NOEMA-CONTEXT-EVENTS/0.1":
        raise PolicyHistoryError("participant history must use NOEMA-CONTEXT-EVENTS/0.1")
    events = history.get("events")
    if not isinstance(events, list):
        raise PolicyHistoryError("participant events must be a list")
    by_id = {}
    verified = []
    for event in events:
        if not isinstance(event, dict):
            raise PolicyHistoryError("participant events must be objects")
        event_id = event.get("event_id")
        if not isinstance(event_id, str) or not event_id or event_id in by_id:
            raise PolicyHistoryError("participant event IDs must be unique non-empty strings")
        by_id[event_id] = event

    proposals = {}
    for event in events:
        event_id = event["event_id"]
        reference = event.get("policy_ref")
        if not isinstance(reference, dict) or set(reference) != {"version", "hash"}:
            raise PolicyHistoryError(f"event {event_id} requires exact policy_ref")
        version = reference.get("version")
        if not isinstance(version, int) or isinstance(version, bool):
            raise PolicyHistoryError(f"event {event_id} policy version must be an integer")
        policy = derived["snapshots"].get(version)
        if policy is None or reference.get("hash") != derived["snapshot_hashes"].get(version):
            raise PolicyHistoryError(f"event {event_id} policy snapshot reference mismatch")

        actor, kind = event.get("actor"), event.get("kind")
        allowed = policy["permissions"].get(kind, [])
        if actor not in allowed:
            raise PolicyHistoryError(f"participant {actor} lacks permission for {kind}")
        single = {"schema": history["schema"], "context": context, "events": [event]}
        try:
            result = verify_authenticated_history(single, participant_registry, policy)
        except ParticipantAuthError as exc:
            raise PolicyHistoryError(f"event {event_id} authentication failed: {exc}") from exc
        verified.extend(result["verified_events"])
        if kind == "resolve":
            spec = event.get("payload", {}).get("resolution", {})
            proposals[event_id] = {
                "policy_ref": reference, "required": set(policy["required_participants"]),
                "decision": spec.get("decision"), "accepted_by": set(),
            }

    for event in events:
        if event.get("kind") != "accept_resolution":
            continue
        event_id = event["event_id"]
        payload = event.get("payload", {})
        proposal_id = payload.get("resolution_event_id")
        proposal = proposals.get(proposal_id)
        if proposal is None:
            raise PolicyHistoryError(f"acceptance {event_id} references unknown proposal")
        if event["policy_ref"] != proposal["policy_ref"]:
            raise PolicyHistoryError(
                f"acceptance {event_id} must use the proposal's historical policy snapshot")
        if payload.get("decision") != proposal["decision"]:
            raise PolicyHistoryError(f"acceptance {event_id} decision differs from proposal")
        actor = event.get("actor")
        if actor not in proposal["required"]:
            raise PolicyHistoryError(f"acceptance {event_id} actor is not in proposal's required roster")
        if actor in proposal["accepted_by"]:
            raise PolicyHistoryError(f"duplicate acceptance by {actor} for proposal {proposal_id}")
        proposal["accepted_by"].add(actor)

    resolution_status = []
    for proposal_id, proposal in sorted(proposals.items()):
        required = proposal["required"]
        accepted = proposal["accepted_by"]
        resolution_status.append({
            "proposal_event_id": proposal_id,
            "policy_version": proposal["policy_ref"]["version"],
            "required_participants": sorted(required),
            "accepted_by": sorted(accepted),
            "status": "accepted" if required == accepted else "pending",
        })
    return {
        "schema": "NOEMA-POLICY-BOUND-AUTHENTICATION-RESULT/0.1",
        "context": context, "policy_history_head": derived["head_hash"],
        "latest_policy_version": derived["latest_version"],
        "verified_events": verified, "resolutions": resolution_status,
        "authenticated": True,
    }
