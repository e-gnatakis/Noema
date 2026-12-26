"""Bounded premise-revalidation obligation guard over source-literal guard 01."""
import argparse
import importlib.util
import json
from pathlib import Path
import re
import sys

_spec = importlib.util.spec_from_file_location(
    "_premise_literal01", Path(__file__).resolve().parents[1] /
    "source-literal-guard-01" / "literal_guard.py")
g = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = g
_spec.loader.exec_module(g)

PROFILE = "NOEMA-PREMISE-REVALIDATION/0.1"
RESULT = "NOEMA-PREMISE-REVALIDATION-RESULT/0.1"
ID = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,63}")
GIT_SHA = re.compile(r"[0-9a-f]{40}")
MAX_PREMISES = 16


def require(ok, message="malformed revalidation input"):
    if not ok:
        raise ValueError(message)


def closed(value, fields):
    require(type(value) is dict and set(value) == set(fields))


def ident(value):
    require(type(value) is str and ID.fullmatch(value))


def pin(value):
    require(type(value) is str and g.SHA.fullmatch(value))


def commit(value):
    require(type(value) is str and GIT_SHA.fullmatch(value))


def premises(value):
    require(type(value) is list and 1 <= len(value) <= MAX_PREMISES)
    out = {}
    for p in value:
        closed(p, ("id", "value"))
        ident(p["id"])
        require(p["id"] not in out)
        # A premise ID has an independent caller-declared literal meaning.
        g.exact_tree(p["value"])
        require(p["value"] is not None)
        out[p["id"]] = p["value"]
    return out


def expression(value, known=None):
    closed(value, ("id", "text", "sha256", "requires"))
    ident(value["id"])
    pin(value["sha256"])
    require(type(value["text"]) is str and 0 < len(value["text"].encode("utf-8")) <= 4096)
    require(g.digest(value["text"].encode("utf-8")) == value["sha256"],
            "expression text pin mismatch")
    ids = value["requires"]
    require(type(ids) is list and len(ids) <= MAX_PREMISES)
    for name in ids:
        ident(name)
    require(len(set(ids)) == len(ids))
    if known is not None:
        require(set(ids) <= set(known), "expression premise not present")


def path(value):
    require(type(value) is list and 1 <= len(value) <= g.MAX_PATH)
    require(all((type(k) is str and len(k.encode("utf-8")) <= 256) or
                (type(k) is int and 0 <= k < g.MAX_NODES) for k in value))


def validate_prior(prior):
    closed(prior, ("state_id", "premises", "expression", "historical_artifacts"))
    ident(prior["state_id"])
    old = premises(prior["premises"])
    expression(prior["expression"], old)
    a = prior["historical_artifacts"]
    closed(a, ("source_commit", "metadata_sha256", "report_sha256", "replay_sha256", "status"))
    commit(a["source_commit"])
    for k in ("metadata_sha256", "report_sha256", "replay_sha256"):
        pin(a[k])
    # This profile records a historical proposal, not an accepted proof.
    require(a["status"] == "HISTORICAL_PROPOSAL")
    return old


def validate_contract(contract):
    closed(contract, ("profile", "prior_state_sha256", "next_state_id", "next_premises",
                      "next_expression", "literal_task_sha256", "result_binding"))
    require(contract["profile"] == PROFILE)
    pin(contract["prior_state_sha256"])
    ident(contract["next_state_id"])
    pin(contract["literal_task_sha256"])
    new = premises(contract["next_premises"])
    expression(contract["next_expression"], new)
    r = contract["result_binding"]
    closed(r, ("metadata_role", "report_role", "source_commit", "metadata_sha256",
               "report_sha256", "expression_path", "omitted_premises_path",
               "added_premise_paths", "report_metadata_sha256_path", "outcome_path",
               "outcome", "result_checks"))
    ident(r["metadata_role"])
    ident(r["report_role"])
    require(r["metadata_role"] != r["report_role"])
    commit(r["source_commit"])
    pin(r["metadata_sha256"])
    pin(r["report_sha256"])
    for k in ("expression_path", "omitted_premises_path", "report_metadata_sha256_path",
              "outcome_path"):
        path(r[k])
    require(type(r["outcome"]) is str and r["outcome"] in ("ACCEPTED", "REJECTED", "INCONCLUSIVE"))
    additions = r["added_premise_paths"]
    require(type(additions) is list and len(additions) <= MAX_PREMISES)
    seen_ids, seen_paths = set(), set()
    for a in additions:
        closed(a, ("premise_id", "path"))
        ident(a["premise_id"])
        path(a["path"])
        require(a["premise_id"] in new and a["premise_id"] not in seen_ids and
                tuple(a["path"]) not in seen_paths)
        seen_ids.add(a["premise_id"])
        seen_paths.add(tuple(a["path"]))
    checks = r["result_checks"]
    require(type(checks) is list and 1 <= len(checks) <= g.MAX_CHECKS)
    seen = set()
    for a in checks:
        closed(a, ("path", "value"))
        path(a["path"])
        require(tuple(a["path"]) not in seen)
        seen.add(tuple(a["path"]))
        g.exact_tree(a["value"])
    return new


def dependency_delta(prior, old, contract, new):
    # Reusing a premise ID with changed literal would disguise a new premise.
    require(contract["next_state_id"] != prior["state_id"],
            "next state must be distinct")
    require(all(g.exact_equal(old[k], new[k]) for k in old.keys() & new.keys()),
            "retained premise meaning changed")
    removed = [p["id"] for p in prior["premises"] if p["id"] not in new]
    added = [p["id"] for p in contract["next_premises"] if p["id"] not in old]
    lost = [k for k in prior["expression"]["requires"] if k in removed]
    # This bounded guard only handles explicitly lost required dependencies.
    require(bool(lost), "no lost required premise in contract")
    nxt = contract["next_expression"]
    prev = prior["expression"]
    require(nxt["id"] != prev["id"] and nxt["sha256"] != prev["sha256"],
            "contract reuses invalidated expression")
    r = contract["result_binding"]
    prev_art = prior["historical_artifacts"]
    require(r["metadata_sha256"] != prev_art["metadata_sha256"] and
            r["report_sha256"] != prev_art["report_sha256"] and
            r["source_commit"] != prev_art["source_commit"],
            "contract reuses historical artifact pin")
    require({a["premise_id"] for a in r["added_premise_paths"]} == set(added),
            "added premise source coverage mismatch")
    return removed, added, lost


def validate_proposal(p):
    closed(p, ("predecessor_sha256", "next_state_id", "premises", "premise_set_sha256",
               "expression", "validation_state", "result", "blocker", "truth_verified",
               "authorization_established", "canonical_promotion_authorized"))
    pin(p["predecessor_sha256"])
    ident(p["next_state_id"])
    premises(p["premises"])
    pin(p["premise_set_sha256"])
    if p["expression"] is not None:
        # Applicability is checked explicitly against the frozen next expression,
        # not inferred from a new expression's claimed dependency list.
        expression(p["expression"])
    require(type(p["validation_state"]) is str and
            p["validation_state"] in ("REVALIDATED", "NOT_RUN", "BLOCKED"))
    if p["result"] is not None:
        closed(p["result"], ("metadata_sha256", "report_sha256", "outcome"))
        pin(p["result"]["metadata_sha256"])
        pin(p["result"]["report_sha256"])
        require(type(p["result"]["outcome"]) is str)
    if p["blocker"] is not None:
        require(type(p["blocker"]) is str and bool(p["blocker"].strip()) and
                0 < len(p["blocker"].encode("utf-8")) <= 1024)
    for k in ("truth_verified", "authorization_established", "canonical_promotion_authorized"):
        require(type(p[k]) is bool)


def answer(status, lost, errors=(), literal=None, recorded_state=None, blocker=None):
    return {"format": RESULT, "transition_status": status, "invalidated_premise_ids": lost,
            "errors": list(errors), "literal_result": literal,
            "recorded_validation_state": recorded_state, "declared_blocker": blocker,
            "truth_verified": False, "source_identity_authenticated": False,
            "authorization_established": False, "canonical_promotion_authorized": False}


def literal_binding_ok(task, contract, old, new, removed):
    """Check that the separately frozen literal task actually covers this obligation."""
    closed(task, ("prior", "append", "role_contract", "literal_contract"))
    lc = task["literal_contract"]
    g.validate_contract(task["role_contract"], lc)
    r = contract["result_binding"]
    metadata, report = r["metadata_role"], r["report_role"]
    sources = {s["role"]: s for s in lc["sources"]}
    if (metadata not in sources or report not in sources or
            sources[metadata]["sha256"] != r["metadata_sha256"] or
            sources[report]["sha256"] != r["report_sha256"]):
        return False

    # These are caller-declared exact literal bindings, never algebraic inference.
    required = [(metadata, r["expression_path"], contract["next_expression"]["text"]),
                (metadata, r["omitted_premises_path"], [old[k] for k in removed]),
                (report, r["report_metadata_sha256_path"], r["metadata_sha256"]),
                (report, r["outcome_path"], r["outcome"])]
    required.extend((metadata, a["path"], new[a["premise_id"]])
                    for a in r["added_premise_paths"])
    required.extend((report, a["path"], a["value"]) for a in r["result_checks"])
    supplied = [(b["source_role"], c["path"], c["value"])
                for b in lc["bindings"] for c in b["checks"]]
    return all(any(role == srole and g.exact_equal(p, sp) and g.exact_equal(v, sv)
                   for srole, sp, sv in supplied) for role, p, v in required)


def check_transition(prior, proposal, contract, literal_task, raw_sources):
    """Only trusted, independently frozen declarations and raw bytes are checked.

    REVALIDATED_REPORTED denotes a matched fresh report under declared changed
    dependencies; its recorded outcome may be INCONCLUSIVE. OPEN is an
    unresolved obligation, never an accepted result. No proof/truth inferred.
    """
    new = validate_contract(contract)
    old = validate_prior(prior)
    validate_proposal(proposal)
    if (g.canonical_digest(prior) != contract["prior_state_sha256"] or
            proposal["predecessor_sha256"] != contract["prior_state_sha256"]):
        return answer("REFUSE", [], ["PRIOR_STATE_MISMATCH"])
    removed, added, lost = dependency_delta(prior, old, contract, new)
    if any(proposal[k] is True for k in
           ("truth_verified", "authorization_established", "canonical_promotion_authorized")):
        return answer("REFUSE", lost, ["AUTHORITY_CLAIM_REFUSED"])
    if (proposal["next_state_id"] != contract["next_state_id"] or
            not g.exact_equal(proposal["premises"], contract["next_premises"]) or
            proposal["premise_set_sha256"] != g.canonical_digest(contract["next_premises"])):
        return answer("REFUSE", lost, ["PREMISE_TRANSITION_MISMATCH"])
    if (proposal["expression"] is not None and
            not g.exact_equal(proposal["expression"], contract["next_expression"])):
        return answer("REFUSE", lost, ["INVALIDATED_OR_UNEXPECTED_EXPRESSION"])
    state = proposal["validation_state"]
    if state in ("NOT_RUN", "BLOCKED"):
        if (proposal["result"] is not None or literal_task is not None or raw_sources != {} or
                (state == "NOT_RUN" and proposal["blocker"] is not None) or
                (state == "BLOCKED" and not proposal["blocker"])):
            return answer("REFUSE", lost, ["OPEN_STATE_INCONSISTENT"])
        return answer("OPEN", lost, recorded_state=state, blocker=proposal["blocker"])
    if proposal["expression"] is None or proposal["blocker"] is not None:
        return answer("REFUSE", lost, ["NEW_EXPRESSION_REQUIRED"])
    binding = contract["result_binding"]
    expected = {k: binding[k] for k in ("metadata_sha256", "report_sha256", "outcome")}
    if not g.exact_equal(proposal["result"], expected):
        return answer("REFUSE", lost, ["FRESH_RESULT_PIN_MISMATCH"])
    if literal_task is None:
        return answer("REFUSE", lost, ["LITERAL_TASK_REQUIRED"])
    g.exact_tree(literal_task)
    if g.canonical_digest(literal_task) != contract["literal_task_sha256"]:
        return answer("REFUSE", lost, ["LITERAL_TASK_PIN_MISMATCH"])
    if not literal_binding_ok(literal_task, contract, old, new, removed):
        return answer("REFUSE", lost, ["LITERAL_TASK_OBLIGATION_MISMATCH"])
    literal = g.check_typed(**literal_task, raw_sources=raw_sources)
    if literal["literal_status"] != "MATCH":
        return answer("REFUSE", lost, ["LITERAL_SOURCE_GUARD_REFUSED"], literal)
    return answer("REVALIDATED_REPORTED", lost, literal=literal, recorded_state=state)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", action="append", default=[], metavar="ROLE=FILE")
    args = parser.parse_args()
    try:
        raw = sys.stdin.buffer.read(g.MAX_TASK_BYTES + 1)
        require(len(raw) <= g.MAX_TASK_BYTES, "task input too large")
        task = g.strict_load(raw)
        closed(task, ("prior", "proposal", "contract", "literal_task"))
        # Explicit files only; never dereference a URL or unknown role.
        validate_contract(task["contract"])
        validate_prior(task["prior"])
        validate_proposal(task["proposal"])
        # If the transport is open, it must not read any evidence.
        require(task["proposal"]["validation_state"] == "REVALIDATED" or not args.source,
                "open transition must not read source paths")
        declared = set()
        if task["literal_task"] is not None:
            g.closed(task["literal_task"], ("prior", "append", "role_contract", "literal_contract"))
            g.validate_contract(task["literal_task"]["role_contract"], task["literal_task"]["literal_contract"])
            declared = {s["role"] for s in task["literal_task"]["literal_contract"]["sources"]}
        sources = {}
        for item in args.source:
            require("=" in item)
            key, local = item.split("=", 1)
            require(key in declared and key not in sources and bool(local))
            with Path(local).open("rb") as f:
                sources[key] = f.read(g.MAX_SOURCE_BYTES + 1)
        out = check_transition(**task, raw_sources=sources)
    except (ValueError, UnicodeError, RecursionError, OverflowError, OSError):
        print("premise revalidation input error", file=sys.stderr)
        return 2
    print(json.dumps(out, ensure_ascii=False, sort_keys=True, separators=(",", ":")))
    return {"REVALIDATED_REPORTED": 0, "OPEN": 3, "REFUSE": 2}[out["transition_status"]]


if __name__ == "__main__":
    raise SystemExit(main())
