"""Research-only typed-expression validator for NOEMA Run 002.

This module validates a deliberately small experimental structural contract.
It does not establish semantic equivalence or define public NOEMA syntax.
"""
from __future__ import annotations

import math
from typing import Any

MAX_NESTING_DEPTH = 12

# Exact role sets are intentionally narrow and pilot-specific.
PREDICATE_ROLES = {
    "reduce": {"required": {"theme"}, "optional": {"scope"}},
    "magnitude": {"required": {"theme", "value"}, "optional": set()},
    "ran": {"required": {"experiment", "run"}, "optional": set()},
    "alarm": {"required": {"type"}, "optional": set()},
}

NODE_FIELDS = {
    "proposition": {"kind", "predicate", "roles"},
    "event_description": {"kind", "satisfies"},
    "observation_act_description": {"kind", "observer", "observed", "scope"},
    "communicative_act": {"kind", "act", "speaker", "content", "complete"},
    "open_item": {"kind", "speaker", "content", "truth_alternatives", "preferred_alternative"},
    "causal_relation": {"kind", "cause", "effect"},
    "item_reference": {"kind", "id"},
    "quantity": {"kind", "value", "unit"},
    "concept": {"kind", "value"},
}


def _nonempty_string(value: Any, path: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{path} must be a non-empty string")
    return value


def _object(value: Any, path: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{path} must be an object")
    return value


def _exact_fields(node: dict[str, Any], required: set[str], optional: set[str], path: str) -> None:
    keys = set(node)
    missing = required - keys
    extra = keys - required - optional
    if missing:
        raise ValueError(f"{path} missing fields: {', '.join(sorted(missing))}")
    if extra:
        raise ValueError(f"{path} has unsupported fields: {', '.join(sorted(extra))}")


def _validate_role_value(value: Any, path: str, depth: int, allowed: set[str]) -> None:
    if isinstance(value, str):
        _nonempty_string(value, path)
        return
    if not isinstance(value, dict):
        raise ValueError(f"{path} must be a non-empty string or supported typed expression")
    kind = value.get("kind")
    if kind not in allowed:
        raise ValueError(f"{path} has unsupported role-value kind: {kind!r}")
    _validate_node(value, path, depth + 1, expected=kind)


def _validate_proposition(value: Any, path: str, depth: int) -> None:
    node = _object(value, path)
    _exact_fields(node, {"kind", "predicate", "roles"}, set(), path)
    if node["kind"] != "proposition":
        raise ValueError(f"{path}.kind must be 'proposition'")
    predicate = _nonempty_string(node["predicate"], f"{path}.predicate")
    if predicate not in PREDICATE_ROLES:
        raise ValueError(f"{path}.predicate is not supported by this pilot: {predicate}")
    roles = _object(node["roles"], f"{path}.roles")
    if not roles:
        raise ValueError(f"{path}.roles must not be empty")
    for role in roles:
        _nonempty_string(role, f"{path}.roles key")
    contract = PREDICATE_ROLES[predicate]
    missing = contract["required"] - set(roles)
    extra = set(roles) - contract["required"] - contract["optional"]
    if missing:
        raise ValueError(f"{path}.roles missing required roles: {', '.join(sorted(missing))}")
    if extra:
        raise ValueError(f"{path}.roles has unsupported roles for {predicate}: {', '.join(sorted(extra))}")

    for role, argument in roles.items():
        role_path = f"{path}.roles.{role}"
        if predicate == "reduce":
            if role == "scope":
                _nonempty_string(argument, role_path)
            else:
                _validate_role_value(argument, role_path, depth, {"event_description", "item_reference"})
        elif predicate == "magnitude":
            if role == "theme":
                _validate_role_value(argument, role_path, depth, {"event_description", "item_reference"})
            else:
                _validate_role_value(argument, role_path, depth, {"quantity"})
        elif predicate in {"ran", "alarm"}:
            _nonempty_string(argument, role_path)


def _validate_node(value: Any, path: str, depth: int = 0, expected: str | None = None) -> None:
    if depth > MAX_NESTING_DEPTH:
        raise ValueError(f"{path} exceeds maximum nesting depth {MAX_NESTING_DEPTH}")
    node = _object(value, path)
    kind = node.get("kind")
    if not isinstance(kind, str) or kind not in NODE_FIELDS:
        raise ValueError(f"{path}.kind is unsupported: {kind!r}")
    if expected is not None and kind != expected:
        raise ValueError(f"{path}.kind must be {expected!r}, got {kind!r}")

    optional: set[str] = set()
    required = NODE_FIELDS[kind]
    if kind in {"observation_act_description", "communicative_act"}:
        required = NODE_FIELDS[kind] - ({"scope"} if kind == "observation_act_description" else {"complete"})
        optional = {"scope"} if kind == "observation_act_description" else {"complete"}
    _exact_fields(node, required, optional, path)

    if kind == "proposition":
        _validate_proposition(node, path, depth)
    elif kind == "event_description":
        _validate_proposition(node["satisfies"], f"{path}.satisfies", depth + 1)
    elif kind == "observation_act_description":
        _nonempty_string(node["observer"], f"{path}.observer")
        _validate_node(node["observed"], f"{path}.observed", depth + 1, "event_description")
        if "scope" in node:
            _nonempty_string(node["scope"], f"{path}.scope")
    elif kind == "communicative_act":
        _nonempty_string(node["act"], f"{path}.act")
        _nonempty_string(node["speaker"], f"{path}.speaker")
        _validate_proposition(node["content"], f"{path}.content", depth + 1)
        if "complete" in node and not isinstance(node["complete"], bool):
            raise ValueError(f"{path}.complete must be a JSON boolean")
    elif kind == "open_item":
        _nonempty_string(node["speaker"], f"{path}.speaker")
        _validate_proposition(node["content"], f"{path}.content", depth + 1)
        alternatives = node["truth_alternatives"]
        if not isinstance(alternatives, list) or len(alternatives) < 2:
            raise ValueError(f"{path}.truth_alternatives must contain at least two distinct booleans")
        if any(not isinstance(item, bool) for item in alternatives):
            raise ValueError(f"{path}.truth_alternatives entries must be booleans")
        if len(set(alternatives)) != len(alternatives):
            raise ValueError(f"{path}.truth_alternatives must be distinct")
        preferred = node["preferred_alternative"]
        if preferred is not None and (not isinstance(preferred, bool) or preferred not in alternatives):
            raise ValueError(f"{path}.preferred_alternative must be null or a listed boolean")
    elif kind == "causal_relation":
        cause = _object(node["cause"], f"{path}.cause")
        if cause.get("kind") not in {"event_description", "observation_act_description"}:
            raise ValueError(f"{path}.cause must be an event or observation-act description")
        _validate_node(cause, f"{path}.cause", depth + 1)
        effect = node["effect"]
        if not isinstance(effect, dict) or effect.get("kind") not in {"concept", "event_description"}:
            raise ValueError(f"{path}.effect must be a typed concept or event description")
        _validate_node(effect, f"{path}.effect", depth + 1)
    elif kind == "item_reference":
        _nonempty_string(node["id"], f"{path}.id")
    elif kind == "concept":
        _nonempty_string(node["value"], f"{path}.value")
    elif kind == "quantity":
        number = node["value"]
        if isinstance(number, bool) or not isinstance(number, (int, float)):
            raise ValueError(f"{path}.value must be a finite JSON number (not boolean)")
        if not math.isfinite(number):
            raise ValueError(f"{path}.value must be finite")
        _nonempty_string(node["unit"], f"{path}.unit")


def validate_expression(value: Any) -> dict[str, Any]:
    """Validate one experimental typed expression and return it unchanged."""
    _validate_node(value, "$")
    return value


def validation_summary(value: Any) -> dict[str, Any]:
    """Validate and return a small machine-readable success summary."""
    validate_expression(value)
    return {
        "valid": True,
        "kind": value["kind"],
        "max_nesting_depth": MAX_NESTING_DEPTH,
        "contract": "NOEMA-RUN-002-TYPED-EXPRESSIONS/0.1",
    }
