"""Optional compact decision labels over known raw dependency states, not full diagnostics."""
import json,re
import guard as full

PROFILE='NOEMA-DEPENDENCY-GUARD-DECISIONS/0.1'
MAX_PROJECTION_BYTES=9000
MAX_IDS=128
ID=re.compile(r'[A-Za-z][A-Za-z0-9_-]{0,63}')
DIGEST=re.compile(r'[0-9a-f]{64}')
RAW_STATES=('met','unmet','unknown')
BLOCKED='blocked_live_conflict'

def require(condition):
    if not condition:raise ValueError('invalid or incompatible dependency guard projection')

def is_id(value):return type(value)is str and ID.fullmatch(value)is not None

def is_digest(value):return type(value)is str and DIGEST.fullmatch(value)is not None

def canonical(value):return json.dumps(value,ensure_ascii=True,separators=(',',':'))

def _wire_text(wire):
    require(type(wire)is str and len(wire)<=MAX_PROJECTION_BYTES)
    try:require(len(wire.encode('ascii'))<=MAX_PROJECTION_BYTES)
    except UnicodeError as e:raise ValueError('invalid dependency guard projection encoding')from e
    return wire

def _decode(wire):
    wire=_wire_text(wire)
    try:
        x=json.loads(wire)
        require(type(x)is list and len(x)==3 and x[0]==PROFILE and is_digest(x[1]))
        ids=x[2];require(type(ids)is list and len(ids)<=MAX_IDS and all(map(is_id,ids)))
        require(ids==sorted(set(ids)))
        require(canonical(x)==wire)
        return x[1],ids
    except (TypeError,UnicodeError,OverflowError,RecursionError)as e:raise ValueError('invalid dependency guard projection')from e

def _known_states(raw):
    require(type(raw)is dict and len(raw)<=MAX_IDS)
    require(all(is_id(k)and type(v)is str and v in RAW_STATES for k,v in raw.items()))
    return dict(raw)

def apply(expected_digest,known_raw_states,wire):
    """Check shape/known-prior binding and reconstruct labels; not policy completeness."""
    require(is_digest(expected_digest))
    raw=_known_states(known_raw_states)
    digest,ids=_decode(wire);require(digest==expected_digest)
    require(all(k in raw and raw[k]=='met'for k in ids))
    for key in ids:raw[key]=BLOCKED
    return dict(profile=PROFILE,canonical_wire_sha256=digest,guarded_states=raw,
                policy_satisfied={k:v=='met'for k,v in raw.items()},authorization_established=False)

def _report(raw):
    require(type(raw)is str)
    return full.evaluate(raw)

def _project_report(report):
    ids=sorted(k for k,v in report['decisions'].items()if v['guarded_state']==BLOCKED)
    wire=canonical([PROFILE,report['canonical_wire_sha256'],ids]);_decode(wire)
    return wire

def project(raw):
    """Produce canonical projection from existing full guard evaluation."""
    return _project_report(_report(raw))

def replay(raw,wire):
    """Recompute full policy locally; reject coherent false omissions/additions."""
    _wire_text(wire)
    report=_report(raw)
    require(_project_report(report)==wire)
    return apply(report['canonical_wire_sha256'],report['raw_dependency_states'],wire)
