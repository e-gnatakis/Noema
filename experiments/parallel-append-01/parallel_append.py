"""Explicit prior-bound native branch envelopes; no automatic semantic merge."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

PROFILE = 'NOEMA-PARALLEL-APPEND/0.1'
HERE = Path(__file__).parent
ID = re.compile(r'[A-Za-z][A-Za-z0-9_-]{0,63}')
HEX = re.compile(r'[0-9a-f]{64}')
MAX_BRANCHES = 16


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, HERE.parent / rel)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


p4 = _load('_parallel_stance', 'discourse-04/stance_discourse.py')
p5 = _load('_parallel_causal', 'discourse-05/causal_discourse.py')
SUPPORTED = {p4.PROFILE: p4, p5.PROFILE: p5}
MAX_TRANSCRIPT = p4.MAX_TRANSCRIPT
MAX_PACKET_BYTES = 2 * MAX_TRANSCRIPT + 1024
MAX_BUNDLE_BYTES = 2 * MAX_TRANSCRIPT + MAX_BRANCHES * 1024
NATIVE_ERRORS = (ValueError, TypeError, KeyError, AttributeError, UnicodeError, OverflowError, RecursionError)


class BranchError(ValueError):
    """Fixed refusal code; never includes input text."""
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def _require(condition, code):
    if not condition:
        raise BranchError(code)


def _text(value, malformed, over, limit):
    _require(type(value) is str, malformed)
    _require(len(value) <= limit, over)
    try:
        data = value.encode('utf-8')
    except UnicodeError:
        raise BranchError(malformed) from None
    _require(len(data) <= limit, over)
    return data


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _id(value):
    return type(value) is str and ID.fullmatch(value) is not None


def _canonical(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'))


def _prior(raw):
    data = _text(raw, 'BAD_PRIOR', 'BAD_PRIOR', MAX_TRANSCRIPT)
    try:
        h = p4.lex.tree_of(raw.split('\n', 1)[0])
        _require(len(h) >= 2 and h[0] == 'hello' and type(h[1]) is str and h[1] in SUPPORTED, 'BAD_PRIOR')
        codec = SUPPORTED[h[1]]
        base = codec.decode_transcript(raw)
    except NATIVE_ERRORS:
        raise BranchError('BAD_PRIOR') from None
    return data, codec, base, _sha(data)


def _append(raw, codec, base, prior, prior_bytes, speaker):
    data = _text(raw, 'BAD_PACKET', 'LIMIT', MAX_TRANSCRIPT)
    _require(bool(data), 'BAD_PACKET')
    _require(len(prior_bytes) + 1 + len(data) <= MAX_TRANSCRIPT, 'LIMIT')
    try:
        decoded = codec.decode_transcript(prior + '\n' + raw)
        n = len(base['records'])
        records = decoded['records'][n:]
        _require(decoded['records'][:n] == base['records'] and records and all(r['speaker'] == speaker for r in records), 'BRANCH_INVALID')
    except NATIVE_ERRORS:
        raise BranchError('BRANCH_INVALID') from None
    return data, [r['id'] for r in records]


def prepare(prior, branch_id, speaker, append):
    """Validate one exact native append against a shared canonical prior."""
    prior_bytes, codec, base, digest = _prior(prior)
    _require(_id(branch_id) and _id(speaker) and speaker in base['participants'], 'BAD_PACKET')
    _append(append, codec, base, prior, prior_bytes, speaker)
    packet = _canonical([PROFILE, digest, branch_id, speaker, append])
    _text(packet, 'BAD_PACKET', 'LIMIT', MAX_PACKET_BYTES)
    return packet


def _packet(raw, packet_bytes):
    try:
        x = json.loads(raw)
        _require(type(x) is list and len(x) == 5 and all(type(y) is str for y in x), 'BAD_PACKET')
        _require(x[0] == PROFILE and HEX.fullmatch(x[1]) is not None and _id(x[2]) and _id(x[3]) and bool(x[4]), 'BAD_PACKET')
        _require(_canonical(x) == raw, 'BAD_PACKET')
    except NATIVE_ERRORS:
        raise BranchError('BAD_PACKET') from None
    return x[1], x[2], x[3], x[4], _sha(packet_bytes)


def merge(prior, packets):
    """Individually validate all branches, then validate their exact explicit-order composition."""
    prior_bytes, codec, base, digest = _prior(prior)
    _require(type(packets) is list and bool(packets), 'BAD_PACKET')
    _require(len(packets) <= MAX_BRANCHES, 'LIMIT')
    return _merge_iter(prior, (prior_bytes, codec, base, digest), iter(packets))


def _merge_iter(prior, prior_info, packets):
    # CLI supplies a lazy local-file iterator so earlier refusals occur before later file reads.
    prior_bytes, codec, base, digest = prior_info
    ids = set()
    branch_ids = set()
    receipts = []
    appends = []
    native_size = len(prior_bytes)
    bundle_size = 0
    for raw in packets:
        packet_bytes = _text(raw, 'BAD_PACKET', 'LIMIT', MAX_PACKET_BYTES)
        packet_digest, branch, speaker, append, packet_sha = _packet(raw, packet_bytes)
        _require(packet_digest == digest, 'PRIOR_MISMATCH')
        _require(speaker in base['participants'], 'BAD_PACKET')
        _require(branch not in branch_ids, 'BRANCH_DUPLICATE')
        append_bytes, record_ids = _append(append, codec, base, prior, prior_bytes, speaker)
        _require(not (set(record_ids) & ids), 'BRANCH_DUPLICATE')
        bundle_size += len(packet_bytes)
        _require(bundle_size <= MAX_BUNDLE_BYTES, 'LIMIT')
        native_size += 1 + len(append_bytes)
        _require(native_size <= MAX_TRANSCRIPT, 'LIMIT')
        ids.update(record_ids)
        branch_ids.add(branch)
        appends.append(append)
        receipts.append(dict(branch_id=branch, speaker=speaker, packet_sha256=packet_sha,
                             append_sha256=_sha(append_bytes), record_ids=record_ids))
    wire = prior + '\n' + '\n'.join(appends)
    try:
        normal = codec.decode_transcript(wire)
        state = codec.inspect_transcript(wire)
    except NATIVE_ERRORS:
        raise BranchError('COMBINED_INVALID') from None
    return dict(profile=PROFILE, prior_sha256=digest, branches=receipts,
                merged_wire=wire, merged_sha256=_sha(wire.encode('utf-8')),
                normalized=normal, state=state, authorization_established=False)
