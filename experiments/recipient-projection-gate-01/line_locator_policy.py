"""Opt-in single-source, LF-line byte locator coherence; not claim validation."""
from hashlib import sha1
import re

import projection_gate as gate

STATE_PROFILE = "NOEMA-LINE-LOCATOR-STATE/0.1"
RESULT_PROFILE = "NOEMA-LINE-LOCATOR-CHECK/0.1"
LOCATOR_KEYS = {"claim_id", "source_url", "source_blob_sha1", "source_sha256",
                "line_start", "line_end", "excerpt_sha256"}
STATE_KEYS = LOCATOR_KEYS | {"profile"}
MAX_STATE_BYTES = 4096
MAX_SOURCE_BYTES = 1_000_000
MAX_LINE_COUNT = 100
GIT_BLOB_SHA = re.compile(r"[0-9a-f]{40}")


def git_blob_sha1(raw):
    """Git's blob object identifier, not an identity or security assertion."""
    header = b"blob " + str(len(raw)).encode("ascii") + b"\0"
    return sha1(header + raw, usedforsecurity=False).hexdigest()


def _fields_valid(state):
    if (type(state) is not dict or set(state) != STATE_KEYS
            or state["profile"] != STATE_PROFILE
            or type(state["source_blob_sha1"]) is not str
            or GIT_BLOB_SHA.fullmatch(state["source_blob_sha1"]) is None
            or any(type(state[k]) is not str or gate.SHA.fullmatch(state[k]) is None
                   for k in ("source_sha256", "excerpt_sha256"))
            or any(type(state[k]) is not int for k in ("line_start", "line_end"))):
        return False
    try:
        # Keep the existing identifier and whole-document URL grammar unchanged.
        gate.atom(state["claim_id"])
        gate.atom(state["source_url"])
        gate.discourse.lex.ident(state["claim_id"])
        gate.discourse.lex.url(state["source_url"])
    except (ValueError, TypeError, UnicodeError, OverflowError):
        return False
    return True


def _excerpt(raw, start, end):
    """One-based inclusive LF-delimited lines. Preserve every selected byte."""
    if not 1 <= start <= end <= MAX_SOURCE_BYTES or end - start >= MAX_LINE_COUNT:
        return None
    lines = raw.split(b"\n")
    terminated = raw.endswith(b"\n")
    if terminated:
        lines.pop()  # No imaginary line after a terminal LF.
    if end > len(lines):
        return None
    excerpt = b"\n".join(lines[start - 1:end])
    if end < len(lines) or terminated:
        excerpt += b"\n"
    return excerpt


def check_line_locator(reply_raw, contract_raw, expected_contract_sha256, *,
                       locator_state_raw, expected_locator_state_sha256, source_raw):
    """Require the generic request match and one separately pinned locator state.

    The caller independently retains both raw expected pins and selects the
    immutable UTF-8 source bytes. No request-derived path or URL is opened.
    This checks a linked byte range, not whether the excerpt supports a claim.
    """
    result = {"format": RESULT_PROFILE, "status": "REFUSE", "reason": None,
              "locator_state_pin_matched": False, "source_pin_matched": False,
              "excerpt_pin_matched": False, "claim_evidence_link_matched": False,
              "locator_state_sha256": None, "contract_sha256": None,
              "reply_sha256": None, "source_sha256": None, "excerpt_sha256": None,
              "gate_result": None, "authorization_established": False,
              "producer_authenticated": False, "source_identity_authenticated": False,
              "truth_verified": False}

    def refuse(reason):
        result["reason"] = reason
        return result

    generic = gate.check(reply_raw, contract_raw, expected_contract_sha256)
    result["gate_result"] = generic
    if generic["status"] != "BOUND_MATCH":
        return refuse("GENERIC_GATE_REFUSE")
    result["contract_sha256"] = expected_contract_sha256
    result["reply_sha256"] = gate.sha(reply_raw)
    if (type(expected_locator_state_sha256) is not str
            or gate.SHA.fullmatch(expected_locator_state_sha256) is None):
        return refuse("INVALID_EXPECTED_LOCATOR_STATE_PIN")
    if type(locator_state_raw) is not bytes or not 0 < len(locator_state_raw) <= MAX_STATE_BYTES:
        return refuse("LOCATOR_STATE_SIZE")
    if gate.sha(locator_state_raw) != expected_locator_state_sha256:
        return refuse("LOCATOR_STATE_PIN_MISMATCH")
    result["locator_state_pin_matched"] = True
    result["locator_state_sha256"] = expected_locator_state_sha256
    try:
        state = gate.strict(locator_state_raw)
    except (ValueError, TypeError, UnicodeError, OverflowError, RecursionError):
        return refuse("INVALID_LOCATOR_STATE_JSON")
    if not _fields_valid(state):
        return refuse("INVALID_LOCATOR_STATE_FIELDS")

    # Generic gate verified these exact immutable bytes and the expected pin.
    expected = gate.strict(contract_raw)["expected_projection"]
    context = expected.get("gate_context")
    if (type(context) is not dict or set(context) != {"evidence_locator"}
            or type(context["evidence_locator"]) is not dict
            or set(context["evidence_locator"]) != LOCATOR_KEYS):
        return refuse("LOCATOR_CONTEXT_SHAPE")
    locator = context["evidence_locator"]
    if not gate.same(locator, {k: state[k] for k in LOCATOR_KEYS}):
        return refuse("LOCATOR_STATE_CONTRACT_MISMATCH")
    claims = [c for c in expected["claims"] if c["id"] == state["claim_id"]]
    if len(claims) != 1 or state["source_url"] not in claims[0]["evidence"]:
        return refuse("CLAIM_EVIDENCE_BINDING")
    result["claim_evidence_link_matched"] = True

    if type(source_raw) is not bytes or not 0 < len(source_raw) <= MAX_SOURCE_BYTES:
        return refuse("SOURCE_SIZE")
    if (gate.sha(source_raw) != state["source_sha256"]
            or git_blob_sha1(source_raw) != state["source_blob_sha1"]):
        return refuse("SOURCE_PIN_MISMATCH")
    result["source_pin_matched"] = True
    result["source_sha256"] = state["source_sha256"]
    try:
        source_raw.decode("utf-8")
    except UnicodeError:
        return refuse("SOURCE_NOT_UTF8")
    excerpt = _excerpt(source_raw, state["line_start"], state["line_end"])
    if excerpt is None:
        return refuse("LINE_RANGE")
    if gate.sha(excerpt) != state["excerpt_sha256"]:
        return refuse("EXCERPT_DIGEST_MISMATCH")
    result["excerpt_pin_matched"] = True
    result["excerpt_sha256"] = state["excerpt_sha256"]
    result["status"] = "LOCATOR_BOUND_MATCH"
    return result
