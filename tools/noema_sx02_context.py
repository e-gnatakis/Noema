"""Experimental validation for append-only NOEMA context registries.

NOEMA-CONTEXT/0.1 is an optional strict registry envelope. Legacy registries
remain readable but are explicitly reported as provenance-unverified.
"""
from __future__ import annotations

import re
from typing import Any

IDENT = re.compile(r"^[A-Za-z][A-Za-z0-9_-]*$")
ITEM = re.compile(r"^#[A-Za-z][A-Za-z0-9_-]*$")


class ContextIntegrityError(ValueError):
    pass


def validate_context_registry(registry: dict | None, frame_context: str,
                              participants: list[str]) -> str:
    if registry is None:
        return "not_supplied"
    if not isinstance(registry, dict):
        raise ContextIntegrityError("context registry must be an object")
    if registry.get("context") != frame_context:
        raise ContextIntegrityError("context registry belongs to a different context")
    schema = registry.get("schema")
    if schema is None:
        # Compatibility path: old registries have no append-only event history.
        for key in ("items", "acts", "commitments"):
            if key in registry and not isinstance(registry[key], dict):
                raise ContextIntegrityError(f"legacy context registry {key} must be an object")
        return "legacy_unverified"
    if schema != "NOEMA-CONTEXT/0.1":
        raise ContextIntegrityError("unsupported context registry schema")
    items, acts = registry.get("items"), registry.get("acts")
    commitments, events = registry.get("commitments"), registry.get("events")
    if not all(isinstance(x, dict) for x in (items, acts, commitments)) or not isinstance(events, list):
        raise ContextIntegrityError("versioned registry requires object items/acts/commitments and event list")

    for aid, act in acts.items():
        if not IDENT.fullmatch(aid) or not isinstance(act, dict):
            raise ContextIntegrityError("invalid imported act entry")
        if act.get("speaker") not in participants:
            raise ContextIntegrityError(f"imported act {aid} has undeclared speaker")
        if not isinstance(act.get("record"), list) or not act["record"]:
            raise ContextIntegrityError(f"imported act {aid} lacks complete source record")
        if _field(act["record"], "speaker") != act["speaker"]:
            raise ContextIntegrityError(f"imported act {aid} speaker does not match source record")

    for item, metadata in items.items():
        if not ITEM.fullmatch(item) or not isinstance(metadata, dict):
            raise ContextIntegrityError("invalid imported item entry")
        if metadata.get("author") not in participants:
            raise ContextIntegrityError(f"imported item {item} has invalid author")
        source_act = metadata.get("source_act")
        if source_act not in acts or acts[source_act]["speaker"] != metadata["author"]:
            raise ContextIntegrityError(f"imported item {item} has invalid source act provenance")
        if metadata.get("source_context") != frame_context or not IDENT.fullmatch(str(metadata.get("version", ""))):
            raise ContextIntegrityError(f"imported item {item} has invalid source context/version")
        record = acts[source_act]["record"]
        if _field(record, "item") != item or _field(record, "author") != metadata["author"]:
            raise ContextIntegrityError(f"imported item {item} provenance disagrees with source act")

    for owner, refs in commitments.items():
        if (owner not in participants or not isinstance(refs, list)
                or any(not isinstance(ref, str) for ref in refs) or len(refs) != len(set(refs))):
            raise ContextIntegrityError("invalid participant-local commitment list")
        if any(ref not in items for ref in refs):
            raise ContextIntegrityError(f"commitment store for {owner} references unknown item")

    versions: dict[str, set[str]] = {item: set() for item in items}
    last_seq = 0
    for event in events:
        if not isinstance(event, dict):
            raise ContextIntegrityError("history events must be objects")
        seq, kind, item = event.get("seq"), event.get("kind"), event.get("item")
        if not isinstance(seq, int) or isinstance(seq, bool) or seq != last_seq + 1:
            raise ContextIntegrityError("history sequence must be contiguous, unique, and start at 1")
        last_seq = seq
        if (not isinstance(item, str) or item not in items
                or not isinstance(kind, str) or kind not in {"create", "revise", "retract", "conflict"}):
            raise ContextIntegrityError("history event has unknown item or unsupported kind")
        actor, source_act = event.get("actor"), event.get("source_act")
        if (actor not in participants or not isinstance(source_act, str)
                or source_act not in acts or acts[source_act]["speaker"] != actor):
            raise ContextIntegrityError("history event has invalid actor/source provenance")
        if _field(acts[source_act]["record"], "item") != item:
            raise ContextIntegrityError("history event source act does not identify its item")
        version = event.get("version")
        if kind == "create":
            if versions[item] or version != items[item]["version"] or actor != items[item]["author"]:
                raise ContextIntegrityError("create event conflicts with immutable item origin")
            if source_act != items[item]["source_act"]:
                raise ContextIntegrityError("create event source does not match item origin")
            versions[item].add(version)
        elif kind == "revise":
            previous = event.get("previous")
            if (previous not in versions[item] or not isinstance(version, str)
                    or not IDENT.fullmatch(version) or version in versions[item]):
                raise ContextIntegrityError("revision must link a known prior version and add a new version")
            versions[item].add(version)
        elif kind == "retract":
            if not isinstance(version, str) or version not in versions[item]:
                raise ContextIntegrityError("retraction must reference an existing version; history is retained")
        else:
            alternatives = event.get("alternatives")
            if not isinstance(alternatives, list) or len(alternatives) < 2:
                raise ContextIntegrityError("conflict must preserve at least two alternatives")
            if any(not isinstance(a, dict) for a in alternatives):
                raise ContextIntegrityError("conflict alternatives must be records")
            identities = [(a.get("version"), a.get("source_act")) for a in alternatives]
            if any(identities[i] == identities[j] for i in range(len(identities)) for j in range(i)):
                raise ContextIntegrityError("conflict alternatives must be distinct records")
            for alternative in alternatives:
                alt_version = alternative.get("version")
                if not isinstance(alt_version, str) or alt_version not in versions[item]:
                    raise ContextIntegrityError("conflict alternative must reference a known preserved version")
                aid = alternative.get("source_act")
                if not isinstance(aid, str) or aid not in acts or _field(acts[aid]["record"], "item") != item:
                    raise ContextIntegrityError("conflict alternative lacks a matching source act")
    if any(not versions[item] for item in items):
        raise ContextIntegrityError("every imported item requires an origin event")
    return "versioned_append_only"


def _field(record: list, name: str) -> str | None:
    for field in record:
        if isinstance(field, list) and field and field[0] == name and len(field) == 2:
            return field[1] if isinstance(field[1], str) else None
    return None
