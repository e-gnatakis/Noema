"""Externally witnessed freshness checkpoints for governance histories (experimental 0.1).

Checkpoint trust is supplied independently from the governance genesis. A
checkpoint pins the exact current sequence and hash; it is not discovered or
selected automatically.
"""
from __future__ import annotations

import base64
import binascii
from copy import deepcopy

from tools.noema_sx02_auth import ParticipantAuthError, signing_bytes
from tools.noema_sx02_governance import derive_governed_registry, GovernanceError

CHECKPOINT_SCHEMA = "NOEMA-GOVERNANCE-CHECKPOINT/0.1"


class CheckpointError(ValueError):
    """Raised when a signed freshness checkpoint is malformed or mismatched."""


def _decode(value, length, label):
    if not isinstance(value, str):
        raise CheckpointError(f"{label} must be base64 text")
    try:
        raw = base64.b64decode(value, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise CheckpointError(f"{label} is malformed base64") from exc
    if len(raw) != length:
        raise CheckpointError(f"{label} must decode to {length} bytes")
    return raw


def _trusted_witnesses(trust):
    if not isinstance(trust, dict):
        raise CheckpointError("external checkpoint witness trust is required")
    entries = trust.get("authorities")
    threshold = trust.get("threshold")
    if not isinstance(entries, list) or not entries:
        raise CheckpointError("checkpoint authorities must be a non-empty list")
    if (not isinstance(threshold, int) or isinstance(threshold, bool)
            or threshold < 1 or threshold > len(entries)):
        raise CheckpointError("checkpoint threshold must be between 1 and authority count")
    witnesses = {}
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {"key_id", "public_key"}:
            raise CheckpointError("checkpoint authority entries require key_id and public_key")
        key_id = entry["key_id"]
        if not isinstance(key_id, str) or not key_id or key_id in witnesses:
            raise CheckpointError("checkpoint authority IDs must be unique non-empty strings")
        witnesses[key_id] = _decode(entry["public_key"], 32, "checkpoint public key")
    return witnesses, threshold


def _unsigned(checkpoint):
    return {key: value for key, value in checkpoint.items() if key != "auth"}


def sign_governance_checkpoint(context, sequence, head_hash, private_keys):
    """Build a threshold-signed checkpoint; private keys remain with the caller."""
    checkpoint = {
        "schema": CHECKPOINT_SCHEMA,
        "context": context,
        "sequence": sequence,
        "head_hash": head_hash,
    }
    message = signing_bytes(context, checkpoint)
    checkpoint["auth"] = {
        "signatures": [
            {"key_id": key_id,
             "signature": base64.b64encode(private_keys[key_id].sign(message)).decode("ascii")}
            for key_id in sorted(private_keys)
        ]
    }
    return checkpoint


def verify_governance_history_checkpoint(history, context, genesis, checkpoint, witness_trust):
    """Verify governance history and require its exact head to match a trusted checkpoint.

    The checkpoint witness keys are an independent, caller-supplied trust anchor.
    A history prefix, an uncheckpointed extension, or a divergent head is rejected.
    """
    try:
        derived = derive_governed_registry(history, context, genesis)
    except GovernanceError as exc:
        raise CheckpointError(f"governance history verification failed: {exc}") from exc

    if not isinstance(checkpoint, dict) or checkpoint.get("schema") != CHECKPOINT_SCHEMA:
        raise CheckpointError(f"checkpoint must use {CHECKPOINT_SCHEMA}")
    if checkpoint.get("context") != context:
        raise CheckpointError("checkpoint context mismatch")
    sequence = checkpoint.get("sequence")
    if not isinstance(sequence, int) or isinstance(sequence, bool) or sequence < 0:
        raise CheckpointError("checkpoint sequence must be a non-negative integer")
    head_hash = checkpoint.get("head_hash")
    if (not isinstance(head_hash, str) or len(head_hash) != 64
            or any(ch not in "0123456789abcdef" for ch in head_hash)):
        raise CheckpointError("checkpoint head_hash must be 64 lowercase hexadecimal characters")

    witnesses, threshold = _trusted_witnesses(witness_trust)
    auth = checkpoint.get("auth")
    if not isinstance(auth, dict) or set(auth) != {"signatures"}:
        raise CheckpointError("checkpoint requires exact threshold signature envelope")
    signatures = auth["signatures"]
    if not isinstance(signatures, list) or not signatures:
        raise CheckpointError("checkpoint requires at least one witness signature")

    try:
        from cryptography.exceptions import InvalidSignature
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        message = signing_bytes(context, _unsigned(checkpoint))
    except (ImportError, ParticipantAuthError) as exc:
        raise CheckpointError(str(exc)) from exc

    seen = set()
    valid = 0
    for entry in signatures:
        if not isinstance(entry, dict) or set(entry) != {"key_id", "signature"}:
            raise CheckpointError("checkpoint signatures require key_id and signature")
        key_id = entry["key_id"]
        if not isinstance(key_id, str) or not key_id or key_id in seen:
            raise CheckpointError("checkpoint witness IDs must be unique non-empty strings")
        seen.add(key_id)
        public_key = witnesses.get(key_id)
        if public_key is None:
            raise CheckpointError(f"untrusted checkpoint witness: {key_id}")
        signature = _decode(entry["signature"], 64, "checkpoint signature")
        try:
            Ed25519PublicKey.from_public_bytes(public_key).verify(signature, message)
        except InvalidSignature as exc:
            raise CheckpointError(f"invalid checkpoint signature: {key_id}") from exc
        valid += 1
    if valid < threshold:
        raise CheckpointError("checkpoint lacks witness threshold")

    if sequence != derived["latest_version"]:
        if sequence > derived["latest_version"]:
            raise CheckpointError("history is stale or incomplete relative to trusted checkpoint")
        raise CheckpointError("checkpoint is stale relative to supplied governance history")
    if head_hash != derived["head_hash"]:
        raise CheckpointError("governance history head does not match trusted checkpoint")

    return {
        "schema": "NOEMA-GOVERNANCE-CHECKPOINT-VERIFICATION/0.1",
        "context": context,
        "sequence": sequence,
        "head_hash": head_hash,
        "witness_threshold": threshold,
        "valid_witnesses": sorted(seen),
        "history_verified": True,
        "exact_head_pinned": True,
    }
