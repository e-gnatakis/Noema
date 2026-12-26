"""Bounded carrier-neutral source-literal guard; no fetching or authority."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

_spec = importlib.util.spec_from_file_location(
    "_literal_role02", Path(__file__).resolve().parents[1] /
    "task-role-contract-02" / "task_role_contract.py")
role02 = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = role02
_spec.loader.exec_module(role02)

PROFILE = "NOEMA-SOURCE-LITERAL-GUARD/0.1"
RESULT = "NOEMA-SOURCE-LITERAL-GUARD-RESULT/0.1"
MAX_SOURCE_BYTES = 1 << 20
MAX_TASK_BYTES = 2 * role02.discourse.MAX_TRANSCRIPT + (1 << 20)
MAX_SOURCES = 16
MAX_BINDINGS = 32
MAX_CHECKS = 16
MAX_PATH = 16
MAX_DEPTH = 32
MAX_NODES = 100000
SHA = re.compile(r"[0-9a-f]{64}")


def require(ok, message="malformed literal contract"):
    if not ok:
        raise ValueError(message)


def closed(value, fields):
    require(type(value) is dict and set(value) == set(fields))


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical_digest(value):
    return digest(json.dumps(value, ensure_ascii=False, sort_keys=True,
                             separators=(",", ":"), allow_nan=False).encode("utf-8"))


def exact_tree(value):
    """Integer-only exact JSON subset, bounded independently of source byte size."""
    budget = MAX_NODES
    stack = [(value, 0)]
    while stack:
        item, depth = stack.pop()
        budget -= 1
        require(budget >= 0 and depth <= MAX_DEPTH, "JSON tree limit")
        if type(item) is dict:
            budget -= len(item)
            require(budget >= 0, "JSON tree limit")
            for key, child in item.items():
                require(type(key) is str, "non-string JSON object key")
                key.encode("utf-8")
                stack.append((child, depth + 1))
        elif type(item) is list:
            stack.extend((child, depth + 1) for child in item)
        elif type(item) is str:
            item.encode("utf-8")
        else:
            require(item is None or type(item) in (bool, int), "unsupported JSON value")
    return value


def strict_load(raw):
    require(type(raw) is bytes, "raw JSON bytes required")
    def pairs(items):
        out = {}
        for key, value in items:
            require(key not in out, "duplicate JSON key")
            out[key] = value
        return out
    def forbidden(_):
        raise ValueError("non-integer/nonfinite JSON number")
    return exact_tree(json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
                                 parse_float=forbidden, parse_constant=forbidden))


def exact_equal(a, b):
    if type(a) is not type(b):
        return False
    if type(a) is dict:
        return set(a) == set(b) and all(exact_equal(a[k], b[k]) for k in a)
    if type(a) is list:
        return len(a) == len(b) and all(exact_equal(x, y) for x, y in zip(a, b))
    return a == b


def statement_selector(statement):
    require(type(statement) is dict)
    if statement.get("kind") == "fact":
        closed(statement, ("kind", "predicate", "subject", "polarity"))
        require(statement["polarity"] in ("affirm", "deny"))
        return {k: v for k, v in statement.items() if k != "polarity"}
    require(statement.get("kind") == "count")
    closed(statement, ("kind", "metric", "passed", "total", "unit"))
    require(type(statement["passed"]) is int and type(statement["total"]) is int
            and 0 <= statement["passed"] <= statement["total"])
    return {k: v for k, v in statement.items() if k not in ("passed", "total")}


def validate_contract(role_contract, literal):
    # Existing role contract is independently supplied, unchanged.
    role02.validate_contract(role_contract)
    closed(literal, ("profile", "role_contract_sha256", "sources", "bindings"))
    require(literal["profile"] == PROFILE)
    require(type(literal["role_contract_sha256"]) is str and
            SHA.fullmatch(literal["role_contract_sha256"]) and
            literal["role_contract_sha256"] == canonical_digest(role_contract),
            "literal contract role pin mismatch")
    rules = {r["role"]: r for r in role_contract["roles"]}
    sources = literal["sources"]
    require(type(sources) is list and 1 <= len(sources) <= MAX_SOURCES)
    seen_sources = set()
    for source in sources:
        closed(source, ("role", "url", "sha256", "size_bytes"))
        name = source["role"]
        require(type(name) is str and name not in seen_sources and
                name in rules and rules[name]["type"] == "source")
        require(source["url"] == rules[name]["equals"]["url"])
        require(type(source["sha256"]) is str and SHA.fullmatch(source["sha256"]))
        require(type(source["size_bytes"]) is int and 0 < source["size_bytes"] <= MAX_SOURCE_BYTES)
        seen_sources.add(name)

    bindings = literal["bindings"]
    require(type(bindings) is list and 1 <= len(bindings) <= MAX_BINDINGS)
    seen_bindings, used_sources = set(), set()
    for binding in bindings:
        closed(binding, ("claim_role", "source_role", "statement", "checks"))
        claim, source = binding["claim_role"], binding["source_role"]
        require(type(claim) is str and type(source) is str)
        require((claim, source) not in seen_bindings)
        require(claim in rules and rules[claim]["type"] == "claim" and
                rules[claim]["origin"] == "new")
        require(source in seen_sources and source in rules[claim]["refs"]["evidence"])
        exact_tree(binding["statement"])
        require(exact_equal(statement_selector(binding["statement"]),
                            rules[claim]["equals"]["statement"]))
        checks = binding["checks"]
        require(type(checks) is list and 1 <= len(checks) <= MAX_CHECKS)
        paths = set()
        for check in checks:
            closed(check, ("path", "value"))
            path = check["path"]
            require(type(path) is list and 1 <= len(path) <= MAX_PATH)
            for segment in path:
                require((type(segment) is str and len(segment.encode("utf-8")) <= 256) or
                        (type(segment) is int and 0 <= segment < MAX_NODES))
            require(tuple(path) not in paths)
            paths.add(tuple(path))
            exact_tree(check["value"])
        seen_bindings.add((claim, source))
        used_sources.add(source)
    require(used_sources == seen_sources, "unused source contract")


def path_value(value, path):
    for segment in path:
        if type(segment) is int:
            require(type(value) is list, "path type mismatch")
        else:
            require(type(value) is dict, "path type mismatch")
        value = value[segment]
    return value


def result(role_check, status, errors):
    return {"format": RESULT, "role_check": role_check, "literal_status": status,
            "errors": errors, "truth_verified": False,
            "source_identity_authenticated": False, "authorization_established": False}


def check_typed(prior, append, role_contract, literal_contract, raw_sources):
    """Return separate unchanged role outcome and literal-only outcome.

    Caller owns both frozen contracts and raw sources; no path lookup/network here.
    Scope: only requested source paths and output statements, not semantic proof.
    """
    validate_contract(role_contract, literal_contract)
    role = role02.check_typed_append(prior, append, role_contract)
    if not role["contract_valid"]:
        return result(role, "NOT_RUN", [])
    require(type(raw_sources) is dict and all(type(k) is str for k in raw_sources),
            "source body map required")
    declared = {s["role"] for s in literal_contract["sources"]}
    errors = [{"code": "UNEXPECTED_SOURCE", "source_role": k}
              for k in sorted(set(raw_sources) - declared)]
    parsed = {}
    for source in literal_contract["sources"]:
        name = source["role"]
        if name not in raw_sources:
            errors.append({"code": "SOURCE_MISSING", "source_role": name})
            continue
        raw = raw_sources[name]
        if (type(raw) is not bytes or len(raw) != source["size_bytes"] or
                digest(raw) != source["sha256"]):
            errors.append({"code": "SOURCE_PIN_MISMATCH", "source_role": name})
            continue
        try:
            parsed[name] = strict_load(raw)
        except (ValueError, UnicodeError, RecursionError, OverflowError):
            errors.append({"code": "SOURCE_PARSE_INVALID", "source_role": name})
    if errors:
        return result(role, "REFUSE", errors)

    records = {r["id"]: r for r in append}
    ids = role["role_bindings"]
    for binding in literal_contract["bindings"]:
        claim, source = binding["claim_role"], binding["source_role"]
        record = records[ids[claim]]
        if (ids[source] not in record["evidence"] or
                not exact_equal(record["statement"], binding["statement"])):
            errors.append({"code": "OUTPUT_LITERAL_MISMATCH",
                           "claim_role": claim, "source_role": source})
            continue
        for check in binding["checks"]:
            try:
                match = exact_equal(path_value(parsed[source], check["path"]), check["value"])
            except (ValueError, KeyError, IndexError, TypeError):
                match = False
            if not match:
                errors.append({"code": "SOURCE_LITERAL_MISMATCH", "claim_role": claim,
                               "source_role": source, "path": check["path"]})
    return result(role, "REFUSE" if errors else "MATCH", errors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", action="append", default=[], metavar="ROLE=FILE",
                        help="explicit local raw JSON source path (repeat)")
    args = parser.parse_args()
    try:
        # CLI deliberately reads only explicit caller paths, never follows URLs.
        raw_task = sys.stdin.buffer.read(MAX_TASK_BYTES + 1)
        require(len(raw_task) <= MAX_TASK_BYTES, "task input too large")
        task = strict_load(raw_task)
        closed(task, ("prior", "append", "role_contract", "literal_contract"))
        validate_contract(task["role_contract"], task["literal_contract"])
        declared = {s["role"] for s in task["literal_contract"]["sources"]}
        sources = {}
        for item in args.source:
            require("=" in item, "source argument shape")
            key, path = item.split("=", 1)
            require(key in declared and key not in sources and path, "source argument role")
            # Refuse unknown roles before opening paths. Bound reads even on large files.
            with Path(path).open("rb") as f:
                sources[key] = f.read(MAX_SOURCE_BYTES + 1)
        answer = check_typed(**task, raw_sources=sources)
    except (ValueError, UnicodeError, RecursionError, OverflowError, OSError):
        print("literal guard input error", file=sys.stderr)
        return 2
    print(json.dumps(answer, ensure_ascii=False, sort_keys=True, separators=(",", ":")))
    return 0 if answer["literal_status"] == "MATCH" else 2


if __name__ == "__main__":
    raise SystemExit(main())
