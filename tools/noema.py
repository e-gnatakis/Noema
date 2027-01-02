"""Offline NOEMA Discourse Toolkit. No external Python dependencies."""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import local_acceptance as gate

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.1.0"
STEMS = ("discourse", "quantity", "event", "stance", "causal")
MAX_WIRE = 129 * 16385
MAX_JSON = 6 * MAX_WIRE + 65536


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":")).encode("utf-8")


def codec(profile):
    for i, stem in enumerate(STEMS, 1):
        if profile == f"NOEMA-DISCOURSE/0.{i}":
            folder = ROOT / "experiments" / f"discourse-0{i}"
            filename = stem + (".py" if i == 1 else "_discourse.py")
            return gate.module(ROOT, f"_noema_{i}", folder / filename), folder / (stem + "_decoder.mjs")
    raise ValueError("unsupported profile")


def parse(raw, expected=None):
    parts = raw.split(" ", 2)
    if len(parts) != 3 or parts[0] != "(hello":
        raise ValueError("header")
    if expected is not None and parts[1] != expected:
        raise ValueError("unexpected profile")
    py, js = codec(parts[1])
    doc = py.decode_transcript(raw)
    if py.encode_transcript(doc) != raw:
        raise ValueError("noncanonical wire")
    return {"normalized": doc, "state": py.inspect_transcript(raw)}, js


def encode(data, expected=None):
    doc = json.loads(data, object_pairs_hook=unique)
    if not isinstance(doc, dict):
        raise ValueError("object required")
    if expected is not None and doc.get("profile") != expected:
        raise ValueError("unexpected profile")
    py, _ = codec(doc.get("profile"))
    raw = py.encode_transcript(doc)
    if canonical(doc) != canonical(py.decode_transcript(raw)):
        raise ValueError("lossy conversion")
    return raw


def verify(raw, result, js):
    node = shutil.which("node")
    if not node:
        raise RuntimeError("Node.js 22+ required")
    version = subprocess.check_output([node, "-v"], timeout=5)
    if int(version.lstrip(b"v").split(b".")[0]) < 22:
        raise RuntimeError("Node.js 22+ required")
    data = raw.encode("utf-8")
    peer = subprocess.run([node, str(js), "both"], input=data,
                          capture_output=True, timeout=15)
    if peer.returncode or canonical(json.loads(peer.stdout)) != canonical(result):
        raise RuntimeError("Node decoding or state comparison failed")
    return {"profile": result["normalized"]["profile"], "python_node_match": True,
            "wire_sha256": hashlib.sha256(data).hexdigest(), **result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("--profile", help="require an exact profile such as NOEMA-DISCOURSE/0.5")
    parser.add_argument("command", choices=["encode", "decode", "inspect", "verify", "demo"])
    parser.add_argument("file", nargs="?", help="UTF-8 input, defaults to stdin")
    args = parser.parse_args()
    if args.command == "demo" and args.file:
        parser.error("demo takes no input")
    try:
        if args.command == "demo":
            raw = (ROOT / "tools/example.noema").read_text(encoding="utf-8").removesuffix("\n")
        else:
            limit = MAX_JSON if args.command == "encode" else MAX_WIRE + 1
            if args.file and args.file != "-":
                data = gate.load_bytes(args.file, limit)
            else:
                data = sys.stdin.buffer.read(limit + 1)
            if len(data) > limit:
                raise ValueError("input limit")
            raw = data.decode("utf-8")
            if args.command == "encode":
                sys.stdout.buffer.write(encode(raw, args.profile).encode("utf-8"))
                return 0
            raw = raw.removesuffix("\n")
        result, js = parse(raw, args.profile)
        if args.command in ("verify", "demo"):
            output = verify(raw, result, js)
        else:
            output = result["normalized" if args.command == "decode" else "state"]
        sys.stdout.buffer.write(canonical(output) + b"\n")
        return 0
    except (RuntimeError, subprocess.SubprocessError) as exc:
        print("Verification unavailable or failed:", exc, file=sys.stderr)
        return 3
    except (ValueError, KeyError, TypeError, RecursionError, OverflowError, OSError):
        print("Unreadable, invalid or unsupported input. See tools/TOOLKIT.md.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
