"""Measure exact UTF-8 bytes across existing positive cases, with reversible controls."""
import json
import gzip
import sys
from pathlib import Path
from collections import Counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import local_acceptance as gate
import noema


def compare():
    plan, fixtures = gate.fixture_set(noema.ROOT)
    docs = []
    for profile in plan["native_profiles"]:
        for row in fixtures[profile["vectors"]]["cases"]:
            if row["valid"]:
                raw = row["transcript"]
                docs.append((raw, noema.parse(raw, profile["profile"])[0]["normalized"]))
    keys = set()

    def collect(v):
        if isinstance(v, dict):
            keys.update(v)
            for x in v.values():
                collect(x)
        elif isinstance(v, list):
            for x in v:
                collect(x)

    def convert(v, table):
        if isinstance(v, dict):
            return {table[k]: convert(x, table) for k, x in v.items()}
        if isinstance(v, list):
            return [convert(x, table) for x in v]
        return v

    collect([doc for _, doc in docs])
    book = {key: str(i) for i, key in enumerate(sorted(keys))}
    reverse = {value: key for key, value in book.items()}
    totals = Counter()
    for raw, doc in docs:
        named = noema.canonical(doc)
        short = noema.canonical(convert(doc, book))
        if noema.encode(named) != raw or noema.encode(noema.canonical(convert(json.loads(short), reverse))) != raw:
            raise ValueError("round trip failed")
        size = len(raw.encode())
        # Independently compress each message, with no shared history.
        for label, payload in (("native", raw.encode()), ("named", named), ("short", short)):
            packed = gzip.compress(payload, compresslevel=9, mtime=0)
            if gzip.decompress(packed) != payload:
                raise ValueError("compression mismatch")
            totals[label+"_gzip"] += len(packed)
        totals["native_gzip_smaller_than_short"] += int(
            len(gzip.compress(raw.encode(), mtime=0)) < len(gzip.compress(short, mtime=0)))
        totals.update(messages=1, native=size, named=len(named), short=len(short),
                      native_smaller_than_short=int(size < len(short)))
    totals["dictionary"] = len(noema.canonical(book))
    totals["short_cold_batch"] = totals["short"] + totals["dictionary"]
    if totals["messages"] != 73:
        raise ValueError("corpus drift")
    return dict(totals)


if __name__ == "__main__":
    print(json.dumps(compare(), sort_keys=True, indent=2))
