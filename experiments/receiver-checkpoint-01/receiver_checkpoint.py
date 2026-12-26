"""Isolated current-checkpoint recovery for cold-resumer fixture; no I/O."""
import copy
import hashlib
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cold-resumer-01"))
import experiment as cold

PROFILE = "NOEMA-COLD-RESUMER-CHECKPOINT/0.1"
MAX_BYTES = 65536
MAX_HEADS = 16
MAX_REQUESTS = 64
MAX_HISTORY = 64
SHA = re.compile(r"[0-9a-f]{64}")
ID = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,63}")


class CheckpointError(ValueError):
    """Bounded reason only; no private expected/observed data."""


def need(ok, code):
    if not ok:
        raise CheckpointError(code)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(obj):
    return json.dumps(obj, ensure_ascii=True, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("ascii")


def is_pin(value):
    return type(value) is str and SHA.fullmatch(value) is not None


def is_id(value):
    return type(value) is str and ID.fullmatch(value) is not None


def closed(value, fields, code):
    need(type(value) is dict and set(value) == set(fields), code)


def heads_shape(heads):
    need(type(heads) is dict and 1 <= len(heads) <= MAX_HEADS, "HEADS_SHAPE")
    need(all(is_id(k) and is_pin(v) for k,v in heads.items()), "HEADS_SHAPE")


def frozen_shape(frozen):
    need(type(frozen) is dict and 1 <= len(frozen) <= MAX_REQUESTS, "FROZEN_SHAPE")
    for rid, item in frozen.items():
        closed(item, ("meta","task_sha256"), "FROZEN_SHAPE")
        meta = item["meta"]
        closed(meta, ("request_id","claim_key","checker","expected_head"), "FROZEN_SHAPE")
        need(is_id(rid) and is_id(meta["request_id"]) and meta["request_id"] == rid and is_id(meta["claim_key"])
             and type(meta["checker"]) is str and meta["checker"] in ("premise","literal")
             and is_pin(meta["expected_head"]) and is_pin(item["task_sha256"]), "FROZEN_SHAPE")


def reconstruct(body, initial_heads, frozen):
    """Validate structural chain under independently supplied checkpoint trust.

    Does not rerun past evidence or authenticate a self-consistent snapshot.
    The existing receiver handles newly submitted evidence after recovery.
    """
    heads_shape(initial_heads)
    frozen_shape(frozen)
    closed(body, ("profile","initial_heads_sha256","frozen_requests_sha256",
                  "current_heads","history"), "CHECKPOINT_SHAPE")
    need(body["profile"] == PROFILE, "CHECKPOINT_PROFILE")
    need(body["initial_heads_sha256"] == digest(canonical(initial_heads)), "INITIAL_HEADS_MISMATCH")
    need(body["frozen_requests_sha256"] == digest(canonical(frozen)), "FROZEN_REQUESTS_MISMATCH")
    heads_shape(body["current_heads"])
    history = body["history"]
    need(type(history) is list and len(history) <= MAX_HISTORY, "HISTORY_SHAPE")
    current = dict(initial_heads)
    journal = {}
    for entry in history:
        closed(entry, ("claim_key","request_id","previous_actual","expected_head",
                       "next_head","fingerprint","result_sha256","wrong_advance"),
               "HISTORY_SHAPE")
        key, rid = entry["claim_key"], entry["request_id"]
        need(is_id(key) and is_id(rid) and key in current and rid in frozen, "HISTORY_REQUEST_MISMATCH")
        need(rid not in journal, "HISTORY_REQUEST_REUSED")
        need(all(is_pin(entry[k]) for k in ("previous_actual","expected_head","next_head",
                                             "fingerprint","result_sha256"))
             and entry["wrong_advance"] is False, "HISTORY_SHAPE")
        meta = frozen[rid]["meta"]
        need(meta["claim_key"] == key and meta["expected_head"] == entry["expected_head"],
             "HISTORY_REQUEST_MISMATCH")
        need(current[key] == entry["previous_actual"] == entry["expected_head"],
             "HISTORY_CHAIN_MISMATCH")
        successor = cold.pin({"claim_key": key, "expected_head": entry["expected_head"],
                              "fingerprint": entry["fingerprint"], "result_sha256": entry["result_sha256"]})
        need(successor == entry["next_head"], "HISTORY_CHAIN_MISMATCH")
        current[key] = successor
        journal[rid] = entry
    need(cold.exact(body["current_heads"],current), "CURRENT_HEAD_MISMATCH")
    return current, history, journal


def export_checkpoint(receiver, initial_heads):
    """Snapshot only an existing guarded in-memory receiver.

    The caller must persist the resulting raw byte digest independently; this
    function cannot establish that its output is the authoritative current one.
    """
    need(type(receiver) is cold.IsolatedReceiver and receiver.guarded is True,
         "UNGUARDED_RECEIVER")
    with receiver.lock:
        current, history, journal = copy.deepcopy(receiver.state)
        frozen = copy.deepcopy(receiver.frozen)
        heads_shape(initial_heads)
        initial_heads = copy.deepcopy(initial_heads)
        frozen_shape(frozen)
        body = {"profile":PROFILE, "initial_heads_sha256":digest(canonical(initial_heads)),
                "frozen_requests_sha256":digest(canonical(frozen)),
                "current_heads":current, "history":history}
        reconstructed = reconstruct(body, initial_heads, frozen)
        need(cold.exact(journal,reconstructed[2]), "JOURNAL_MISMATCH")
        raw = canonical(body)
        need(len(raw) <= MAX_BYTES, "CHECKPOINT_SIZE")
        return raw


def restore_checkpoint(raw, expected_current_sha256, initial_heads, frozen):
    """Restore only the exact independently expected current checkpoint.

    No auto-discovery, empty reset, fallback, self-pin, I/O or authorization.
    An older valid snapshot with its own digest is historical; a trusted
    current digest is a requirement supplied by the embedding caller.
    """
    need(is_pin(expected_current_sha256), "UNKNOWN_CURRENT_PIN")
    need(type(raw) is bytes and 0 < len(raw) <= MAX_BYTES, "CHECKPOINT_SIZE")
    need(digest(raw) == expected_current_sha256, "CHECKPOINT_PIN_MISMATCH")
    try:
        body = cold.g.strict_load(raw)
        need(canonical(body) == raw, "CHECKPOINT_CANONICAL_MISMATCH")
    except CheckpointError:
        raise
    except (ValueError,TypeError,UnicodeError,OverflowError,RecursionError) as e:
        raise CheckpointError("CHECKPOINT_PARSE") from e
    heads_shape(initial_heads)
    frozen_shape(frozen)
    initial_heads, frozen = copy.deepcopy(initial_heads), copy.deepcopy(frozen)
    state = reconstruct(body, initial_heads, frozen)
    receiver = cold.IsolatedReceiver(initial_heads, frozen, True)
    with receiver.lock:
        receiver.state = copy.deepcopy(state)
    return receiver
