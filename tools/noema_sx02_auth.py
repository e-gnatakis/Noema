"""Experimental authenticated participant verification for NOEMA event histories.

Requires the maintained 'cryptography' package. No fallback or fake verifier is used.
"""
from __future__ import annotations

import base64
import binascii
import json
from typing import Any

PROFILE = "NOEMA-PARTICIPANT-AUTH/0.1"
REGISTRY_SCHEMA = "NOEMA-PARTICIPANT-REGISTRY/0.1"
POLICY_SCHEMA = "NOEMA-AUTHORIZATION-POLICY/0.1"
DOMAIN = b"NOEMA-PARTICIPANT-AUTH/0.1\x00"
MAX_SAFE_INTEGER = (1 << 53) - 1


class ParticipantAuthError(ValueError):
    """Raised when identity, authorization, canonicalization, or signature checks fail."""


def _json_string(value: str) -> str:
    if any(0xD800 <= ord(ch) <= 0xDFFF for ch in value):
        raise ParticipantAuthError("surrogate code points are not valid canonical strings")
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def _canonical(value: Any) -> str:
    """Canonical JSON subset: UTF-8, UTF-16 key ordering, safe integers, no floats."""
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, int):
        if abs(value) > MAX_SAFE_INTEGER:
            raise ParticipantAuthError("integer exceeds interoperable safe-integer range")
        return str(value)
    if isinstance(value, float):
        raise ParticipantAuthError("floating-point values are excluded from canonical profile")
    if isinstance(value, str):
        return _json_string(value)
    if isinstance(value, list):
        return "[" + ",".join(_canonical(item) for item in value) + "]"
    if isinstance(value, dict):
        if any(not isinstance(key, str) for key in value):
            raise ParticipantAuthError("canonical object keys must be strings")
        if any(any(0xD800 <= ord(ch) <= 0xDFFF for ch in key) for key in value):
            raise ParticipantAuthError("surrogate code points are not valid canonical object keys")
        keys = sorted(value, key=lambda key: key.encode("utf-16-be"))
        return "{" + ",".join(_json_string(key) + ":" + _canonical(value[key])
                              for key in keys) + "}"
    raise ParticipantAuthError(f"unsupported canonical value type: {type(value).__name__}")


def signing_bytes(context: str, event: dict) -> bytes:
    """Return domain-separated bytes for the complete event excluding its auth envelope."""
    if not isinstance(context, str) or not context:
        raise ParticipantAuthError("context must be a non-empty string")
    if not isinstance(event, dict):
        raise ParticipantAuthError("event must be an object")
    if "auth" in event:
        raise ParticipantAuthError("event auth envelope is excluded; pass an unsigned event")
    envelope = {"profile": PROFILE, "context": context, "event": event}
    return DOMAIN + _canonical(envelope).encode("utf-8")


def _decode_b64(value: Any, label: str, expected_length: int) -> bytes:
    if not isinstance(value, str):
        raise ParticipantAuthError(f"{label} must be base64 text")
    try:
        decoded = base64.b64decode(value, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ParticipantAuthError(f"{label} is malformed base64") from exc
    if len(decoded) != expected_length:
        raise ParticipantAuthError(f"{label} must decode to {expected_length} bytes")
    return decoded


def _validate_registry(registry: dict, context: str) -> dict:
    if not isinstance(registry, dict) or registry.get("schema") != REGISTRY_SCHEMA:
        raise ParticipantAuthError(f"trusted registry must use {REGISTRY_SCHEMA}")
    if registry.get("context") != context:
        raise ParticipantAuthError("trusted registry context mismatch")
    version = registry.get("registry_version")
    if not isinstance(version, int) or isinstance(version, bool) or version < 1:
        raise ParticipantAuthError("registry_version must be a positive integer")
    participants = registry.get("participants")
    if not isinstance(participants, dict) or not participants:
        raise ParticipantAuthError("trusted registry requires participants")
    for participant_id, participant in participants.items():
        if not isinstance(participant_id, str) or not participant_id or not isinstance(participant, dict):
            raise ParticipantAuthError("participant registry entries are malformed")
        if participant.get("status") not in {"active", "inactive"}:
            raise ParticipantAuthError(f"participant {participant_id} has invalid status")
        keys = participant.get("keys")
        if not isinstance(keys, dict):
            raise ParticipantAuthError(f"participant {participant_id} requires a key map")
        for key_id, key in keys.items():
            if not isinstance(key_id, str) or not key_id or not isinstance(key, dict):
                raise ParticipantAuthError("key registry entries are malformed")
            if key.get("alg") != "Ed25519" or key.get("status") not in {"active", "revoked"}:
                raise ParticipantAuthError(f"key {key_id} has unsupported algorithm or status")
            _decode_b64(key.get("public_key"), f"public key {key_id}", 32)
    return participants


def _validate_policy(policy: dict, context: str) -> tuple[set[str], set[str]]:
    if not isinstance(policy, dict) or policy.get("schema") != POLICY_SCHEMA:
        raise ParticipantAuthError(f"trusted policy must use {POLICY_SCHEMA}")
    if policy.get("context") != context:
        raise ParticipantAuthError("authorization policy context mismatch")
    version = policy.get("policy_version")
    if not isinstance(version, int) or isinstance(version, bool) or version < 1:
        raise ParticipantAuthError("policy_version must be a positive integer")
    required = policy.get("required_participants")
    proposers = policy.get("authorized_proposers")
    for label, values in (("required_participants", required), ("authorized_proposers", proposers)):
        if (not isinstance(values, list) or not values
                or any(not isinstance(value, str) or not value for value in values)
                or len(values) != len(set(values))):
            raise ParticipantAuthError(f"policy {label} must be a non-empty unique string list")
    return set(required), set(proposers)


def verify_authenticated_history(history: dict, registry: dict, policy: dict) -> dict:
    """Verify every event signature and its actor/action authorization.

    Registry and policy are trusted inputs supplied out-of-band; they are never read
    from the history being verified.
    """
    if not isinstance(history, dict) or history.get("schema") != "NOEMA-CONTEXT-EVENTS/0.1":
        raise ParticipantAuthError("history must use NOEMA-CONTEXT-EVENTS/0.1")
    context = history.get("context")
    if not isinstance(context, str) or not context:
        raise ParticipantAuthError("history requires a non-empty context")
    participants = _validate_registry(registry, context)
    required, proposers = _validate_policy(policy, context)
    for participant_id in required | proposers:
        participant = participants.get(participant_id)
        if participant is None or participant.get("status") != "active":
            raise ParticipantAuthError(f"policy references unknown or inactive participant: {participant_id}")

    try:
        from cryptography.exceptions import InvalidSignature
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    except ImportError as exc:
        raise ParticipantAuthError(
            "Ed25519 verification requires the 'cryptography' package; no fallback is permitted"
        ) from exc

    events = history.get("events")
    if not isinstance(events, list):
        raise ParticipantAuthError("history events must be a list")
    verified = []
    seen = set()
    for event in events:
        if not isinstance(event, dict):
            raise ParticipantAuthError("events must be objects")
        event_id, actor = event.get("event_id"), event.get("actor")
        if not isinstance(actor, str) or not actor:
            raise ParticipantAuthError("event actor must be a non-empty participant ID")
        if not isinstance(event_id, str) or not event_id or event_id in seen:
            raise ParticipantAuthError("event IDs must be unique non-empty strings")
        seen.add(event_id)
        participant = participants.get(actor)
        if participant is None:
            raise ParticipantAuthError(f"unknown participant: {actor}")
        if participant.get("status") != "active":
            raise ParticipantAuthError(f"inactive participant: {actor}")
        auth = event.get("auth")
        if not isinstance(auth, dict) or set(auth) != {"alg", "key_id", "signature"}:
            raise ParticipantAuthError(f"event {event_id} requires exact auth envelope")
        if auth.get("alg") != "Ed25519":
            raise ParticipantAuthError(f"event {event_id} uses unsupported signature algorithm")
        key_id = auth.get("key_id")
        if not isinstance(key_id, str) or not key_id:
            raise ParticipantAuthError(f"event {event_id} key_id must be a non-empty string")
        key = participant.get("keys", {}).get(key_id)
        if key is None:
            raise ParticipantAuthError(f"unknown key {key_id} for participant {actor}")
        if key.get("status") != "active":
            raise ParticipantAuthError(f"revoked key {key_id}")
        public_bytes = _decode_b64(key.get("public_key"), f"public key {key_id}", 32)
        signature = _decode_b64(auth.get("signature"), f"signature for {event_id}", 64)
        unsigned = {name: value for name, value in event.items() if name != "auth"}
        try:
            Ed25519PublicKey.from_public_bytes(public_bytes).verify(
                signature, signing_bytes(context, unsigned))
        except InvalidSignature as exc:
            raise ParticipantAuthError(f"invalid signature for event {event_id}") from exc
        except (ValueError, TypeError) as exc:
            raise ParticipantAuthError(f"invalid key or signed event for {event_id}") from exc

        kind = event.get("kind")
        if kind == "resolve":
            if actor not in proposers:
                raise ParticipantAuthError(f"participant {actor} is not authorized to propose")
            spec = event.get("payload", {}).get("resolution") if isinstance(event.get("payload"), dict) else None
            declared = spec.get("required_participants") if isinstance(spec, dict) else None
            if (not isinstance(declared, list)
                    or any(not isinstance(value, str) or not value for value in declared)
                    or len(declared) != len(set(declared)) or set(declared) != required):
                raise ParticipantAuthError("proposal required_participants do not match trusted policy")
        elif kind == "accept_resolution":
            if actor not in required:
                raise ParticipantAuthError(f"participant {actor} is not authorized to accept")
        verified.append({"event_id": event_id, "actor": actor, "key_id": key_id,
                         "status": "signature_valid_and_authorized"})

    return {"schema": "NOEMA-AUTHENTICATION-RESULT/0.1", "context": context,
            "registry_version": registry["registry_version"],
            "policy_version": policy["policy_version"],
            "verified_events": verified, "authenticated": True}


def merge_authenticated_histories(left: dict, right: dict, registry: dict, policy: dict) -> dict:
    """Authenticate both histories before invoking the existing causal merge."""
    from tools.noema_sx02_concurrent import merge_concurrent_histories

    verify_authenticated_history(left, registry, policy)
    verify_authenticated_history(right, registry, policy)
    return merge_concurrent_histories(left, right)


def verify_authenticated_history_with_lifecycle(
    history: dict, registry_history: dict, policy: dict,
    authority_key_id: str, authority_public_key: bytes,
) -> dict:
    """Verify each event against the exact registry snapshot it names.

    Every event must include a signed registry_ref object with exactly
    {sequence, hash}, plus the trusted policy_version. The registry history
    and trust anchor are supplied independently of the event history.
    """
    from tools.noema_sx02_registry import derive_registry, RegistryLifecycleError

    if not isinstance(history, dict) or history.get("schema") != "NOEMA-CONTEXT-EVENTS/0.1":
        raise ParticipantAuthError("history must use NOEMA-CONTEXT-EVENTS/0.1")
    context = history.get("context")
    try:
        derived = derive_registry(registry_history, context, authority_key_id, authority_public_key)
    except RegistryLifecycleError as exc:
        raise ParticipantAuthError(f"registry lifecycle verification failed: {exc}") from exc

    if not isinstance(policy, dict):
        raise ParticipantAuthError("trusted policy is required")
    policy_version = policy.get("policy_version")
    if not isinstance(policy_version, int) or isinstance(policy_version, bool) or policy_version < 1:
        raise ParticipantAuthError("trusted policy version must be a positive integer")

    events = history.get("events")
    if not isinstance(events, list):
        raise ParticipantAuthError("history events must be a list")
    ids = set()
    verified = []
    for event in events:
        if not isinstance(event, dict):
            raise ParticipantAuthError("events must be objects")
        event_id = event.get("event_id")
        if not isinstance(event_id, str) or not event_id or event_id in ids:
            raise ParticipantAuthError("event IDs must be unique non-empty strings")
        ids.add(event_id)

        reference = event.get("registry_ref")
        if not isinstance(reference, dict) or set(reference) != {"sequence", "hash"}:
            raise ParticipantAuthError(f"event {event_id} requires exact registry_ref")
        sequence = reference.get("sequence")
        if not isinstance(sequence, int) or isinstance(sequence, bool):
            raise ParticipantAuthError(f"event {event_id} registry sequence must be an integer")
        expected_hash = derived["snapshot_hashes"].get(sequence)
        if expected_hash is None or reference.get("hash") != expected_hash:
            raise ParticipantAuthError(f"event {event_id} registry snapshot reference mismatch")
        event_policy_version = event.get("policy_version")
        if (not isinstance(event_policy_version, int) or isinstance(event_policy_version, bool)
                or event_policy_version != policy_version):
            raise ParticipantAuthError(f"event {event_id} policy version mismatch")

        snapshot = derived["snapshots"][sequence]
        single = dict(history)
        single["events"] = [event]
        result = verify_authenticated_history(single, snapshot, policy)
        verified.extend(result["verified_events"])

    return {
        "schema": "NOEMA-AUTHENTICATION-RESULT/0.2",
        "context": context,
        "registry_history_head": derived["head_hash"],
        "latest_registry_version": derived["latest_version"],
        "policy_version": policy_version,
        "verified_events": verified,
        "authenticated": True,
    }


def merge_authenticated_histories_with_lifecycle(
    left: dict, right: dict, registry_history: dict, policy: dict,
    authority_key_id: str, authority_public_key: bytes,
) -> dict:
    """Authenticate both histories against referenced historical registry snapshots before merge."""
    verify_authenticated_history_with_lifecycle(
        left, registry_history, policy, authority_key_id, authority_public_key)
    verify_authenticated_history_with_lifecycle(
        right, registry_history, policy, authority_key_id, authority_public_key)
    from tools.noema_sx02_concurrent import merge_concurrent_histories
    return merge_concurrent_histories(left, right)
