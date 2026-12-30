"""Opt-in bounded GitHub Actions status-to-review-route coherence check."""
import re

import projection_gate as gate

STATE_PROFILE = "NOEMA-CI-ROUTING-STATE/0.1"
RESULT_PROFILE = "NOEMA-CI-ROUTING-CHECK/0.1"
STATE_KEYS = {"profile", "repo", "pr", "head", "run_id", "run_status", "run_conclusion"}
PIN_KEYS = STATE_KEYS - {"profile"}
MAX_STATE_BYTES = 4096
MAX_SAFE_INT = (1 << 53) - 1
REPO = re.compile(r"[A-Za-z0-9_.-]{1,100}/[A-Za-z0-9_.-]{1,100}")
HEAD = re.compile(r"[0-9a-f]{40}")


def _positive_id(value):
    return type(value) is int and 0 < value <= MAX_SAFE_INT


def _state_fields_valid(state):
    return (type(state) is dict and set(state) == STATE_KEYS
            and state["profile"] == STATE_PROFILE
            and type(state["repo"]) is str and REPO.fullmatch(state["repo"]) is not None
            and _positive_id(state["pr"])
            and type(state["head"]) is str and HEAD.fullmatch(state["head"]) is not None
            and _positive_id(state["run_id"]))


def _derive_route(state):
    status, conclusion = state["run_status"], state["run_conclusion"]
    if status in ("queued", "in_progress") and conclusion is None:
        return "WAIT_FOR_CURRENT_HEAD_CI"
    if status == "completed" and conclusion == "failure":
        return "HOLD_CURRENT_HEAD_GATE"
    if status == "completed" and conclusion == "success":
        return "READY_FOR_REVIEW"
    return None


def check_ci_route(reply_raw, contract_raw, expected_contract_sha256, *,
                   ci_state_raw, expected_ci_state_sha256):
    """Check one selected reported workflow run, not source/currentness/authority.

    Both expected pins are supplied separately by the trusted caller. The
    independently selected CI state is a strict, bounded JSON snapshot; the
    existing generic gate and receipt profiles are not changed or upgraded.
    """
    result = {"format": RESULT_PROFILE, "status": "REFUSE", "reason": None,
              "ci_state_pin_matched": False, "ci_state_sha256": None,
              "contract_sha256": None, "reply_sha256": None,
              "derived_decision": None, "gate_result": None,
              "authorization_established": False, "producer_authenticated": False,
              "truth_verified": False}

    def refuse(reason):
        result["reason"] = reason
        return result

    if (type(expected_ci_state_sha256) is not str
            or gate.SHA.fullmatch(expected_ci_state_sha256) is None):
        return refuse("INVALID_EXPECTED_CI_STATE_PIN")
    if type(ci_state_raw) is not bytes or not 0 < len(ci_state_raw) <= MAX_STATE_BYTES:
        return refuse("CI_STATE_SIZE")
    if gate.sha(ci_state_raw) != expected_ci_state_sha256:
        return refuse("CI_STATE_PIN_MISMATCH")
    result["ci_state_pin_matched"] = True
    result["ci_state_sha256"] = expected_ci_state_sha256
    try:
        state = gate.strict(ci_state_raw)
    except (ValueError, TypeError, UnicodeError, OverflowError, RecursionError):
        return refuse("INVALID_CI_STATE_JSON")
    if not _state_fields_valid(state):
        return refuse("INVALID_CI_STATE_FIELDS")
    derived = _derive_route(state)
    if derived is None:
        return refuse("UNSUPPORTED_CI_STATUS_PAIR")
    result["derived_decision"] = derived

    generic = gate.check(reply_raw, contract_raw, expected_contract_sha256)
    result["gate_result"] = generic
    if generic["status"] != "BOUND_MATCH":
        return refuse("GENERIC_GATE_REFUSE")
    # The unchanged gate already checked these exact bytes and separate pin.
    contract = gate.strict(contract_raw)
    expected = contract["expected_projection"]
    result["contract_sha256"] = expected_contract_sha256
    result["reply_sha256"] = gate.sha(reply_raw)
    if "gate_context" in expected:
        return refuse("CI_CONTEXT_UNSUPPORTED")
    snapshot_pins = {key: state[key] for key in PIN_KEYS}
    if not gate.same(expected["pins"], snapshot_pins):
        return refuse("CI_TUPLE_CONTRACT_MISMATCH")
    if expected["decision"] != derived:
        return refuse("CALLER_ROUTE_COHERENCE")
    result["status"] = "POLICY_BOUND_MATCH"
    return result
