"""Conservative lexical and role-schema checks for NOEMA-SX/0.2 bodies.

The registry is data, not ontology: it declares accepted symbols and argument
roles for one experimental profile/lexicon only.
"""
from __future__ import annotations

class LexiconValidationError(ValueError):
    pass

def _tag(node):
    return node[0] if isinstance(node, list) and node and isinstance(node[0], str) else None

def _atom(value, label):
    if not isinstance(value, str):
        raise LexiconValidationError(f"{label} must be an atom or nested term")
    return value

def _check_pred(node, entries, path):
    if len(node) < 2:
        raise LexiconValidationError(f"{path}: pred requires a function name")
    name = _atom(node[1], f"{path}.function")
    functions = entries.get("functions", {})
    if name not in functions:
        raise LexiconValidationError(f"{path}: undeclared function: {name}")
    schema = functions[name]["roles"]
    supplied = {}
    for field in node[2:]:
        role = _tag(field)
        if role is None:
            raise LexiconValidationError(f"{path}: predicate arguments must be named role records")
        if role not in schema:
            raise LexiconValidationError(f"{path}: undeclared role {role!r} for function {name}")
        if role in supplied:
            raise LexiconValidationError(f"{path}: duplicate role {role!r} for function {name}")
        if len(field) != 2:
            raise LexiconValidationError(f"{path}.{role}: role must have exactly one value")
        supplied[role] = field[1]
        _check_value(field[1], entries, f"{path}.{role}")
    missing = [r for r, mode in schema.items() if mode == "required" and r not in supplied]
    if missing:
        raise LexiconValidationError(f"{path}: function {name} missing role(s): {', '.join(missing)}")

def _check_relation(node, entries, path):
    if len(node) < 2:
        raise LexiconValidationError(f"{path}: rel requires a relation name")
    name = _atom(node[1], f"{path}.relation")
    relations = entries.get("relations", {})
    if name not in relations:
        raise LexiconValidationError(f"{path}: undeclared relation: {name}")
    schema = relations[name]["roles"]
    supplied = {}
    has_role_map = False
    for field in node[2:]:
        role = _tag(field)
        if role == "role_map":
            if has_role_map:
                raise LexiconValidationError(f"{path}: duplicate role_map")
            has_role_map = True
            _check_role_map(field, schema, entries, f"{path}.role_map")
            continue
        if role not in schema:
            raise LexiconValidationError(f"{path}: undeclared role {role!r} for relation {name}")
        if role in supplied:
            raise LexiconValidationError(f"{path}: duplicate role {role!r} for relation {name}")
        if len(field) != 2:
            raise LexiconValidationError(f"{path}.{role}: role must have exactly one value")
        supplied[role] = field[1]
        _check_value(field[1], entries, f"{path}.{role}")
    missing = [r for r, mode in schema.items() if mode == "required" and r not in supplied]
    if missing and not has_role_map:
        raise LexiconValidationError(f"{path}: relation {name} missing role(s): {', '.join(missing)}")

def _check_role_map(node, schema, entries, path):
    if len(node) != 2 or _tag(node[1]) != "alt" or len(node[1]) < 3:
        raise LexiconValidationError(f"{path}: role_map requires alt with at least two maps")
    for index, mapping in enumerate(node[1][1:]):
        if _tag(mapping) != "map":
            raise LexiconValidationError(f"{path}: alternatives must be map records")
        supplied = {}
        for field in mapping[1:]:
            role = _tag(field)
            if role not in schema:
                raise LexiconValidationError(f"{path}: undeclared role {role!r} in map")
            if role in supplied or len(field) != 2:
                raise LexiconValidationError(f"{path}: duplicate or malformed role {role!r} in map")
            supplied[role] = field[1]
            _check_value(field[1], entries, f"{path}.map[{index}].{role}")
        missing = [r for r, mode in schema.items() if mode == "required" and r not in supplied]
        if missing:
            raise LexiconValidationError(f"{path}: map missing required role(s): {', '.join(missing)}")

def _check_value(value, entries, path):
    if isinstance(value, list):
        kind = _tag(value)
        if kind == "pred":
            _check_pred(value, entries, path)
        elif kind == "rel":
            _check_relation(value, entries, path)
        elif kind == "alt":
            if len(value) < 3:
                raise LexiconValidationError(f"{path}: alt requires at least two alternatives")
            for index, item in enumerate(value[1:]):
                _check_value(item, entries, f"{path}.alt[{index}]")
        else:
            raise LexiconValidationError(f"{path}: unsupported semantic constructor: {kind}")
        return
    atom = _atom(value, path)
    if atom.startswith("#"):
        return
    declared = set(entries.get("concepts", [])) | set(entries.get("values", [])) | set(entries.get("scopes", [])) | set(entries.get("builtins", []))
    if atom not in declared:
        raise LexiconValidationError(f"{path}: undeclared lexical atom: {atom}")

def validate_lexicon(frame, registry):
    if not isinstance(registry, dict):
        raise LexiconValidationError("lexicon registry must be an object")
    if registry.get("profile") != "NOEMA-SX/0.2":
        raise LexiconValidationError("lexicon profile mismatch")
    frame_lexicon = next((x for x in frame[1:] if _tag(x) == "lexicon"), None)
    if frame_lexicon is None or len(frame_lexicon) != 2:
        raise LexiconValidationError("frame lexicon field is malformed")
    if frame_lexicon[1] != registry.get("registry_id"):
        raise LexiconValidationError("frame lexicon ID does not match supplied registry")
    entries = registry.get("entries")
    if not isinstance(entries, dict):
        raise LexiconValidationError("registry entries must be an object")
    acts = next((x for x in frame[1:] if _tag(x) == "acts"), None)
    if acts is None:
        raise LexiconValidationError("frame has no acts")
    for act_index, act in enumerate(acts[1:]):
        for field in act[2:]:
            if _tag(field) != "body":
                continue
            for body_index, expression in enumerate(field[1:]):
                kind = _tag(expression)
                path = f"acts[{act_index}].body[{body_index}]"
                if kind == "pred":
                    _check_pred(expression, entries, path)
                elif kind == "rel":
                    _check_relation(expression, entries, path)
                elif kind == "complete":
                    if len(expression) != 2 or expression[1] not in {"yes", "no"}:
                        raise LexiconValidationError(f"{path}: complete must be yes or no")
                else:
                    raise LexiconValidationError(f"{path}: unsupported body expression: {kind}")
    return {"registry_id": registry["registry_id"], "registry_version": registry.get("registry_version"), "expressions_checked": sum(1 for act in acts[1:] for field in act[2:] if _tag(field) == "body" for _ in field[1:])}
