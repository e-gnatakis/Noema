"""Versioned semantic-target validator for the NOEMA Run 002 experiment.

This schema is research-only and intentionally separate from
NOEMA-SEMANTIC-TARGET/0.1. It validates observable semantic records only.
"""
from __future__ import annotations

from typing import Any
from typed_expression_validator import validate_expression

PROFILE = "NOEMA-RUN-002-SEMANTIC-TARGET/0.1"
ROOT_FIELDS = {"profile", "participants", "records"}
RECORD_FIELDS = {
    "assertion": {"type", "act_id", "speaker", "item", "author", "content", "complete"},
    "open_item": {"type", "act_id", "speaker", "item", "author", "content",
                  "truth_alternatives", "preferred_alternative"},
}
REQUIRED_FIELDS = {
    "assertion": {"type", "act_id", "speaker", "item", "author", "content"},
    "open_item": {"type", "act_id", "speaker", "item", "author", "content",
                  "truth_alternatives", "preferred_alternative"},
}
ASSERTION_CONTENT_KINDS = {"proposition", "causal_relation", "observation_act_description"}


def _identifier(value: Any, path: str, *, nullable: bool = False) -> str | None:
    if nullable and value is None:
        return None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{path} must be a non-empty source-provided identifier" +
                         (" or null" if nullable else ""))
    return value



def _item_references(value: Any) -> set[str]:
    """Collect explicit item references without assigning identity to event nodes."""
    found: set[str] = set()
    if isinstance(value, dict):
        if value.get("kind") == "item_reference":
            found.add(value["id"])
        for child in value.values():
            found.update(_item_references(child))
    elif isinstance(value, list):
        for child in value:
            found.update(_item_references(child))
    return found

def validate_run002_target(target: Any) -> dict[str, Any]:
    if not isinstance(target, dict) or set(target) != ROOT_FIELDS:
        raise ValueError("target must contain exactly profile, participants, and records")
    if target["profile"] != PROFILE:
        raise ValueError(f"target profile must be {PROFILE}")
    participants = target["participants"]
    if (not isinstance(participants, list) or not participants
            or any(not isinstance(p, str) or not p.strip() for p in participants)
            or len(participants) != len(set(participants))):
        raise ValueError("participants must be a non-empty list of unique non-empty strings")
    records = target["records"]
    if not isinstance(records, list) or not records:
        raise ValueError("records must be a non-empty ordered list")

    items: set[str] = set()
    act_ids: set[str] = set()
    for index, record in enumerate(records):
        path = f"records[{index}]"
        if not isinstance(record, dict):
            raise ValueError(f"{path} must be an object")
        kind = record.get("type")
        if kind not in REQUIRED_FIELDS:
            raise ValueError(f"{path} has unsupported record type: {kind!r}")
        missing = REQUIRED_FIELDS[kind] - set(record)
        extra = set(record) - RECORD_FIELDS[kind]
        if missing:
            raise ValueError(f"{path} missing fields: {', '.join(sorted(missing))}")
        if extra:
            raise ValueError(f"{path} has unsupported fields: {', '.join(sorted(extra))}")

        act_id = _identifier(record["act_id"], f"{path}.act_id", nullable=True)
        if act_id is not None:
            if act_id in act_ids:
                raise ValueError(f"{path}.act_id is duplicated")
            act_ids.add(act_id)
        speaker = _identifier(record["speaker"], f"{path}.speaker")
        if speaker not in participants:
            raise ValueError(f"{path}.speaker is not a declared participant")
        item = _identifier(record["item"], f"{path}.item")
        if item in items:
            raise ValueError(f"{path}.item is duplicated")
        author = _identifier(record["author"], f"{path}.author")
        if author != speaker:
            raise ValueError(f"{path}.author must equal speaker")

        content = record["content"]
        validate_expression(content)
        unresolved_refs = _item_references(content) - items
        if unresolved_refs:
            raise ValueError(f"{path}.content references undefined or forward item(s): {', '.join(sorted(unresolved_refs))}")
        items.add(item)
        if kind == "assertion":
            if content["kind"] not in ASSERTION_CONTENT_KINDS:
                raise ValueError(f"{path}.content must be proposition, causal_relation, or observation_act_description")
            if "complete" in record and not isinstance(record["complete"], bool):
                raise ValueError(f"{path}.complete must be a strict JSON boolean")
        else:
            if content["kind"] != "proposition":
                raise ValueError(f"{path}.content for open_item must be a proposition")
            alternatives = record["truth_alternatives"]
            if (not isinstance(alternatives, list) or len(alternatives) < 2
                    or any(type(value) is not bool for value in alternatives)
                    or len(set(alternatives)) != len(alternatives)):
                raise ValueError(f"{path}.truth_alternatives must contain at least two distinct booleans")
            preferred = record["preferred_alternative"]
            if preferred is not None and (type(preferred) is not bool or preferred not in alternatives):
                raise ValueError(f"{path}.preferred_alternative must be null or a listed boolean")

    return {"profile": PROFILE, "records": len(records), "valid": True}
