"""Optional bytes-only stdio adapter for the unchanged local sidecar API."""
import argparse
import base64
import binascii
import json
import re
import sys

import local_artifact_sidecar as sidecar

B64 = re.compile(r"[A-Za-z0-9+/]*={0,2}")
# Account for per-artifact Base64 padding, manifest, and bounded JSON headers.
def encoded_limit(n):
    return 4 * ((n + 2) // 3)


MAX_INPUT_BYTES = (encoded_limit(sidecar.MAX_TOTAL_BYTES)
                   + 4 * sidecar.MAX_ARTIFACTS
                   + encoded_limit(sidecar.MAX_MANIFEST_BYTES) + 16384)
MAX_JSON_DEPTH = 4
MAX_STRUCTURAL_TOKENS = 512


def unique(pairs):
    value = {}
    for key, item in pairs:
        sidecar.require(key not in value, "duplicate JSON key")
        value[key] = item
    return value


def reject(_):
    raise ValueError("unsupported JSON value")


def bounded_int(value):
    # The only integers in the envelope are bounded content-id sizes.
    sidecar.require(len(value) <= 8, "integer limit")
    return int(value)


def bounded_structure(text):
    """Bound JSON nesting/structural tokens before materializing containers."""
    in_string, escaped, depth, tokens = False, False, 0, 0
    for ch in text:
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            continue
        if ch == '"':
            in_string = True
        elif ch in "{[":
            depth += 1
            tokens += 1
            sidecar.require(depth <= MAX_JSON_DEPTH, "JSON depth limit")
        elif ch in "}]":
            depth -= 1
            tokens += 1
            sidecar.require(depth >= 0, "invalid JSON structure")
        elif ch in ",:":
            tokens += 1
        sidecar.require(tokens <= MAX_STRUCTURAL_TOKENS, "JSON token limit")
    sidecar.require(not in_string and depth == 0, "invalid JSON structure")


def encoded_size(value, max_bytes, *, nonempty=False):
    """Check declared decoded size without allocating decoded byte objects."""
    sidecar.require(type(value) is str and len(value) <= encoded_limit(max_bytes)
                    and len(value) % 4 == 0 and B64.fullmatch(value) is not None,
                    "invalid or oversized Base64")
    padding = len(value) - len(value.rstrip("="))
    size = 3 * (len(value) // 4) - padding
    sidecar.require(0 <= size <= max_bytes and (not nonempty or size > 0),
                    "decoded byte limit")
    return size


def decode_exact(value, size):
    try:
        raw = base64.b64decode(value, validate=True)
    except (ValueError, binascii.Error, UnicodeError) as e:
        raise ValueError("invalid Base64") from e
    sidecar.require(len(raw) == size
                    and base64.b64encode(raw).decode("ascii") == value,
                    "noncanonical Base64")
    return raw


def decode_envelope(raw, expected_pin):
    """No file/URL resolution; preflight every encoded/aggregate bound first."""
    sidecar.pin(expected_pin)  # independently supplied by the embedding caller
    sidecar.require(type(raw) is bytes and 0 < len(raw) <= MAX_INPUT_BYTES,
                    "stdin byte limit")
    try:
        text = raw.decode("utf-8")
        bounded_structure(text)
        task = json.loads(text, object_pairs_hook=unique, parse_int=bounded_int,
                          parse_float=reject, parse_constant=reject)
    except (UnicodeError, RecursionError, OverflowError) as e:
        raise ValueError("invalid stdin JSON") from e
    sidecar.closed(task, ("manifest_base64", "supplied"))
    manifest_value = task["manifest_base64"]
    manifest_size = encoded_size(manifest_value, sidecar.MAX_MANIFEST_BYTES, nonempty=True)
    supplied = task["supplied"]
    sidecar.require(type(supplied) is list and len(supplied) <= sidecar.MAX_ARTIFACTS,
                    "supplied artifact count limit")
    preflight, roles, total = [], set(), 0
    for item in supplied:
        sidecar.closed(item, ("role", "content_id", "raw_base64"))
        role = item["role"]
        sidecar.ident(role)
        sidecar.require(role not in roles, "duplicate supplied role")
        roles.add(role)
        sidecar.content_id(item["content_id"])
        value = item["raw_base64"]
        size = encoded_size(value, sidecar.MAX_ARTIFACT_BYTES)
        total += size
        sidecar.require(total <= sidecar.MAX_TOTAL_BYTES, "supplied total byte limit")
        preflight.append((item, size))
    # No Base64 decoding occurs until all encoded sizes and aggregate are checked.
    manifest = decode_exact(manifest_value, manifest_size)
    provided = [{"role": item["role"], "content_id": item["content_id"],
                 "raw_bytes": decode_exact(item["raw_base64"], size)}
                for item, size in preflight]
    return manifest, provided


def check_stdin(raw, expected_pin):
    manifest, provided = decode_envelope(raw, expected_pin)
    return sidecar.check_artifacts(manifest, expected_pin, provided)


class Parser(argparse.ArgumentParser):
    def error(self, _message):
        self.exit(2, "Invalid local artifact stdin input\n")


def main():
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--expected-manifest-sha256", required=True, action="append",
                        help="independently frozen manifest SHA-256; not from stdin")
    args = parser.parse_args()
    try:
        sidecar.require(len(args.expected_manifest_sha256) == 1, "one expected pin required")
        raw = sys.stdin.buffer.read(MAX_INPUT_BYTES + 1)
        result = check_stdin(raw, args.expected_manifest_sha256[0])
    except (ValueError, TypeError, UnicodeError, RecursionError, OverflowError, OSError):
        # No untrusted strings, paths, role names, hashes or partial receipt.
        print("Invalid local artifact stdin input", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True, ensure_ascii=True, separators=(",", ":")))
    return 0 if result["status"] == "MATCH" else 2


if __name__ == "__main__":
    raise SystemExit(main())
