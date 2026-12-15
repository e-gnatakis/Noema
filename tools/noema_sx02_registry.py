"""Experimental append-only participant registry lifecycle (0.1).

Trust is anchored by an externally pinned Ed25519 authority public key.
This module derives historical snapshots; it does not discover trust roots.
"""
from __future__ import annotations

import base64
import binascii
import hashlib
from copy import deepcopy

from tools.noema_sx02_auth import signing_bytes, ParticipantAuthError

SCHEMA = "NOEMA-PARTICIPANT-REGISTRY-HISTORY/0.1"
ZERO_HASH = "0" * 64
EVENT_KINDS = {
    "participant.register", "key.add", "key.rotate", "key.revoke",
    "participant.deactivate", "participant.reactivate",
}


class RegistryLifecycleError(ValueError):
    """Raised when a registry lifecycle history or transition is invalid."""


def _decode(value, size, label):
    if not isinstance(value, str):
        raise RegistryLifecycleError(f"{label} must be base64 text")
    try:
        raw = base64.b64decode(value, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise RegistryLifecycleError(f"{label} is malformed base64") from exc
    if len(raw) != size:
        raise RegistryLifecycleError(f"{label} must decode to {size} bytes")
    return raw


def _unsigned(event):
    return {k: v for k, v in event.items() if k != "auth"}


def possession_bytes(context, event):
    """Bytes proving control of a participant key for this exact transition."""
    payload = event.get("payload")
    if not isinstance(payload, dict):
        raise RegistryLifecycleError("lifecycle payload must be an object")
    statement = {
        "event_id": event.get("event_id"),
        "kind": event.get("kind"),
        "participant_id": event.get("participant_id"),
        "key_id": payload.get("key_id"),
        "public_key": payload.get("public_key"),
    }
    try:
        return signing_bytes(context, {"registry_key_possession": statement})
    except ParticipantAuthError as exc:
        raise RegistryLifecycleError(str(exc)) from exc


def _verify_signature(public_key, signature, message, label):
    try:
        from cryptography.exceptions import InvalidSignature
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(public_key).verify(signature, message)
    except ImportError as exc:
        raise RegistryLifecycleError("Ed25519 requires the cryptography package") from exc
    except (ValueError, TypeError) as exc:
        raise RegistryLifecycleError(f"invalid {label} public key") from exc
    except InvalidSignature as exc:
        raise RegistryLifecycleError(f"invalid {label} signature") from exc


def derive_registry(history, context, authority_key_id, authority_public_key):
    """Verify the authority-signed hash chain and return every historical snapshot.

    authority_public_key is a raw 32-byte key supplied out-of-band and pinned by
    the caller. The returned snapshots are indexed by event sequence, including 0.
    """
    if not isinstance(history, dict) or history.get("schema") != SCHEMA:
        raise RegistryLifecycleError(f"history must use {SCHEMA}")
    if history.get("context") != context or not isinstance(context, str) or not context:
        raise RegistryLifecycleError("registry history context mismatch")
    if not isinstance(authority_key_id, str) or not authority_key_id:
        raise RegistryLifecycleError("authority_key_id is required")
    if not isinstance(authority_public_key, bytes) or len(authority_public_key) != 32:
        raise RegistryLifecycleError("pinned authority public key must be 32 raw bytes")
    events = history.get("events")
    if not isinstance(events, list):
        raise RegistryLifecycleError("registry events must be a list")

    state = {"schema": "NOEMA-PARTICIPANT-REGISTRY/0.1", "context": context,
             "registry_version": 0, "participants": {}}
    snapshots = {0: deepcopy(state)}
    snapshot_hashes = {0: ZERO_HASH}
    previous, seen = ZERO_HASH, set()

    for expected_seq, event in enumerate(events, 1):
        if not isinstance(event, dict):
            raise RegistryLifecycleError("lifecycle events must be objects")
        eid = event.get("event_id")
        if not isinstance(eid, str) or not eid or eid in seen:
            raise RegistryLifecycleError("event IDs must be unique non-empty strings")
        seen.add(eid)
        sequence = event.get("seq")
        if not isinstance(sequence, int) or isinstance(sequence, bool) or sequence != expected_seq:
            raise RegistryLifecycleError("registry sequence must be contiguous from 1")
        if event.get("previous_hash") != previous:
            raise RegistryLifecycleError(f"broken predecessor hash at event {eid}")
        kind = event.get("kind")
        if not isinstance(kind, str) or kind not in EVENT_KINDS:
            raise RegistryLifecycleError(f"unknown lifecycle event kind: {kind}")
        auth = event.get("auth")
        if (not isinstance(auth, dict) or set(auth) != {"alg", "key_id", "signature"}
                or auth.get("alg") != "Ed25519" or auth.get("key_id") != authority_key_id):
            raise RegistryLifecycleError(f"event {eid} lacks the pinned authority signature")
        signature = _decode(auth.get("signature"), 64, "authority signature")
        try:
            message = signing_bytes(context, _unsigned(event))
        except ParticipantAuthError as exc:
            raise RegistryLifecycleError(str(exc)) from exc
        _verify_signature(authority_public_key, signature, message, "authority")
        _apply_transition(state, event, context)
        previous = hashlib.sha256(message + signature).hexdigest()
        state["registry_version"] = expected_seq
        snapshots[expected_seq] = deepcopy(state)
        snapshot_hashes[expected_seq] = previous

    return {"schema": "NOEMA-PARTICIPANT-REGISTRY-SNAPSHOT-SET/0.1",
            "context": context, "head_hash": previous,
            "latest_version": len(events), "snapshots": snapshots,
            "snapshot_hashes": snapshot_hashes}


def _apply_transition(state, event, context):
    kind, pid, payload = event["kind"], event.get("participant_id"), event.get("payload")
    if not isinstance(pid, str) or not pid or not isinstance(payload, dict):
        raise RegistryLifecycleError("event requires participant_id and object payload")
    participants = state["participants"]

    if kind == "participant.register":
        if pid in participants:
            raise RegistryLifecycleError(f"participant already registered: {pid}")
        key_id = payload.get("key_id")
        if not isinstance(key_id, str) or not key_id:
            raise RegistryLifecycleError("key_id must be non-empty")
        public = _decode(payload.get("public_key"), 32, "participant public key")
        _verify_possession(context, event, public, payload)
        participants[pid] = {"status": "active", "keys": {
            key_id: {"alg": "Ed25519", "status": "active",
                     "public_key": base64.b64encode(public).decode("ascii")}}}
        return

    participant = participants.get(pid)
    if participant is None:
        raise RegistryLifecycleError(f"unknown participant: {pid}")

    if kind in {"key.add", "key.rotate"}:
        key_id = payload.get("key_id")
        if not isinstance(key_id, str) or not key_id or key_id in participant["keys"]:
            raise RegistryLifecycleError("new key_id must be unique and non-empty")
        public = _decode(payload.get("public_key"), 32, "new participant public key")
        _verify_possession(context, event, public, payload)
        if kind == "key.rotate":
            old_id = payload.get("old_key_id")
            if not isinstance(old_id, str) or not old_id:
                raise RegistryLifecycleError("old_key_id must be non-empty")
            old = participant["keys"].get(old_id)
            if old is None or old["status"] != "active":
                raise RegistryLifecycleError("rotation requires an active old key")
            old_public = _decode(old["public_key"], 32, "old participant public key")
            old_proof = _decode(payload.get("old_key_proof"), 64, "old-key rotation proof")
            statement = possession_bytes(context, event)
            _verify_signature(old_public, old_proof, statement, "old-key rotation")
            old["status"] = "revoked"
        participant["keys"][key_id] = {"alg": "Ed25519", "status": "active",
                                       "public_key": base64.b64encode(public).decode("ascii")}
        return

    if kind == "key.revoke":
        key_id = payload.get("key_id")
        if not isinstance(key_id, str) or not key_id:
            raise RegistryLifecycleError("key_id must be non-empty")
        key = participant["keys"].get(key_id)
        if key is None or key["status"] != "active":
            raise RegistryLifecycleError("only an active known key can be revoked")
        key["status"] = "revoked"
    elif kind == "participant.deactivate":
        if participant["status"] != "active":
            raise RegistryLifecycleError("participant is not active")
        participant["status"] = "inactive"
    elif kind == "participant.reactivate":
        if participant["status"] != "inactive":
            raise RegistryLifecycleError("participant is not inactive")
        participant["status"] = "active"


def _verify_possession(context, event, public, payload):
    key_id = payload.get("key_id")
    if not isinstance(key_id, str) or not key_id:
        raise RegistryLifecycleError("key_id must be non-empty")
    proof = _decode(payload.get("proof_of_possession"), 64, "proof of possession")
    _verify_signature(public, proof, possession_bytes(context, event), "proof-of-possession")


def sign_authority_event(context, event, authority_private_key, authority_key_id):
    """Test/helper utility: return an event with a detached authority signature."""
    unsigned = deepcopy(event)
    unsigned.pop("auth", None)
    signature = authority_private_key.sign(signing_bytes(context, unsigned))
    unsigned["auth"] = {"alg": "Ed25519", "key_id": authority_key_id,
                        "signature": base64.b64encode(signature).decode("ascii")}
    return unsigned
