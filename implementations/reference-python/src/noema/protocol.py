"""Experimental transport-neutral participant protocol value model.

This module validates local protocol data structures. It does not authenticate
participants, authorize actions, send messages, or implement cryptography.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import json
from typing import Any

from .dialogue import DialogueFrame


PROTOCOL_VERSION = "0.1"
MAX_PROTOCOL_JSON_BYTES = 1_000_000


class ProtocolError(ValueError):
    """Invalid participant protocol value or envelope."""


class IdentityEvidenceState(str, Enum):
    CLAIMED = "claimed"
    LOCALLY_AUTHENTICATED = "locally_authenticated"
    CRYPTOGRAPHICALLY_AUTHENTICATED = "cryptographically_authenticated"
    FEDERATED_ASSERTION = "federated_assertion"


class DestinationKind(str, Enum):
    PARTICIPANT = "participant"
    SPACE = "space"
    GROUP = "group"


class ReceiptKind(str, Enum):
    TRANSPORT_RECEIVED = "transport_received"
    VALIDATED = "validated"
    AUTHORIZED = "authorized"
    DELIVERED = "delivered"
    ACKNOWLEDGED = "acknowledged"
    REJECTED = "rejected"
    FAILED = "failed"


def _text(value: object, field: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ProtocolError(f"{field} must be non-empty text")


def _optional_text(value: object, field: str) -> None:
    if value is not None:
        _text(value, field)


def _timestamp(value: str, field: str) -> datetime:
    _text(value, field)
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ProtocolError(f"{field} must be an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ProtocolError(f"{field} must include a UTC offset")
    return parsed


@dataclass(frozen=True, slots=True)
class ParticipantReference:
    """Namespaced participant identifier; it is not proof of identity."""

    participant_id: str
    issuer: str
    identity_version: str = "0.1"
    kind: str | None = None
    profile_uri: str | None = None

    def __post_init__(self) -> None:
        _text(self.participant_id, "participant_id")
        _text(self.issuer, "issuer")
        _text(self.identity_version, "identity_version")
        _optional_text(self.kind, "kind")
        _optional_text(self.profile_uri, "profile_uri")

    def to_dict(self) -> dict[str, str | None]:
        return {
            "participant_id": self.participant_id,
            "issuer": self.issuer,
            "identity_version": self.identity_version,
            "kind": self.kind,
            "profile_uri": self.profile_uri,
        }


@dataclass(frozen=True, slots=True)
class IdentityAssessment:
    """Receiver-side statement about evidence; no cryptographic check is done here."""

    state: IdentityEvidenceState
    assessed_by: str | None = None
    method: str | None = None
    valid_until: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.state, IdentityEvidenceState):
            raise ProtocolError("state must be an IdentityEvidenceState")
        _optional_text(self.assessed_by, "assessed_by")
        _optional_text(self.method, "method")
        if self.valid_until is not None:
            _timestamp(self.valid_until, "valid_until")
        if self.state is IdentityEvidenceState.CLAIMED:
            if self.assessed_by is not None or self.method is not None:
                raise ProtocolError("claimed identity cannot carry a verification assessor or method")
        elif self.assessed_by is None or self.method is None:
            raise ProtocolError("an assessed identity state requires assessed_by and method")


@dataclass(frozen=True, slots=True)
class ProtocolDestination:
    kind: DestinationKind
    identifier: str
    issuer: str

    def __post_init__(self) -> None:
        if not isinstance(self.kind, DestinationKind):
            raise ProtocolError("destination kind must be a DestinationKind")
        _text(self.identifier, "destination identifier")
        _text(self.issuer, "destination issuer")

    def to_dict(self) -> dict[str, str]:
        return {
            "kind": self.kind.value,
            "identifier": self.identifier,
            "issuer": self.issuer,
        }


@dataclass(frozen=True, slots=True)
class ProtocolExtension:
    """Namespaced extension whose payload is a JSON object encoded as text."""

    namespace: str
    version: str
    payload_json: str
    required: bool = False

    def __post_init__(self) -> None:
        _text(self.namespace, "extension namespace")
        _text(self.version, "extension version")
        if not isinstance(self.required, bool):
            raise ProtocolError("extension required flag must be boolean")
        _text(self.payload_json, "extension payload_json")
        try:
            payload = json.loads(self.payload_json)
        except (json.JSONDecodeError, TypeError) as exc:
            raise ProtocolError("extension payload_json must contain valid JSON") from exc
        if not isinstance(payload, dict):
            raise ProtocolError("extension payload_json must encode an object")

    def to_dict(self) -> dict[str, Any]:
        return {
            "namespace": self.namespace,
            "version": self.version,
            "required": self.required,
            "payload": json.loads(self.payload_json),
        }


@dataclass(frozen=True, slots=True)
class ProtocolEnvelope:
    """Delivery envelope around deliberately shared NOEMA semantic content."""

    message_id: str
    sender: ParticipantReference
    destination: ProtocolDestination
    frame: DialogueFrame
    protocol_version: str = PROTOCOL_VERSION
    created_at: str | None = None
    expires_at: str | None = None
    conversation_id: str | None = None
    reply_to: str | None = None
    causal_parents: tuple[str, ...] = ()
    extensions: tuple[ProtocolExtension, ...] = ()

    def __post_init__(self) -> None:
        _text(self.message_id, "message_id")
        _text(self.protocol_version, "protocol_version")
        if not isinstance(self.sender, ParticipantReference):
            raise ProtocolError("sender must be a ParticipantReference")
        if not isinstance(self.destination, ProtocolDestination):
            raise ProtocolError("destination must be a ProtocolDestination")
        if not isinstance(self.frame, DialogueFrame):
            raise ProtocolError("frame must be a DialogueFrame")
        if self.frame.speaker_id != self.sender.participant_id:
            raise ProtocolError("DialogueFrame speaker_id must match sender participant_id")
        _optional_text(self.conversation_id, "conversation_id")
        _optional_text(self.reply_to, "reply_to")
        if self.created_at is not None:
            created = _timestamp(self.created_at, "created_at")
        else:
            created = None
        if self.expires_at is not None:
            expires = _timestamp(self.expires_at, "expires_at")
            if created is not None and expires <= created:
                raise ProtocolError("expires_at must be later than created_at")
        if not isinstance(self.causal_parents, tuple) or not all(
            isinstance(item, str) and item.strip() for item in self.causal_parents
        ):
            raise ProtocolError("causal_parents must be a tuple of non-empty strings")
        if len(set(self.causal_parents)) != len(self.causal_parents):
            raise ProtocolError("causal_parents must not contain duplicates")
        if not isinstance(self.extensions, tuple) or not all(
            isinstance(item, ProtocolExtension) for item in self.extensions
        ):
            raise ProtocolError("extensions must be a tuple of ProtocolExtension values")
        extension_keys = [(item.namespace, item.version) for item in self.extensions]
        if len(set(extension_keys)) != len(extension_keys):
            raise ProtocolError("extension namespace/version pairs must be unique")

    def to_dict(self) -> dict[str, Any]:
        return {
            "protocol_version": self.protocol_version,
            "message_id": self.message_id,
            "sender": self.sender.to_dict(),
            "destination": self.destination.to_dict(),
            "created_at": self.created_at,
            "expires_at": self.expires_at,
            "conversation_id": self.conversation_id,
            "reply_to": self.reply_to,
            "causal_parents": list(self.causal_parents),
            "frame": self.frame.to_dict(),
            "extensions": [item.to_dict() for item in self.extensions],
        }

    def to_json(self) -> str:
        encoded = json.dumps(
            self.to_dict(), ensure_ascii=False, sort_keys=True, separators=(",", ":")
        )
        if len(encoded.encode("utf-8")) > MAX_PROTOCOL_JSON_BYTES:
            raise ProtocolError("protocol envelope exceeds the maximum JSON size")
        return encoded


@dataclass(frozen=True, slots=True)
class DeliveryReceipt:
    """A stage-specific receipt; acknowledgement is not proof of understanding."""

    message_id: str
    kind: ReceiptKind
    issuer: str
    occurred_at: str
    error_code: str | None = None
    retryable: bool = False

    def __post_init__(self) -> None:
        _text(self.message_id, "message_id")
        if not isinstance(self.kind, ReceiptKind):
            raise ProtocolError("kind must be a ReceiptKind")
        _text(self.issuer, "issuer")
        _timestamp(self.occurred_at, "occurred_at")
        _optional_text(self.error_code, "error_code")
        if not isinstance(self.retryable, bool):
            raise ProtocolError("retryable must be boolean")
        if self.kind in (ReceiptKind.REJECTED, ReceiptKind.FAILED):
            if self.error_code is None:
                raise ProtocolError("rejected and failed receipts require an error_code")
        elif self.error_code is not None:
            raise ProtocolError("successful stage receipts cannot carry an error_code")
        if self.kind is not ReceiptKind.FAILED and self.retryable:
            raise ProtocolError("only failed receipts may be marked retryable")

    def to_dict(self) -> dict[str, Any]:
        return {
            "message_id": self.message_id,
            "kind": self.kind.value,
            "issuer": self.issuer,
            "occurred_at": self.occurred_at,
            "error_code": self.error_code,
            "retryable": self.retryable,
        }
