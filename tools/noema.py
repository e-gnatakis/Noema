"""Offline NOEMA Discourse Toolkit. No external Python dependencies."""
import argparse
import hashlib
import importlib.util
import re
import json
import shutil
import subprocess
import sys
from pathlib import Path

from functools import lru_cache

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.2.0"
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


PROFILES = tuple(f"NOEMA-DISCOURSE/0.{i}" for i in range(1, len(STEMS) + 1))


def capabilities():
    return {"toolkit": VERSION, "profiles": PROFILES, "wire_limit_bytes": MAX_WIRE,
            "json_limit_bytes": MAX_JSON, "profile_pinning": True,
            "commands": ["decode", "encode", "inspect", "verify", "demo", "capabilities"],
            "verification": "Python and Node.js 22+ normalized message and ledger equality",
            "authorization_established": False}


@lru_cache(maxsize=5)
def codec(profile):
    for i, stem in enumerate(STEMS, 1):
        if profile == f"NOEMA-DISCOURSE/0.{i}":
            folder = ROOT / "experiments" / f"discourse-0{i}"
            filename = stem + (".py" if i == 1 else "_discourse.py")
            spec = importlib.util.spec_from_file_location(f"_noema_{i}", folder / filename)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module, folder / (stem + "_decoder.mjs")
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
    if not isinstance(doc, dict) or not isinstance(doc.get("profile"), str):
        raise ValueError("object required")
    if expected is not None and doc.get("profile") != expected:
        raise ValueError("unexpected profile")
    py, _ = codec(doc.get("profile"))
    raw = py.encode_transcript(doc)
    if canonical(doc) != canonical(py.decode_transcript(raw)):
        raise ValueError("lossy conversion")
    return raw


def verify(raw, expected=None):
    result, js = parse(raw, expected)
    node = shutil.which("node")
    if not node:
        raise RuntimeError("Node.js 22+ required")
    try:
        version = subprocess.check_output([node, "-v"], stderr=subprocess.PIPE, timeout=5)
        match = re.fullmatch(rb"v([0-9]{1,4})[.][0-9]+[.][0-9]+", version.strip())
        if not match or int(match[1]) < 22:
            raise RuntimeError("Node.js 22+ required")
        data = raw.encode("utf-8")
        peer = subprocess.run([node, str(js), "both"], input=data,
                              capture_output=True, timeout=15)
        if peer.returncode:
            raise RuntimeError("Node decoder refused the message")
        other = json.loads(peer.stdout, object_pairs_hook=unique)
        if canonical(other) != canonical(result):
            raise RuntimeError("Python and Node disagree")
    except (OSError, ValueError, RecursionError, subprocess.SubprocessError) as exc:
        raise RuntimeError("Node execution or output failed") from exc
    return {"profile": result["normalized"]["profile"], "python_node_match": True,
            "wire_sha256": hashlib.sha256(data).hexdigest(), **result}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("--profile", help="require an exact profile such as NOEMA-DISCOURSE/0.5")
    parser.add_argument("command", choices=capabilities()["commands"])
    parser.add_argument("file", nargs="?", help="UTF-8 input, defaults to stdin")
    args = parser.parse_intermixed_args()
    if args.command == "capabilities":
        if args.file or args.profile:
            parser.error("capabilities takes no input or profile")
        sys.stdout.buffer.write(canonical(capabilities()) + b"\n")
        return 0
    if args.command == "demo" and args.file:
        parser.error("demo takes no input")
    try:
        if args.command == "demo":
            raw = (ROOT / "tools/example.noema").read_text(encoding="utf-8").removesuffix("\n")
        else:
            limit = MAX_JSON if args.command == "encode" else MAX_WIRE + 1
            if args.file and args.file != "-":
                with open(args.file, "rb") as stream:
                    data = stream.read(limit + 1)
            else:
                data = sys.stdin.buffer.read(limit + 1)
            if len(data) > limit:
                raise ValueError("input limit")
            raw = data.decode("utf-8")
            if args.command == "encode":
                sys.stdout.buffer.write(encode(raw, args.profile).encode("utf-8"))
                return 0
            raw = raw.removesuffix("\n")
        if args.command in ("verify", "demo"):
            output = verify(raw, args.profile)
        else:
            result, _ = parse(raw, args.profile)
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
