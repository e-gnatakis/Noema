"""Content-addressed lexical event DAG for the experimental semantic layer.

Events are immutable records. Parent links express explicit causality, not a
global wall-clock order. Actor identifiers are claims supplied by the caller;
this module does not authenticate them or enforce permissions.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any, Iterable


_EVENT_SCHEMA_VERSION = 1
_LEXICAL_EVENT_TYPES = {"proposal", "adoption", "adaptation", "contestation"}
_EVENT_TYPES = _LEXICAL_EVENT_TYPES | {"withdrawal"}
_DIGEST_RE = re.compile(r"^[0-9a-f]{64}$")
_MAX_RECORD_BYTES = 1_000_000
_MAX_PARENT_REFERENCES = 64
_MAX_HISTORY_NODES = 10_000


class LexicalEventError(ValueError):
    """Invalid event, missing causal reference, or corrupt event history."""


def _canonical_json(value: Any) -> bytes:
    """Encode an event payload deterministically as strict UTF-8 JSON."""
    try:
        return json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError, UnicodeError, RecursionError) as exc:
        raise LexicalEventError(f"event data is not canonical JSON: {exc}") from exc


def _assert_existing_record(path: Path, expected: bytes) -> None:
    """Compare an existing event without ever reading beyond the record cap."""
    if path.is_symlink():
        raise LexicalEventError("symbolic-link records are not accepted")
    try:
        with path.open("rb") as stream:
            existing = stream.read(_MAX_RECORD_BYTES + 1)
    except OSError as exc:
        raise LexicalEventError(f"cannot inspect existing event: {path.name}") from exc
    if len(existing) > _MAX_RECORD_BYTES:
        raise LexicalEventError("existing event exceeds the configured size limit")
    if existing != expected:
        raise LexicalEventError("existing event path contains different content")


def _require_text(data: dict[str, Any], key: str) -> str:
    """Return one required non-empty text field or raise a domain error."""
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise LexicalEventError(f"event field {key!r} must be non-empty text")
    return value


def _validate_payload(event_type: str, actor_id: str, data: dict[str, Any]) -> None:
    """Validate event-specific required fields and actor-claim consistency."""
    if event_type == "proposal":
        for key in ("proposal_id", "lemma", "language", "sense_id", "gloss"):
            _require_text(data, key)
        if _require_text(data, "proposer_id") != actor_id:
            raise LexicalEventError("proposal actor must match proposer_id")
        return

    if event_type == "adoption":
        for key in ("adoption_id", "proposal_event_id", "lexicon_id",
                    "lexicon_revision_id"):
            _require_text(data, key)
        if _require_text(data, "adopter_id") != actor_id:
            raise LexicalEventError("adoption actor must match adopter_id")
        if not _DIGEST_RE.fullmatch(data["lexicon_revision_id"]):
            raise LexicalEventError("lexicon_revision_id must be a SHA-256 revision ID")
        return

    if event_type == "adaptation":
        for key in ("adaptation_id", "proposal_event_id", "lexicon_id",
                    "lexicon_revision_id", "adapted_sense_id", "adapted_gloss"):
            _require_text(data, key)
        if _require_text(data, "adapter_id") != actor_id:
            raise LexicalEventError("adaptation actor must match adapter_id")
        if not _DIGEST_RE.fullmatch(data["lexicon_revision_id"]):
            raise LexicalEventError("lexicon_revision_id must be a SHA-256 revision ID")
        return

    if event_type == "contestation":
        for key in ("contestation_id", "proposal_event_id", "reason"):
            _require_text(data, key)
        if _require_text(data, "challenger_id") != actor_id:
            raise LexicalEventError("contestation actor must match challenger_id")
        return

    if event_type == "withdrawal":
        for key in ("withdrawal_id", "target_event_id", "withdrawer_id", "reason"):
            _require_text(data, key)
        if _require_text(data, "withdrawer_id") != actor_id:
            raise LexicalEventError("withdrawal actor must match withdrawer_id")
        if not _DIGEST_RE.fullmatch(data["target_event_id"]):
            raise LexicalEventError("target_event_id must be a SHA-256 event ID")
        return

    raise LexicalEventError(f"unsupported event type: {event_type!r}")


class LexicalEventStore:
    """Persist immutable lexical events as individually addressed JSON records.

    One file per event avoids partial JSONL-line writes. Each event's digest
    covers its schema version, type, claimed actor, payload and ordered parents.
    Concurrent identical writes are idempotent. No global order is invented
    for concurrent events; parent links represent only declared causality.
    """

    def __init__(self, directory: str | os.PathLike[str]) -> None:
        """Create a local event store; directory permissions remain caller-owned."""
        self.directory = Path(directory)

    @staticmethod
    def _validate_id(event_id: str) -> None:
        if not isinstance(event_id, str) or not _DIGEST_RE.fullmatch(event_id):
            raise LexicalEventError("event ID must be a lowercase SHA-256 digest")

    def _path(self, event_id: str) -> Path:
        """Map a validated content ID to its local record path."""
        self._validate_id(event_id)
        return self.directory / f"{event_id}.json"

    def record(
        self,
        event_type: str,
        actor_id: str,
        data: dict[str, Any],
        *,
        parent_event_ids: Iterable[str] = (),
    ) -> str:
        """Validate and persist one immutable event; return its content ID."""
        if not isinstance(event_type, str) or event_type not in _EVENT_TYPES:
            raise LexicalEventError(f"unsupported event type: {event_type!r}")
        if not isinstance(actor_id, str) or not actor_id.strip():
            raise LexicalEventError("actor_id must be non-empty text")
        if not isinstance(data, dict):
            raise LexicalEventError("event data must be an object")
        parents_list: list[str] = []
        try:
            for parent_id in parent_event_ids:
                if len(parents_list) >= _MAX_PARENT_REFERENCES:
                    raise LexicalEventError(
                        f"event exceeds {_MAX_PARENT_REFERENCES} parent references"
                    )
                if not isinstance(parent_id, str):
                    raise LexicalEventError("parent event IDs must be strings")
                parents_list.append(parent_id)
        except TypeError as exc:
            raise LexicalEventError("parent event IDs must be iterable") from exc
        parents = tuple(parents_list)
        if len(set(parents)) != len(parents):
            raise LexicalEventError("parent event IDs must be unique")
        parent_records = [self.load(parent_id) for parent_id in parents]

        _validate_payload(event_type, actor_id, data)
        proposal_ref = data.get("proposal_event_id")
        if event_type == "withdrawal":
            target_id = data["target_event_id"]
            if parents != (target_id,):
                raise LexicalEventError("a withdrawal must have exactly its target event as parent")
            target = parent_records[0]
            if target["event_type"] not in _LEXICAL_EVENT_TYPES:
                raise LexicalEventError("only an original lexical event can be withdrawn")
            if target["actor_id"] != actor_id:
                raise LexicalEventError("a participant may retract only their own event")
        elif event_type == "proposal":
            if parents:
                raise LexicalEventError("a proposal cannot depend on a later response")
        else:
            if proposal_ref not in parents:
                raise LexicalEventError(
                    "a lexical response must list its proposal event as a parent"
                )
            referenced = next(
                record for record in parent_records if record["event_id"] == proposal_ref
            )
            if referenced["event_type"] != "proposal":
                raise LexicalEventError("proposal_event_id must reference a proposal event")

        payload = {
            "schema_version": _EVENT_SCHEMA_VERSION,
            "event_type": event_type,
            "actor_id": actor_id,
            "data": data,
            "parent_event_ids": list(parents),
        }
        event_id = hashlib.sha256(_canonical_json(payload)).hexdigest()
        record = {"event_id": event_id, **payload}
        encoded = _canonical_json(record) + b"\n"
        if len(encoded) > _MAX_RECORD_BYTES:
            raise LexicalEventError(
                f"event exceeds the {_MAX_RECORD_BYTES}-byte record limit"
            )

        self.directory.mkdir(parents=True, exist_ok=True)
        destination = self._path(event_id)
        if destination.exists():
            _assert_existing_record(destination, encoded)
            return event_id

        fd, temporary_name = tempfile.mkstemp(
            prefix=".noema-event-", suffix=".tmp", dir=self.directory
        )
        try:
            with os.fdopen(fd, "wb") as stream:
                # Flush the file before publishing its content-addressed name.
                # This is atomic replacement, not a cross-process locking protocol.
                stream.write(encoded)
                stream.flush()
                os.fsync(stream.fileno())
            if destination.exists():
                _assert_existing_record(destination, encoded)
                os.unlink(temporary_name)
            else:
                os.replace(temporary_name, destination)
        finally:
            if os.path.exists(temporary_name):
                os.unlink(temporary_name)
        return event_id

    def load(self, event_id: str) -> dict[str, Any]:
        """Load and verify one event record, including its digest and parents."""
        path = self._path(event_id)
        if path.is_symlink():
            raise LexicalEventError("symbolic-link records are not accepted")
        try:
            with path.open("rb") as stream:
                encoded = stream.read(_MAX_RECORD_BYTES + 1)
            if len(encoded) > _MAX_RECORD_BYTES:
                raise LexicalEventError("event record exceeds the configured size limit")
            record = json.loads(encoded)
        except FileNotFoundError as exc:
            raise LexicalEventError(f"unknown event: {event_id}") from exc
        except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as exc:
            raise LexicalEventError(f"corrupt event record: {event_id}") from exc
        except OSError as exc:
            raise LexicalEventError(f"cannot read event record: {event_id}") from exc

        if not isinstance(record, dict):
            raise LexicalEventError("event record must be a JSON object")
        if set(record) != {
            "event_id", "schema_version", "event_type", "actor_id", "data",
            "parent_event_ids",
        }:
            raise LexicalEventError("event record contains missing or unsupported fields")
        if record.get("event_id") != event_id:
            raise LexicalEventError("event ID does not match its filename")
        payload = {key: value for key, value in record.items() if key != "event_id"}
        if hashlib.sha256(_canonical_json(payload)).hexdigest() != event_id:
            raise LexicalEventError("event content digest verification failed")
        schema_version = payload.get("schema_version")
        if type(schema_version) is not int or schema_version != _EVENT_SCHEMA_VERSION:
            raise LexicalEventError("unsupported event schema version")
        event_type = payload.get("event_type")
        actor_id = payload.get("actor_id")
        data = payload.get("data")
        parents = payload.get("parent_event_ids")
        if not isinstance(event_type, str) or event_type not in _EVENT_TYPES:
            raise LexicalEventError("invalid event type")
        if not isinstance(actor_id, str) or not actor_id.strip():
            raise LexicalEventError("invalid event actor")
        if (not isinstance(data, dict) or not isinstance(parents, list)
                or len(parents) > _MAX_PARENT_REFERENCES):
            raise LexicalEventError("invalid event data or parent list")
        if not all(isinstance(parent, str) for parent in parents):
            raise LexicalEventError("parent event IDs must be strings")
        if len(set(parents)) != len(parents):
            raise LexicalEventError("parent event IDs must be unique")
        _validate_payload(event_type, actor_id, data)
        for parent_id in parents:
            self._validate_id(parent_id)
            parent_path = self._path(parent_id)
            if parent_path.is_symlink() or not parent_path.is_file():
                raise LexicalEventError(f"missing or unsafe parent event: {parent_id}")
        proposal_ref = data.get("proposal_event_id")
        if event_type == "withdrawal":
            target_id = data["target_event_id"]
            if parents != [target_id]:
                raise LexicalEventError("a withdrawal must have exactly its target event as parent")
            target = self.load(target_id)
            if target["event_type"] not in _LEXICAL_EVENT_TYPES:
                raise LexicalEventError("only an original lexical event can be withdrawn")
            if target["actor_id"] != actor_id:
                raise LexicalEventError("a participant may retract only their own event")
        elif event_type == "proposal":
            if parents:
                raise LexicalEventError("a proposal cannot depend on a later response")
        else:
            if proposal_ref not in parents:
                raise LexicalEventError(
                    "a lexical response must list its proposal event as a parent"
                )
            proposal_record = self.load(proposal_ref)
            if proposal_record["event_type"] != "proposal":
                raise LexicalEventError("proposal_event_id must reference a proposal event")
        return record

    def verify_history(self, event_id: str) -> tuple[str, ...]:
        """Verify ancestry iteratively with bounded memory and explicit cycle detection."""
        visited: set[str] = set()
        active: set[str] = set()
        ordered: list[str] = []
        # Each stack frame holds a node and its remaining parent iterator.
        stack: list[tuple[str, Any]] = [( event_id, None)]

        while stack:
            current, parent_iterator = stack[-1]
            if parent_iterator is None:
                if current in active:
                    raise LexicalEventError("cycle detected in history")
                if current in visited:
                    stack.pop()
                    continue
                parents = self.load(current)["parent_event_ids"]
                active.add(current)
                stack[-1] = (current, iter(parents))
                if len(active) + len(visited) > _MAX_HISTORY_NODES:
                    raise LexicalEventError(
                        f"history exceeds the {_MAX_HISTORY_NODES}-node verification limit"
                    )
                continue

            try:
                parent_id = next(parent_iterator)
            except StopIteration:
                active.remove(current)
                visited.add(current)
                ordered.append(current)
                stack.pop()
                continue

            if parent_id in active:
                raise LexicalEventError("cycle detected in history")
            if parent_id not in visited:
                if len(active) + len(visited) >= _MAX_HISTORY_NODES:
                    raise LexicalEventError(
                        f"history exceeds the {_MAX_HISTORY_NODES}-node verification limit"
                    )
                stack.append((parent_id, None))

        return tuple(ordered)
