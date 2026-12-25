"""Read-only NOEMA-COORD/0.3 transcript inspection; no execution or authority."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

from coord_v03 import Session, encode, validate_exchange, VERSION, MAX_BYTES

MAX_MESSAGES = 128
MAX_TRANSCRIPT_BYTES = (MAX_MESSAGES + 1) * (MAX_BYTES + 1)


def read_input(name):
    if name == "-":
        raw = sys.stdin.buffer.read(MAX_TRANSCRIPT_BYTES + 1)
    else:
        path = Path(name)
        before = path.lstat()
        if not stat.S_ISREG(before.st_mode):
            raise ValueError("expected regular transcript file")
        if hasattr(os, "mkfifo") and not hasattr(os, "O_NONBLOCK"):
            raise ValueError("safe file open unavailable; use stdin")
        flags = (os.O_RDONLY | getattr(os, "O_BINARY", 0)
                 | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
        fd = os.open(path, flags)
        try:
            actual = os.fstat(fd)
            current = path.lstat()
            identities = {(s.st_dev, s.st_ino) for s in (before, actual, current)}
            if (not stat.S_ISREG(actual.st_mode) or not stat.S_ISREG(current.st_mode)
                    or len(identities) != 1):
                raise ValueError("transcript file replaced")
            if actual.st_size > MAX_TRANSCRIPT_BYTES:
                raise ValueError("transcript byte limit")
            with os.fdopen(fd, "rb", closefd=False) as stream:
                raw = stream.read(MAX_TRANSCRIPT_BYTES + 1)
        finally:
            os.close(fd)
    if len(raw) > MAX_TRANSCRIPT_BYTES:
        raise ValueError("transcript byte limit")
    return raw


def decode(raw, require_replies=False):
    """Validate canonical LF-separated native hello and ordered messages."""
    if not isinstance(raw, bytes) or len(raw) > MAX_TRANSCRIPT_BYTES:
        raise ValueError("transcript byte limit")
    # LF is explicit transport framing, not part of canonical message bytes.
    body = raw[:-1] if raw.endswith(b"\n") else raw
    lines = body.split(b"\n")
    if not 2 <= len(lines) <= MAX_MESSAGES + 1 or any(not x or len(x) > MAX_BYTES for x in lines):
        raise ValueError("transcript frame count or size")
    hello, *frames = [x.decode("utf-8") for x in lines]
    session = Session.from_hello(hello)
    messages = validate_exchange(session, frames)
    if session.hello() != hello or [encode(m, session) for m in messages] != frames:
        raise ValueError("noncanonical transcript")
    requests = [m["act"] for m in messages if m["op"] == "request"]
    replied = {m["reply_to"] for m in messages if m["op"] == "reply"}
    pending = [act for act in requests if act not in replied]
    if require_replies and pending:
        raise ValueError("unanswered request")
    return {
        "format": "NOEMA-COORD-TRANSCRIPT-CHECK/0.1",
        "profile": VERSION,
        "context": session.context,
        "participants": list(session.participants),
        "input_sha256": hashlib.sha256(raw).hexdigest(),
        "input_bytes": len(raw),
        "message_count": len(messages),
        "request_count": len(requests),
        "reply_count": len(replied),
        "pending_request_acts": pending,
        "all_requests_replied": not pending,
        "reply_statuses": {m["reply_to"]: m["status"] for m in messages if m["op"] == "reply"},
        "canonical_frames": True,
        "truth_established": False,
        "producer_authenticated": False,
        "authorization_granted": False,
    }, messages


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("method", choices=("check", "decode-exchange"))
    parser.add_argument("input", nargs="?", default="-", help="regular local file or - (stdin)")
    parser.add_argument("--require-replies", action="store_true", help="reject any unmatched request")
    args = parser.parse_args(argv)
    try:
        result, messages = decode(read_input(args.input), args.require_replies)
        if args.method == "decode-exchange":
            result["messages"] = messages
        raw = json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError, OverflowError):
        parser.error("invalid, unsupported, oversized, or uncorrelated transcript")
    sys.stdout.buffer.write(raw + b"\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
