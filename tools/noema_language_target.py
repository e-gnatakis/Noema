"""Validation for the representation-independent NOEMA semantic target."""
from __future__ import annotations

import json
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


def _validate_expression(value: Any, path: str) -> None:
    """Validate a canonical predicate expression or an atomic participant/item value."""
    if isinstance(value, str):
        if not value:
            raise ValueError(f"{path} must not be an empty string")
        return
    if not isinstance(value, dict) or set(value) != {"predicate", "roles"}:
        raise ValueError(f"{path} must be a string or an object with exactly predicate and roles")
    if not isinstance(value["predicate"], str) or not value["predicate"]:
        raise ValueError(f"{path}.predicate must be a non-empty string")
    roles = value["roles"]
    if not isinstance(roles, dict) or not roles:
        raise ValueError(f"{path}.roles must be a non-empty object")
    for role, argument in roles.items():
        if not isinstance(role, str) or not role:
            raise ValueError(f"{path}.roles keys must be non-empty strings")
        _validate_expression(argument, f"{path}.roles.{role}")


def _validate_proposition(value: Any, path: str) -> None:
    """Reject flattened role aliases and unrecognized proposition-level fields."""
    if not isinstance(value, dict) or not value:
        raise ValueError(f"{path} must be a non-empty object")
    keys = set(value)
    if keys == {"predicate", "roles"}:
        _validate_expression(value, path)
        return
    if keys == {"relation"}:
        if not isinstance(value["relation"], str) or not value["relation"]:
            raise ValueError(f"{path}.relation must be a non-empty string")
        return
    if keys == {"relation", "roles"}:
        if not isinstance(value["relation"], str) or not value["relation"]:
            raise ValueError(f"{path}.relation must be a non-empty string")
        roles = value["roles"]
        if not isinstance(roles, dict) or not roles:
            raise ValueError(f"{path}.roles must be a non-empty object")
        for role, argument in roles.items():
            if not isinstance(role, str) or not role:
                raise ValueError(f"{path}.roles keys must be non-empty strings")
            _validate_expression(argument, f"{path}.roles.{role}")
        return
    raise ValueError(f"{path} must use canonical predicate/roles or relation/roles fields")


def _validate_open_item(record: dict[str, Any], index: int) -> None:
    alternative_fields = {"status_alternatives", "relation", "preferred_alternative"}
    present = alternative_fields & record.keys()
    if not present:
        return
    if present != alternative_fields:
        missing = alternative_fields - present
        raise ValueError(f"record {index} unresolved alternatives require all fields: {', '.join(sorted(missing))}")

    alternatives = record["status_alternatives"]
    if (
        not isinstance(alternatives, list)
        or len(alternatives) < 2
        or any(not isinstance(value, str) or not value for value in alternatives)
        or len(set(alternatives)) != len(alternatives)
    ):
        raise ValueError(f"record {index} must preserve at least two distinct non-empty status alternatives")

    preferred = record["preferred_alternative"]
    if preferred is not None and preferred not in alternatives:
        raise ValueError(f"record {index} preferred alternative must be null or a listed alternative")

    relation = record["relation"]
    if not isinstance(relation, dict) or set(relation) != {"name", "role_map_alternatives"}:
        raise ValueError(f"record {index} relation must contain exactly name and role_map_alternatives")
    if not isinstance(relation["name"], str) or not relation["name"]:
        raise ValueError(f"record {index} relation.name must be a non-empty string")
    role_maps = relation["role_map_alternatives"]
    if not isinstance(role_maps, list) or len(role_maps) < 2:
        raise ValueError(f"record {index} must preserve at least two role-map alternatives")
    canonical_maps: set[str] = set()
    for map_index, role_map in enumerate(role_maps):
        if not isinstance(role_map, dict) or set(role_map) != {"subject", "object"}:
            raise ValueError(f"record {index} role-map alternative {map_index} must contain exactly subject and object")
        for role in ("subject", "object"):
            _validate_expression(role_map[role], f"record {index}.relation.role_map_alternatives[{map_index}].{role}")
        canonical = json.dumps(
            [role_map["subject"], role_map["object"]],
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        )
        if canonical in canonical_maps:
            raise ValueError(f"record {index} role-map alternatives must be distinct")
        canonical_maps.add(canonical)

    proposition = record["proposition"]
    if proposition != {"relation": relation["name"]}:
        raise ValueError(f"record {index} proposition must identify the same relation by name")


def _optional_identifier(value: Any, path: str) -> str | None:
    """An absent source identifier is null, never a fabricated or shared string sentinel."""
    if value is None:
        return None
    if not isinstance(value, str) or not value:
        raise ValueError(f"{path} must be a non-empty string or null when the source provides no identifier")
    return value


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
        act_id = _optional_identifier(record["act_id"], f"record {index}.act_id")
        speaker = record["speaker"]
        if act_id is not None:
            if act_id in act_ids:
                raise ValueError(f"record {index} has duplicate act_id")
            act_ids.add(act_id)
        if speaker not in participants:
            raise ValueError(f"record {index} speaker is not declared")

        if kind in {"assertion", "open_item"}:
            item = _optional_identifier(record["item"], f"record {index}.item")
            author = record["author"]
            if item is not None and item in items:
                raise ValueError(f"record {index} has duplicate item")
            if author != speaker:
                raise ValueError(f"record {index} authored item must match speaker")
            _validate_proposition(record["proposition"], f"record {index}.proposition")
            if "complete" in record and not isinstance(record["complete"], bool):
                raise ValueError(f"record {index}.complete must be boolean")
            if "relations" in record:
                relations = record["relations"]
                if not isinstance(relations, list) or not relations:
                    raise ValueError(f"record {index}.relations must be a non-empty list")
                for relation_index, relation in enumerate(relations):
                    relation_path = f"record {index}.relations[{relation_index}]"
                    if not isinstance(relation, dict) or set(relation) != {"name", "roles"}:
                        raise ValueError(f"{relation_path} must contain exactly name and roles")
                    if not isinstance(relation["name"], str) or not relation["name"]:
                        raise ValueError(f"{relation_path}.name must be a non-empty string")
                    roles = relation["roles"]
                    if not isinstance(roles, dict) or not roles:
                        raise ValueError(f"{relation_path}.roles must be a non-empty object")
                    for role, argument in roles.items():
                        if not isinstance(role, str) or not role:
                            raise ValueError(f"{relation_path}.roles keys must be non-empty strings")
                        _validate_expression(argument, f"{relation_path}.roles.{role}")
            if item is not None:
                items[item] = author
            if kind == "open_item":
                _validate_open_item(record, index)
        elif kind == "report":
            if record["reporter"] != speaker or not isinstance(record["item"], str) or record["item"] not in items:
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
            if act_id is not None:
                requests[act_id] = (speaker, recipient)
        elif kind == "reply":
            recipient = record["recipient"]
            if recipient not in participants or recipient == speaker:
                raise ValueError(f"record {index} has invalid reply recipient")
            parent_id = _optional_identifier(record["in_reply_to"], f"record {index}.in_reply_to")
            if parent_id is not None:
                parent = requests.get(parent_id)
                if parent != (recipient, speaker):
                    raise ValueError(f"record {index} reply does not match an earlier request's participants")
            if record["status"] not in {"complete", "partial", "unable"}:
                raise ValueError(f"record {index} has invalid reply status")

    return {"profile": PROFILE, "participants": len(participants), "records": len(records), "valid": True}
