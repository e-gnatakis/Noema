"""Content-addressed, append-only snapshots for experimental lexicon history.

The digest detects accidental or malicious content changes after storage. It
does not authenticate the participant who authored a snapshot or prove when it
was created.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any

from .semantics import (
    LexicalEntry,
    Lexicon,
    LexiconScope,
    Provenance,
    SemanticModelError,
    Sense,
)


_DIGEST_RE = re.compile(r"^[0-9a-f]{64}$")
_SCHEMA_VERSION = 1
_MAX_RECORD_BYTES = 1_000_000
_MAX_PARENT_REFERENCES = 64
_MAX_HISTORY_NODES = 10_000


class LexiconHistoryError(ValueError):
    """Invalid, missing, or inconsistent lexicon history."""


def _canonical_json(value: Any) -> bytes:
    """Encode JSON deterministically and reject non-standard NaN/Infinity values."""
    try:
        return json.dumps(
            value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError, UnicodeError, RecursionError) as exc:
        raise LexiconHistoryError(f"snapshot is not canonical JSON: {exc}") from exc


def _assert_existing_record(path: Path, expected: bytes) -> None:
    """Compare an existing snapshot without ever reading beyond the record cap."""
    if path.is_symlink():
        raise LexiconHistoryError("symbolic-link records are not accepted")
    try:
        with path.open("rb") as stream:
            existing = stream.read(_MAX_RECORD_BYTES + 1)
    except OSError as exc:
        raise LexiconHistoryError(f"cannot inspect existing snapshot: {path.name}") from exc
    if len(existing) > _MAX_RECORD_BYTES:
        raise LexiconHistoryError("existing snapshot exceeds the configured size limit")
    if existing != expected:
        raise LexiconHistoryError("existing revision path contains different content")


def _sense_to_data(sense: Sense) -> dict[str, Any]:
    """Convert one validated sense into the versioned JSON snapshot shape."""
    return {
        "id": sense.id,
        "gloss": sense.gloss,
        "concept_ref": sense.concept_ref,
        "domain_tags": list(sense.domain_tags),
        "provenance": {
            "source": sense.provenance.source,
            "recorded_by": sense.provenance.recorded_by,
            "recorded_at": sense.provenance.recorded_at,
            "note": sense.provenance.note,
        },
    }


def _sense_from_data(data: dict[str, Any]) -> Sense:
    """Rebuild a sense and its provenance from a decoded snapshot object."""
    provenance = data["provenance"]
    return Sense(
        id=data["id"],
        gloss=data["gloss"],
        provenance=Provenance(
            source=provenance["source"],
            recorded_by=provenance["recorded_by"],
            recorded_at=provenance.get("recorded_at"),
            note=provenance.get("note"),
        ),
        concept_ref=data.get("concept_ref"),
        domain_tags=tuple(data.get("domain_tags", ())),
    )


def _lexicon_to_data(lexicon: Lexicon) -> dict[str, Any]:
    """Serialize a lexicon without its derived content-addressed revision ID."""
    return {
        "id": lexicon.id,
        "owner_id": lexicon.owner_id,
        "scope": lexicon.scope.value,
        "revision": lexicon.revision,
        "parent_revision": lexicon.parent_revision,
        "forked_from_lexicon_id": lexicon.forked_from_lexicon_id,
        "forked_from_revision": lexicon.forked_from_revision,
        "entries": [
            {
                "id": entry.id,
                "lemma": entry.lemma,
                "language": entry.language,
                "senses": [_sense_to_data(sense) for sense in entry.senses],
            }
            for entry in lexicon.entries
        ],
    }


def _lexicon_from_data(data: dict[str, Any], revision_id: str) -> Lexicon:
    """Validate decoded snapshot fields and restore the exact stored revision ID."""
    try:
        entries = tuple(
            LexicalEntry(
                id=entry["id"],
                lemma=entry["lemma"],
                language=entry["language"],
                senses=tuple(_sense_from_data(sense) for sense in entry["senses"]),
            )
            for entry in data["entries"]
        )
        return Lexicon(
            id=data["id"],
            owner_id=data["owner_id"],
            scope=LexiconScope(data["scope"]),
            revision=data["revision"],
            entries=entries,
            parent_revision=data.get("parent_revision"),
            forked_from_lexicon_id=data.get("forked_from_lexicon_id"),
            forked_from_revision=data.get("forked_from_revision"),
            revision_id=revision_id,
        )
    except (KeyError, TypeError, ValueError, SemanticModelError) as exc:
        raise LexiconHistoryError(f"invalid lexicon snapshot: {exc}") from exc


class LexiconRevisionStore:
    """Store immutable lexicon snapshots addressed by their SHA-256 digest.

    Each record references already-stored parent revision IDs. Writes use a
    temporary file followed by atomic replacement; a repeated identical write
    is idempotent. There is intentionally no update or delete method.
    """

    def __init__(self, directory: str | os.PathLike[str]) -> None:
        """Create a store rooted at ``directory``; callers control filesystem access."""
        self.directory = Path(directory)

    @staticmethod
    def _validate_revision_id(revision_id: str) -> None:
        if not isinstance(revision_id, str) or not _DIGEST_RE.fullmatch(revision_id):
            raise LexiconHistoryError("revision ID must be a lowercase SHA-256 digest")

    def _path(self, revision_id: str) -> Path:
        """Build a safe filename after validating the digest-only identifier."""
        self._validate_revision_id(revision_id)
        return self.directory / f"{revision_id}.json"

    def save(
        self,
        lexicon: Lexicon,
        *,
        parent_revision_ids: tuple[str, ...] = (),
    ) -> str:
        """Persist a snapshot and return its deterministic content revision ID."""
        if not isinstance(lexicon, Lexicon):
            raise LexiconHistoryError("lexicon must be a Lexicon value")
        parents_list: list[str] = []
        try:
            for parent_id in parent_revision_ids:
                if len(parents_list) >= _MAX_PARENT_REFERENCES:
                    raise LexiconHistoryError(
                        f"snapshot exceeds {_MAX_PARENT_REFERENCES} parent references"
                    )
                if not isinstance(parent_id, str):
                    raise LexiconHistoryError("parent revision IDs must be strings")
                parents_list.append(parent_id)
        except TypeError as exc:
            raise LexiconHistoryError("parent revision IDs must be iterable") from exc
        parent_revision_ids = tuple(parents_list)
        if len(set(parent_revision_ids)) != len(parent_revision_ids):
            raise LexiconHistoryError("parent revision IDs must be unique")

        parents = [self.load(parent_id) for parent_id in parent_revision_ids]

        if lexicon.parent_revision is not None:
            matching = [
                parent for parent in parents
                if parent.id == lexicon.id
                and parent.revision == lexicon.parent_revision
            ]
            if len(matching) != 1:
                raise LexiconHistoryError(
                    "same-lexicon parent snapshot is missing or does not match parent_revision"
                )

        if lexicon.forked_from_lexicon_id is not None:
            matching = [
                parent for parent in parents
                if parent.id == lexicon.forked_from_lexicon_id
                and parent.revision == lexicon.forked_from_revision
            ]
            if len(matching) != 1:
                raise LexiconHistoryError(
                    "fork source snapshot is missing or does not match fork ancestry"
                )

        payload = {
            "schema_version": _SCHEMA_VERSION,
            "lexicon": _lexicon_to_data(lexicon),
            "parent_revision_ids": list(parent_revision_ids),
        }
        revision_id = hashlib.sha256(_canonical_json(payload)).hexdigest()
        if lexicon.revision_id is not None and lexicon.revision_id != revision_id:
            raise LexiconHistoryError(
                "provided revision_id does not match the snapshot content"
            )

        record = {"revision_id": revision_id, "payload": payload}
        encoded = _canonical_json(record) + b"\n"
        if len(encoded) > _MAX_RECORD_BYTES:
            raise LexiconHistoryError(
                f"snapshot exceeds the {_MAX_RECORD_BYTES}-byte record limit"
            )
        self.directory.mkdir(parents=True, exist_ok=True)
        destination = self._path(revision_id)

        if destination.exists():
            _assert_existing_record(destination, encoded)
            return revision_id

        fd, temporary_name = tempfile.mkstemp(
            prefix=".noema-revision-", suffix=".tmp", dir=self.directory
        )
        try:
            with os.fdopen(fd, "wb") as stream:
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

        return revision_id

    def _load_record(self, revision_id: str) -> dict[str, Any]:
        """Read one record once and verify its envelope, digest and parent references."""
        path = self._path(revision_id)
        if path.is_symlink():
            raise LexiconHistoryError("symbolic-link records are not accepted")
        try:
            with path.open("rb") as stream:
                encoded = stream.read(_MAX_RECORD_BYTES + 1)
            if len(encoded) > _MAX_RECORD_BYTES:
                raise LexiconHistoryError("snapshot record exceeds the configured size limit")
            record = json.loads(encoded)
        except FileNotFoundError as exc:
            raise LexiconHistoryError(f"unknown revision: {revision_id}") from exc
        except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as exc:
            raise LexiconHistoryError(f"corrupt revision record: {revision_id}") from exc
        except OSError as exc:
            raise LexiconHistoryError(f"cannot read revision record: {revision_id}") from exc

        if not isinstance(record, dict):
            raise LexiconHistoryError("revision record must be a JSON object")
        if set(record) != {"revision_id", "payload"}:
            raise LexiconHistoryError("revision record contains missing or unsupported fields")
        if record.get("revision_id") != revision_id:
            raise LexiconHistoryError("record revision ID does not match its filename")
        payload = record.get("payload")
        if not isinstance(payload, dict):
            raise LexiconHistoryError("revision payload must be an object")
        actual = hashlib.sha256(_canonical_json(payload)).hexdigest()
        if actual != revision_id:
            raise LexiconHistoryError("revision content digest verification failed")
        schema_version = payload.get("schema_version")
        if type(schema_version) is not int or schema_version != _SCHEMA_VERSION:
            raise LexiconHistoryError("unsupported revision schema version")
        if set(payload) != {"schema_version", "lexicon", "parent_revision_ids"}:
            raise LexiconHistoryError("revision payload contains missing or unsupported fields")

        parent_ids = payload.get("parent_revision_ids", [])
        if (not isinstance(parent_ids, list)
                or len(parent_ids) > _MAX_PARENT_REFERENCES
                or not all(isinstance(parent_id, str) for parent_id in parent_ids)):
            raise LexiconHistoryError("invalid parent revision list")
        if len(set(parent_ids)) != len(parent_ids):
            raise LexiconHistoryError("parent revision IDs must be unique")
        for parent_id in parent_ids:
            self._validate_revision_id(parent_id)
            parent_path = self._path(parent_id)
            if parent_path.is_symlink() or not parent_path.is_file():
                raise LexiconHistoryError(f"missing or unsafe parent revision: {parent_id}")

        if not isinstance(payload.get("lexicon"), dict):
            raise LexiconHistoryError("revision payload must contain a lexicon object")
        return record

    def load(self, revision_id: str) -> Lexicon:
        """Load a verified snapshot and restore its exact content revision ID."""
        record = self._load_record(revision_id)
        return _lexicon_from_data(record["payload"]["lexicon"], revision_id)

    def parents(self, revision_id: str) -> tuple[str, ...]:
        """Return verified parent IDs from the same record whose digest was checked."""
        record = self._load_record(revision_id)
        return tuple(record["payload"]["parent_revision_ids"])

    def verify_history(self, revision_id: str) -> tuple[str, ...]:
        """Verify ancestry iteratively with bounded memory and explicit cycle detection."""
        visited: set[str] = set()
        active: set[str] = set()
        ordered: list[str] = []
        # Each stack frame holds a node and its remaining parent iterator.
        stack: list[tuple[str, Any]] = [( revision_id, None)]

        while stack:
            current, parent_iterator = stack[-1]
            if parent_iterator is None:
                if current in active:
                    raise LexiconHistoryError("cycle detected in history")
                if current in visited:
                    stack.pop()
                    continue
                parents = self.parents(current)
                active.add(current)
                stack[-1] = (current, iter(parents))
                if len(active) + len(visited) > _MAX_HISTORY_NODES:
                    raise LexiconHistoryError(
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
                raise LexiconHistoryError("cycle detected in history")
            if parent_id not in visited:
                if len(active) + len(visited) >= _MAX_HISTORY_NODES:
                    raise LexiconHistoryError(
                        f"history exceeds the {_MAX_HISTORY_NODES}-node verification limit"
                    )
                stack.append((parent_id, None))

        return tuple(ordered)
