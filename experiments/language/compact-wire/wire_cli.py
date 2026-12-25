"""Local byte transport for the unratified compact-wire research subset."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

from codec import (BOOK_RAW, BOOK_SHA, MAX_BYTES, VERSION, canonical,
                   decode, decode_batch, encode, encode_batch)

from human_render import render

MAX_SOURCE_BYTES = 1024 * 1024


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON field")
        result[key] = value
    return result


def reject_constant(token):
    raise ValueError("nonfinite JSON constant")


def read_input(path, limit):
    if path == "-":
        raw = sys.stdin.buffer.read(limit + 1)
    else:
        path = Path(path)
        before = path.lstat()
        if not stat.S_ISREG(before.st_mode):
            raise ValueError("expected regular input file")
        # A regular path may become a symlink/FIFO after lstat. Never block
        # opening a replaced FIFO, and inspect the actual descriptor before
        # reading. Windows lacks POSIX FIFO creation and some open flags.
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
                raise ValueError("input file replaced")
            if actual.st_size > limit:
                raise ValueError("input byte limit")
            # Keep ownership explicit so every validation/read error closes fd.
            with os.fdopen(fd, "rb", closefd=False) as stream:
                raw = stream.read(limit + 1)
        finally:
            os.close(fd)
    if len(raw) > limit:
        raise ValueError("input byte limit")
    return raw


def parse_source(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_fields,
                      parse_constant=reject_constant)


def check_source(raw, batch):
    value = parse_source(raw)
    pack, unpack = (encode_batch, decode_batch) if batch else (encode, decode)
    source = canonical(value)
    wire = pack(value)
    restored = unpack(wire)
    # Compare canonical bytes, not Python equality (which identifies 1 and 1.0).
    if canonical(restored) != source:
        raise ValueError("source is outside lossless compact subset")
    return source, wire, (len(value) if batch else 1)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("method", choices=("encode", "decode", "check", "render"))
    parser.add_argument("input", nargs="?", default="-", help="local file or - (stdin)")
    parser.add_argument("--batch", action="store_true", help="ordered list of 1–100 semantic targets")
    parser.add_argument("--from-wire", action="store_true", help="render a canonical compact wire packet")
    args = parser.parse_args(argv)
    if args.from_wire and args.method != "render":
        parser.error("--from-wire is only for render")
    try:
        raw = read_input(args.input, MAX_BYTES if args.method == "decode" or args.from_wire else MAX_SOURCE_BYTES)
        if args.method == "decode":
            unpack = decode_batch if args.batch else decode
            result = canonical(unpack(raw))
        elif args.method == "render":
            unpack = decode_batch if args.batch else decode
            result = render(unpack(raw) if args.from_wire else parse_source(raw), args.batch)
        else:
            source, wire, count = check_source(raw, args.batch)
            if args.method == "encode":
                result = wire
            else:
                result = canonical({
                    "format": "NOEMA-COMPACT-WIRE-CHECK/0.1",
                    "wire_version": VERSION,
                    "codebook_sha256": BOOK_SHA,
                    "codebook_bytes": len(BOOK_RAW),
                    "batch": args.batch,
                    "target_count": count,
                    "source_input_bytes": len(raw),
                    "canonical_target_bytes": len(source),
                    "wire_bytes": len(wire),
                    "wire_plus_codebook_bytes": len(wire) + len(BOOK_RAW),
                    "wire_sha256": hashlib.sha256(wire).hexdigest(),
                    "exact_canonical_roundtrip": True,
                })
    except (OSError, ValueError, TypeError, KeyError, StopIteration, OverflowError, RecursionError):
        # Do not echo arbitrary malformed payloads (including terminal escapes).
        parser.error("invalid, unsupported, or oversized input")
    sys.stdout.buffer.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
