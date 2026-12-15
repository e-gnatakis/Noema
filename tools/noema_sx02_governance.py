"""Threshold-authorized registry governance and fork analysis (experimental 0.1).

Genesis trust configuration is supplied out-of-band. Governance events are
append-only and each event is authorized by the threshold active immediately
before that event. Emergency recovery uses a separately pinned recovery set.
"""
from __future__ import annotations

import base64
import hashlib
from copy import deepcopy

from tools.noema_sx02_auth import signing_bytes, ParticipantAuthError
from tools.noema_sx02_registry import (
    RegistryLifecycleError, _apply_transition, _decode, _unsigned, ZERO_HASH,
    EVENT_KINDS,
)

GOVERNANCE_SCHEMA = "NOEMA-PARTICIPANT-REGISTRY-GOVERNANCE/0.1"
ROTATE_KIND = "authority.rotate"
RECOVER_KIND = "authority.recover"


class GovernanceError(ValueError):
    """Raised for invalid threshold governance histories."""


def _normalize_authorities(authorities, threshold, label):
    if not isinstance(authorities, list) or not authorities:
        raise GovernanceError(f"{label} must be a non-empty list")
    result = {}
    for entry in authorities:
        if not isinstance(entry, dict) or set(entry) != {"key_id", "public_key"}:
            raise GovernanceError(f"{label} entries require key_id and public_key")
        key_id = entry["key_id"]
        if not isinstance(key_id, str) or not key_id or key_id in result:
            raise GovernanceError(f"{label} key IDs must be unique non-empty strings")
        result[key_id] = _decode(entry["public_key"], 32, f"{label} public key")
    if (not isinstance(threshold, int) or isinstance(threshold, bool)
            or threshold < 1 or threshold > len(result)):
        raise GovernanceError(f"{label} threshold must be between 1 and authority count")
    return result, threshold


def _verify_threshold(context, event, authorities, threshold, label):
    auth = event.get("auth")
    if not isinstance(auth, dict) or set(auth) != {"signatures"}:
        raise GovernanceError(f"{event.get('event_id')} requires threshold signatures")
    signatures = auth["signatures"]
    if not isinstance(signatures, list) or not signatures:
        raise GovernanceError(f"{event.get('event_id')} requires at least one {label} signature")
    try:
        from cryptography.exceptions import InvalidSignature
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        message = signing_bytes(context, _unsigned(event))
    except (ImportError, ParticipantAuthError) as exc:
        raise GovernanceError(str(exc)) from exc

    seen = set()
    valid = 0
    for item in signatures:
        if not isinstance(item, dict) or set(item) != {"key_id", "signature"}:
            raise GovernanceError("signature entries require key_id and signature")
        key_id = item["key_id"]
        if not isinstance(key_id, str) or not key_id or key_id in seen:
            raise GovernanceError("signing authority IDs must be unique non-empty strings")
        seen.add(key_id)
        public = authorities.get(key_id)
        if public is None:
            raise GovernanceError(f"signature from untrusted authority: {key_id}")
        signature = _decode(item["signature"], 64, "authority signature")
        try:
            Ed25519PublicKey.from_public_bytes(public).verify(signature, message)
        except InvalidSignature as exc:
            raise GovernanceError(f"invalid authority signature: {key_id}") from exc
        valid += 1
    if valid < threshold:
        raise GovernanceError(f"{event.get('event_id')} lacks {label} threshold")


def _hash_event(context, event):
    try:
        message = signing_bytes(context, _unsigned(event))
    except ParticipantAuthError as exc:
        raise GovernanceError(str(exc)) from exc
    signatures = event["auth"]["signatures"]
    canonical_signatures = sorted(signatures, key=lambda x: x["key_id"])
    from tools.noema_sx02_auth import _canonical
    return hashlib.sha256(message + _canonical(canonical_signatures).encode("utf-8")).hexdigest()


def derive_governed_registry(history, context, genesis):
    """Verify threshold governance and derive participant/authority snapshots.

    genesis is an out-of-band trust anchor containing authorities, threshold,
    recovery_authorities and recovery_threshold. It is not accepted from history.
    """
    if not isinstance(history, dict) or history.get("schema") != GOVERNANCE_SCHEMA:
        raise GovernanceError(f"history must use {GOVERNANCE_SCHEMA}")
    if history.get("context") != context or not isinstance(context, str) or not context:
        raise GovernanceError("governance history context mismatch")
    if not isinstance(genesis, dict):
        raise GovernanceError("external genesis trust configuration is required")
    authorities, threshold = _normalize_authorities(
        genesis.get("authorities"), genesis.get("threshold"), "authorities")
    recovery, recovery_threshold = _normalize_authorities(
        genesis.get("recovery_authorities"), genesis.get("recovery_threshold"),
        "recovery authorities")
    state = {"schema": "NOEMA-PARTICIPANT-REGISTRY/0.1", "context": context,
             "registry_version": 0, "participants": {}}
    snapshots = {0: {"registry": deepcopy(state),
                    "authorities": _export(authorities), "threshold": threshold,
                    "recovery_authorities": _export(recovery),
                    "recovery_threshold": recovery_threshold}}
    hashes = {0: ZERO_HASH}
    previous, seen = ZERO_HASH, set()
    event_hashes = []

    events = history.get("events")
    if not isinstance(events, list):
        raise GovernanceError("governance events must be a list")
    for seq, event in enumerate(events, 1):
        if not isinstance(event, dict):
            raise GovernanceError("governance events must be objects")
        event_id = event.get("event_id")
        if not isinstance(event_id, str) or not event_id or event_id in seen:
            raise GovernanceError("event IDs must be unique non-empty strings")
        seen.add(event_id)
        number = event.get("seq")
        if not isinstance(number, int) or isinstance(number, bool) or number != seq:
            raise GovernanceError("governance sequence must be contiguous from 1")
        if event.get("previous_hash") != previous:
            raise GovernanceError(f"broken governance predecessor at {event_id}")
        kind = event.get("kind")
        if kind in {ROTATE_KIND, RECOVER_KIND}:
            if kind == ROTATE_KIND:
                _verify_threshold(context, event, authorities, threshold, "authority")
            else:
                _verify_threshold(context, event, recovery, recovery_threshold, "recovery")
            payload = event.get("payload")
            if not isinstance(payload, dict):
                raise GovernanceError("authority transition payload must be an object")
            new_authorities, new_threshold = _normalize_authorities(
                payload.get("authorities"), payload.get("threshold"), "new authorities")
            if kind == RECOVER_KIND:
                new_recovery, new_recovery_threshold = _normalize_authorities(
                    payload.get("recovery_authorities"), payload.get("recovery_threshold"),
                    "new recovery authorities")
                recovery, recovery_threshold = new_recovery, new_recovery_threshold
            authorities, threshold = new_authorities, new_threshold
        elif kind in EVENT_KINDS:
            _verify_threshold(context, event, authorities, threshold, "authority")
            try:
                _apply_transition(state, event, context)
            except RegistryLifecycleError as exc:
                raise GovernanceError(str(exc)) from exc
        else:
            raise GovernanceError(f"unsupported governance event kind: {kind}")

        previous = _hash_event(context, event)
        event_hashes.append(previous)
        state["registry_version"] = seq
        snapshots[seq] = {"registry": deepcopy(state),
                          "authorities": _export(authorities), "threshold": threshold,
                          "recovery_authorities": _export(recovery),
                          "recovery_threshold": recovery_threshold}
        hashes[seq] = previous

    return {"schema": "NOEMA-GOVERNED-REGISTRY-SNAPSHOTS/0.1",
            "context": context, "latest_version": len(events),
            "head_hash": previous, "snapshots": snapshots,
            "snapshot_hashes": hashes, "event_hashes": event_hashes}


def _export(authorities):
    return [{"key_id": key_id, "public_key": base64.b64encode(public).decode("ascii")}
            for key_id, public in sorted(authorities.items())]


def sign_governance_event(context, event, private_keys):
    """Create a threshold signature envelope; intended for clients and tests."""
    unsigned = deepcopy(event)
    unsigned.pop("auth", None)
    message = signing_bytes(context, unsigned)
    signatures = [{"key_id": key_id,
                   "signature": base64.b64encode(private_keys[key_id].sign(message)).decode("ascii")}
                  for key_id in sorted(private_keys)]
    unsigned["auth"] = {"signatures": signatures}
    return unsigned


def compare_governance_histories(left, right, context, genesis):
    """Verify both branches under the same external genesis and report divergence."""
    left_result = derive_governed_registry(left, context, genesis)
    right_result = derive_governed_registry(right, context, genesis)
    left_hashes, right_hashes = left_result["event_hashes"], right_result["event_hashes"]
    common = 0
    for a, b in zip(left_hashes, right_hashes):
        if a != b:
            break
        common += 1
    if len(left_hashes) == len(right_hashes) == common:
        status = "same_history"
    elif common == len(left_hashes):
        status = "left_is_prefix"
    elif common == len(right_hashes):
        status = "right_is_prefix"
    else:
        status = "divergent_valid_forks"
    return {"schema": "NOEMA-REGISTRY-FORK-REPORT/0.1", "context": context,
            "status": status, "common_prefix_length": common,
            "left_head_hash": left_result["head_hash"],
            "right_head_hash": right_result["head_hash"],
            "left_valid": True, "right_valid": True,
            "automatic_winner": None}
