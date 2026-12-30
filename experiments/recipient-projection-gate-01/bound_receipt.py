"""Experimental archival receipt for a request-bound projection check."""
import argparse
import json
import os
import stat
from pathlib import Path
import sys

import projection_gate as gate

FORMAT = "NOEMA-BOUND-PROJECTION-RECEIPT/0.1"
MAX_RECEIPT_BYTES = 4096


def make_receipt(reply_raw, contract_raw, expected_contract_sha256):
    match = gate.check(reply_raw, contract_raw, expected_contract_sha256)
    if match["status"] != "BOUND_MATCH":
        return None
    # Gate checked both raw inputs, the independent pin and exact request.
    contract = gate.strict(contract_raw)
    receipt = {"format": FORMAT,
               "request": {"task_id": contract["task_id"],
                           "contract_sha256": expected_contract_sha256},
               "reply_sha256": gate.sha(reply_raw),
               "gate_result": match}
    return (json.dumps(receipt, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n").encode()


def verify_receipt(receipt_raw, reply_raw, contract_raw, expected_contract_sha256):
    """Recompute on independently chosen inputs; never trust a stored MATCH alone."""
    if type(receipt_raw) is not bytes or not 0 < len(receipt_raw) <= MAX_RECEIPT_BYTES:
        return None
    expected = make_receipt(reply_raw, contract_raw, expected_contract_sha256)
    # Exact canonical receipt bytes: no duplicate keys, type normalization or re-pinning.
    return expected if expected is not None and receipt_raw == expected else None


def read_bounded(path, limit):
    """Bounded stable regular leaf only; caller chooses the parent path."""
    def identity(info):
        if not stat.S_ISREG(info.st_mode):
            raise OSError("not a regular input leaf")
        return (info.st_dev, info.st_ino, info.st_size,
                info.st_mtime_ns, info.st_ctime_ns)

    if not hasattr(os, "O_NOFOLLOW") or not hasattr(os, "O_NONBLOCK"):
        raise OSError("regular-leaf preflight unavailable")
    before = identity(path.lstat())
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        if identity(os.fstat(fd)) != before:
            raise OSError("input changed before open")
        with os.fdopen(fd, "rb", closefd=False) as source:
            raw = source.read(limit + 1)
        if identity(os.fstat(fd)) != before or identity(path.lstat()) != before:
            raise OSError("input changed while reading")
        return raw
    finally:
        os.close(fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("operation", choices=("create", "verify"))
    parser.add_argument("--contract", type=Path, required=True)
    parser.add_argument("--expected-contract-sha256", required=True)
    parser.add_argument("--receipt", type=Path, help="saved receipt file (verify only)")
    opt = parser.parse_args()
    if (opt.operation == "verify") != (opt.receipt is not None):
        parser.error("--receipt is required only for verify")
    try:
        contract = read_bounded(opt.contract, gate.MAX_BYTES)
        reply = sys.stdin.buffer.read(gate.MAX_BYTES + 1)
        if opt.operation == "verify":
            previous = read_bounded(opt.receipt, MAX_RECEIPT_BYTES)
            receipt = verify_receipt(previous, reply, contract, opt.expected_contract_sha256)
        else:
            receipt = make_receipt(reply, contract, opt.expected_contract_sha256)
        if receipt is None:
            print("Bound projection receipt refused", file=sys.stderr)
            return 2
        sys.stdout.buffer.write(receipt)
        return 0
    except OSError:
        print("Bound projection receipt refused local input", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
