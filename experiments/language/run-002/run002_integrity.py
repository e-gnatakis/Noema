"""Strict JSON and non-overwriting artifact I/O for Run 002."""
import json
from pathlib import Path


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON member: {key!r}")
        result[key] = value
    return result


def _reject_constant(value):
    raise ValueError(f"non-standard JSON constant: {value}")


def strict_json(raw):
    """Reject ambiguous objects and non-finite/non-UTF-8 values at every depth."""
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8")
    try:
        value = json.loads(raw, object_pairs_hook=_unique_pairs, parse_constant=_reject_constant)
    except RecursionError as exc:
        raise ValueError("JSON nesting exceeds parser limit") from exc
    try:
        # Also rejects exponent overflow (1e999) and escaped lone surrogates.
        json.dumps(value, ensure_ascii=False, allow_nan=False).encode("utf-8")
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise ValueError("JSON must contain finite values and valid UTF-8 strings") from exc
    return value


def strict_file(path: Path):
    return strict_json(path.read_bytes())


def strict_jsonl(raw: bytes):
    lines = raw.decode("utf-8").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    rows = []
    for line_number, line in enumerate(lines, 1):
        try:
            if not line.strip():
                raise ValueError("blank lines are not allowed")
            value = strict_json(line)
            if not isinstance(value, dict):
                raise ValueError("each JSONL row must be an object")
        except ValueError as exc:
            raise ValueError(f"line {line_number}: {exc}") from exc
        rows.append(value)
    return rows


def write_new_report(path: Path, text: str):
    """Exclusive creation prevents overwriting any input, hardlink or symlink.

    Existing output paths are intentionally never reused, even if unrelated.
    """
    with path.open("x", encoding="utf-8", newline="") as stream:
        stream.write(text)
