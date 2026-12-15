"""Validation for the representation-independent NOEMA semantic target."""
from __future__ import annotations

from typing import Any

PROFILE = "NOEMA-SEMANTIC-TARGET/0.1"
ROOT_FIELDS = {"profile", "participants", "records"}
ALLOWED = {
    "assertion": {"type", "act_id", "speaker", "item", "author", "proposition", "complete", "relations"},
    "open_item": {"type", "act_id", "speaker", "item", "author", "proposition", "status_alternatives", "relation", "preferred_alternative"},
    "report": {"type", "act_id", "speaker", "item", "author", "reporter", "endorsement", "verification", "qualification"},
    "adopt": {"type", "act_id", "speaker", "item", "store"},
    "supersede": {"type", "act_id", "speaker", "from", "to", "store", "retain"},
    "request": {"type", "act_id", "speaker", "recipient", "request"},
    "reply": {"type", "act_id", "speaker", "recipient", "in_reply_to", "status"},
}
REQUIRED = {
    "assertion": {"type", "act_id", "speaker", "item", "author", "proposition"},
    "open_item": {"type", "act_id", "speaker", "item", "author", "proposition"},
    "report": {"type", "act_id", "speaker", "item", "author", "reporter", "endorsement", "verification"},
    "adopt": {"type", "act_id", "speaker", "item", "store"},
    "supersede": {"type", "act_id", "speaker", "from", "to", "store", "retain"},
    "request": {"type", "act_id", "speaker", "recipient", "request"},
    "reply": {"type", "act_id", "speaker", "recipient", "in_reply_to", "status"},
}


def validate_target(target: Any) -> dict[str, Any]:
    if not isinstance(target, dict) or target.get("profile") != PROFILE:
        raise ValueError(f"target profile must be {PROFILE}")
    unknown_root_fields = target.keys() - ROOT_FIELDS
    if unknown_root_fields:
        raise ValueError(f"target has unsupported root fields: {', '.join(sorted(unknown_root_fields))}")
    participants = target.get("participants")
    records = target.get("records")
    if not isinstance(participants, list) or not participants or any(not isinstance(p, str) or not p for p in participants):
        raise ValueError("participants must be a non-empty list of non-empty strings")
    if len(set(participants)) != len(participants):
        raise ValueError("participants must be unique")
    if not isinstance(records, list) or not records:
        raise ValueError("records must be a non-empty list")

    items: dict[str, str] = {}
    act_ids: set[str] = set()
    requests: dict[str, tuple[str, str]] = {}
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            raise ValueError(f"record {index} must be an object")
        kind = record.get("type")
        if kind not in REQUIRED:
            raise ValueError(f"record {index} has unsupported type: {kind}")
        missing = REQUIRED[kind] - record.keys()
        if missing:
            raise ValueError(f"record {index} missing fields: {', '.join(sorted(missing))}")
        extra = record.keys() - ALLOWED[kind]
        if extra:
            raise ValueError(f"record {index} has unsupported fields: {', '.join(sorted(extra))}")
        act_id, speaker = record["act_id"], record["speaker"]
        if not isinstance(act_id, str) or not act_id or act_id in act_ids:
            raise ValueError(f"record {index} has invalid or duplicate act_id")
        if speaker not in participants:
            raise ValueError(f"record {index} speaker is not declared")
        act_ids.add(act_id)

        if kind in {"assertion", "open_item"}:
            item, author = record["item"], record["author"]
            if not isinstance(item, str) or not item or item in items:
                raise ValueError(f"record {index} has invalid or duplicate item")
            if author != speaker:
                raise ValueError(f"record {index} authored item must match speaker")
            if not isinstance(record["proposition"], dict) or not record["proposition"]:
                raise ValueError(f"record {index} proposition must be a non-empty object")
            items[item] = author
            if kind == "open_item" and "status_alternatives" in record:
                alternatives = record["status_alternatives"]
                if not isinstance(alternatives, list) or len(alternatives) < 2 or len(set(alternatives)) != len(alternatives):
                    raise ValueError(f"record {index} must preserve at least two distinct status alternatives")
                preferred = record.get("preferred_alternative")
                if preferred is not None and preferred not in alternatives:
                    raise ValueError(f"record {index} preferred alternative must be null or a listed alternative")
                relation = record.get("relation")
                if not isinstance(relation, dict) or not isinstance(relation.get("role_map_alternatives"), list) or len(relation["role_map_alternatives"]) < 2:
                    raise ValueError(f"record {index} must preserve at least two role-map alternatives")
        elif kind == "report":
            if record["reporter"] != speaker or record["item"] not in items:
                raise ValueError(f"record {index} report must identify its reporter and a previously defined item")
            if record["author"] != items[record["item"]]:
                raise ValueError(f"record {index} report changes item authorship")
            if not isinstance(record["endorsement"], bool):
                raise ValueError(f"record {index} endorsement must be boolean")
            if record["verification"] not in {"verified", "unverified", "not_asserted"}:
                raise ValueError(f"record {index} has invalid verification state")
            qualification = record.get("qualification")
            if qualification is not None:
                if not isinstance(qualification, dict) or qualification.get("by") not in items or qualification.get("to") not in items:
                    raise ValueError(f"record {index} qualification must reference defined items")
                if qualification.get("direction") != "qualifier_to_host":
                    raise ValueError(f"record {index} has unsupported qualification direction")
                if qualification.get("type") not in {"evidence_limit", "scope_limit", "claim_limit", "report_fidelity_limit", "not_asserted"}:
                    raise ValueError(f"record {index} has invalid qualification type")
                if qualification.get("modifies") not in {"evidence", "scope", "claim", "report", "not_asserted"}:
                    raise ValueError(f"record {index} has invalid qualification attachment")
        elif kind == "adopt":
            if record["item"] not in items or record["store"] != "local":
                raise ValueError(f"record {index} ADOPT must reference a defined item in a local store")
        elif kind == "supersede":
            if record["from"] not in items or record["to"] not in items or record["retain"] != record["from"] or record["store"] != "local":
                raise ValueError(f"record {index} has invalid local supersede transition")
        elif kind == "request":
            recipient = record["recipient"]
            if recipient not in participants or recipient == speaker or not isinstance(record["request"], dict) or not record["request"]:
                raise ValueError(f"record {index} has invalid request participants or payload")
            requests[act_id] = (speaker, recipient)
        elif kind == "reply":
            recipient = record["recipient"]
            if recipient not in participants or recipient == speaker:
                raise ValueError(f"record {index} has invalid reply recipient")
            parent = requests.get(record["in_reply_to"])
            if parent != (recipient, speaker):
                raise ValueError(f"record {index} reply does not match an earlier request's participants")
            if record["status"] not in {"complete", "partial", "unable"}:
                raise ValueError(f"record {index} has invalid reply status")

    return {"profile": PROFILE, "participants": len(participants), "records": len(records), "valid": True}
