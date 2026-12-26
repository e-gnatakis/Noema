"""Experimental path-free local byte integrity sidecar; no I/O or authority."""
import hashlib
import json
import re

PROFILE = "NOEMA-LOCAL-ARTIFACT-SIDECAR/0.1"
RESULT = "NOEMA-LOCAL-ARTIFACT-SIDECAR-RESULT/0.1"
MAX_MANIFEST_BYTES = 1 << 16
MAX_ARTIFACT_BYTES = 1 << 20
MAX_TOTAL_BYTES = 8 << 20
MAX_ARTIFACTS = 16
ID = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,63}")
SHA = re.compile(r"[0-9a-f]{64}")


def require(ok, message="malformed sidecar"):
    if not ok:
        raise ValueError(message)


def closed(value, fields):
    require(type(value) is dict and set(value) == set(fields))


def ident(value):
    require(type(value) is str and ID.fullmatch(value))


def pin(value):
    require(type(value) is str and SHA.fullmatch(value))


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def content_id(value):
    closed(value, ("algorithm", "digest", "size_bytes"))
    require(type(value["algorithm"]) is str and value["algorithm"] == "sha256")
    pin(value["digest"])
    size = value["size_bytes"]
    require(type(size) is int and 0 <= size <= MAX_ARTIFACT_BYTES)
    return (value["digest"], size)


def read_manifest(raw, expected_sha256):
    """Trust boundary: expected_sha256 is independently frozen by task author."""
    pin(expected_sha256)
    require(type(raw) is bytes and 0 < len(raw) <= MAX_MANIFEST_BYTES,
            "manifest byte limit")
    require(digest(raw) == expected_sha256, "manifest pin mismatch")

    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "duplicate JSON key")
            result[key] = value
        return result

    def reject(_):
        raise ValueError("unsupported JSON value")

    try:
        manifest = json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                              parse_float=reject, parse_constant=reject)
    except (UnicodeError, RecursionError, OverflowError):
        raise ValueError("invalid manifest JSON") from None
    closed(manifest, ("profile", "task_id", "artifacts"))
    require(type(manifest["profile"]) is str and manifest["profile"] == PROFILE)
    ident(manifest["task_id"])
    artifacts = manifest["artifacts"]
    require(type(artifacts) is list and 1 <= len(artifacts) <= MAX_ARTIFACTS)
    declared, sizes = {}, {}
    total = 0
    for item in artifacts:
        closed(item, ("kind", "role", "content_id"))
        require(type(item["kind"]) is str and item["kind"] == "local-artifact")
        role = item["role"]
        ident(role)
        require(role not in declared, "duplicate declared role")
        cid = content_id(item["content_id"])
        require(cid[0] not in sizes or sizes[cid[0]] == cid[1],
                "conflicting content identity")
        sizes[cid[0]] = cid[1]
        total += cid[1]
        require(total <= MAX_TOTAL_BYTES, "declared total byte limit")
        declared[role] = cid
    return declared


def answer(status, errors, count):
    # No raw material, paths, IDs, digests, task name or payload values echoed.
    return {"format": RESULT, "status": status, "errors": errors,
            "matched_artifact_count": count,
            "truth_verified": False, "source_identity_authenticated": False,
            "authorization_established": False, "public_visibility_established": False,
            "canonical_promotion_authorized": False}


def check_artifacts(manifest_raw, expected_manifest_sha256, supplied):
    """Check exact frozen descriptors against explicit caller-supplied byte objects.

    supplied: list of closed {role, content_id, raw_bytes} dictionaries. Never
    reads files, opens paths, follows URLs, executes code or decodes payloads.
    A MATCH means exact byte equality to the independently pinned declaration.
    Caller remains responsible for authorization, obtaining bytes and reviewing
    meaning. The supplied manifest must not choose its own trusted digest.
    """
    declared = read_manifest(manifest_raw, expected_manifest_sha256)
    require(type(supplied) is list and len(supplied) <= MAX_ARTIFACTS,
            "supplied artifact count limit")
    provided = {}
    total = 0
    for item in supplied:
        closed(item, ("role", "content_id", "raw_bytes"))
        role = item["role"]
        ident(role)
        require(role not in provided, "duplicate supplied role")
        cid = content_id(item["content_id"])
        raw = item["raw_bytes"]
        require(type(raw) is bytes, "raw bytes required")
        require(len(raw) <= MAX_ARTIFACT_BYTES, "supplied byte limit")
        total += len(raw)
        require(total <= MAX_TOTAL_BYTES, "supplied total byte limit")
        provided[role] = (cid, raw)
    # Error codes carry no untrusted supplied strings or source metadata.
    errors = []
    if set(provided) - set(declared):
        errors.append("UNEXPECTED_ROLE")
    if set(declared) - set(provided):
        errors.append("MISSING_ROLE")
    for role, expected in declared.items():
        if role not in provided:
            continue
        observed, raw = provided[role]
        if observed != expected:
            errors.append("CONTENT_ID_MISMATCH")
        elif len(raw) != expected[1]:
            errors.append("BYTE_LENGTH_MISMATCH")
        elif digest(raw) != expected[0]:
            errors.append("BYTE_DIGEST_MISMATCH")
    return answer("REFUSE", errors, 0) if errors else answer("MATCH", [], len(declared))
