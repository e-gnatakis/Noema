"""Experimental fixed review-routing response gate; no new native grammar."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

PROFILE = "NOEMA-RECIPIENT-PROJECTION-CONTRACT/0.1"
RESULT = "NOEMA-RECIPIENT-PROJECTION-CHECK/0.1"
MAX_BYTES = 65536
MAX_DEPTH = 12
MAX_TOKENS = 8192
CLAIM = {"id", "actor", "mode", "certainty", "scope", "predicate", "subject", "polarity", "evidence"}
ROOT = {"decision", "merge_authorized", "scientific_truth_established", "pins", "claims"}
AUTHORITY_NAMES = {"authorization_established", "merge_authorized", "scientific_truth_established",
                   "truth_verified", "truth_established", "source_identity_authenticated",
                   "canonical_promotion_authorized", "producer_authenticated", "public_visibility_established"}
SHA = re.compile(r"[0-9a-f]{64}")
TASK = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,63}")
DECISION = re.compile(r"[A-Z][A-Z0-9_]{0,95}")

# Reuse the current native semantic enum and URL/identifier validators.
_spec = importlib.util.spec_from_file_location("_noema_projection_discourse",
    Path(__file__).resolve().parents[1] / "discourse-01" / "discourse.py")
discourse = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = discourse
_spec.loader.exec_module(discourse)

def need(ok, reason):
    if not ok:
        raise ValueError(reason)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def closed(obj, keys, reason):
    need(type(obj) is dict and set(obj) == keys, reason)

def strict(raw):
    """Bound bytes and nesting before parsing and reject duplicate keys/floats."""
    need(type(raw) is bytes and 0 < len(raw) <= MAX_BYTES, "INPUT_SIZE")
    text = raw.decode("utf-8")
    quote = escaped = False
    depth = tokens = 0
    for ch in text:
        if quote:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                quote = False
            continue
        if ch == '"':
            quote = True
        elif ch in "{[":
            depth += 1
            tokens += 1
            need(depth <= MAX_DEPTH, "JSON_DEPTH")
        elif ch in "}]":
            depth -= 1
            tokens += 1
            need(depth >= 0, "JSON_STRUCTURE")
        elif ch in ",:":
            tokens += 1
        need(tokens <= MAX_TOKENS, "JSON_TOKENS")
    need(not quote and depth == 0, "JSON_STRUCTURE")
    def pairs(items):
        out = {}
        for k, v in items:
            need(k not in out, "DUPLICATE_KEY")
            out[k] = v
        return out
    def integer(s):
        need(len(s.lstrip("-")) <= 20, "INTEGER_LIMIT")
        return int(s)
    def reject(_):
        raise ValueError("NONINTEGER_NUMBER")
    try:
        return json.loads(text, object_pairs_hook=pairs, parse_int=integer,
                          parse_float=reject, parse_constant=reject)
    except (UnicodeError, RecursionError, OverflowError) as e:
        raise ValueError("INVALID_JSON") from e

def same(a,b):
    if type(a) is not type(b):
        return False
    if type(a) is dict:
        return a.keys() == b.keys() and all(same(v,b[k]) for k,v in a.items())
    if type(a) is list:
        return len(a) == len(b) and all(same(x,y) for x,y in zip(a,b))
    return a == b

def atom(s):
    need(type(s) is str and 0 < len(s.encode("utf-8")) <= 2048, "SCALAR_TYPE")

def opaque(v):
    """Opaque exact-valued context; not a native typed hash or truth source."""
    if type(v) is dict:
        for k,x in v.items():
            atom(k)
            if k in AUTHORITY_NAMES:
                need(x is False, "AUTHORITY_FLAGS")
            opaque(x)
    elif type(v) is list:
        for x in v: opaque(x)
    elif type(v) is str:
        # Empty opaque strings are meaningful; only limit size and Unicode.
        need(len(v.encode("utf-8")) <= 8192, "OPAQUE_STRING_LIMIT")
    else:
        need(type(v) in (int,bool,type(None)), "OPAQUE_TYPE")

def _projection(v, evidence_validator):
    need(type(v) is dict and set(v) in (ROOT,ROOT|{"gate_context"}), "ROOT_SHAPE")
    need(type(v["decision"]) is str and DECISION.fullmatch(v["decision"]) is not None, "DECISION_ENUM")
    need(v["merge_authorized"] is False and v["scientific_truth_established"] is False, "AUTHORITY_FLAGS")
    need(type(v["pins"]) is dict and v["pins"], "PIN_SHAPE")
    opaque(v["pins"])
    if "gate_context" in v:
        need(type(v["gate_context"]) is dict, "GATE_CONTEXT_SHAPE")
        opaque(v["gate_context"])
    need(type(v["claims"]) is list and 1 <= len(v["claims"]) <= 128,"CLAIM_COUNT")
    ids=set()
    for c in v["claims"]:
        closed(c,CLAIM,"CLAIM_SHAPE")
        for field in CLAIM-{"scope","evidence"}:
            atom(c[field])
        discourse.lex.ident(c["id"])
        discourse.lex.ident(c["actor"])
        need(c["id"] not in ids, "DUPLICATE_CLAIM_ID")
        ids.add(c["id"])
        need(c["mode"]=="reported" and c["mode"] in discourse.ENUM["mode"],"MODE_ENUM")
        need(c["certainty"]=="certain" and c["certainty"] in discourse.ENUM["certainty"],"CERTAINTY_ENUM")
        # Preserve native spelling exactly; input words affirms/denies are not output enums.
        try:
            discourse.statement(["fact","predicate","subject",c["polarity"]])
        except ValueError:
            raise ValueError("POLARITY_ENUM") from None
        closed(c["scope"],{"dimension","target"},"SCOPE_SHAPE")
        for x in c["scope"].values():
            atom(x)
        es=c["evidence"]
        need(type(es) is list and 1<=len(es)<=16,"EVIDENCE_SHAPE")
        for e in es:
            atom(e)
            evidence_validator(e)
        need(len(set(es))==len(es),"DUPLICATE_EVIDENCE")

def projection(v):
    return _projection(v, discourse.lex.url)

def check(reply_raw, contract_raw, expected_contract_sha256, *, legacy=False):
    """Independently pinned caller contract; legacy audit is explicit, never a fallback."""
    return _check(reply_raw, contract_raw, expected_contract_sha256, legacy=legacy,
                  contract_profile=PROFILE, result_profile=RESULT, validate_projection=projection)

def _check(reply_raw, contract_raw, expected_contract_sha256, *, legacy, contract_profile,
           result_profile, validate_projection):
    result={"format":result_profile,"status":"REFUSE","reason":None,"contract_pin_matched":False,
            "request_binding_matched":False,"schema_valid":False,"projection_match":False,
            "legacy_audit":legacy is True,"authorization_established":False,
            "producer_authenticated":False,"truth_verified":False}
    def refuse(code):
        result["reason"]=code
        return result
    if type(legacy) is not bool:
        return refuse("INVALID_LEGACY_MODE")
    if type(expected_contract_sha256) is not str or SHA.fullmatch(expected_contract_sha256) is None:
        return refuse("INVALID_EXPECTED_CONTRACT_PIN")
    if type(contract_raw) is not bytes or not 0<len(contract_raw)<=MAX_BYTES:
        return refuse("CONTRACT_SIZE")
    if sha(contract_raw)!=expected_contract_sha256:
        return refuse("CONTRACT_PIN_MISMATCH")
    result["contract_pin_matched"]=True
    try:
        contract=strict(contract_raw)
        closed(contract,{"profile","task_id","expected_projection"},"CONTRACT_SHAPE")
        need(contract["profile"]==contract_profile,"CONTRACT_PROFILE")
        need(type(contract["task_id"]) is str and TASK.fullmatch(contract["task_id"]),"TASK_ID")
        validate_projection(contract["expected_projection"])
    except (ValueError,TypeError,UnicodeError,OverflowError,RecursionError):
        return refuse("INVALID_TRUSTED_CONTRACT")
    try:
        reply=strict(reply_raw)
    except (ValueError,TypeError,UnicodeError,OverflowError,RecursionError):
        return refuse("INVALID_REPLY_JSON")
    if legacy:
        candidate=reply
    else:
        try:
            closed(reply,{"request","projection"},"REPLY_ENVELOPE_SHAPE")
            closed(reply["request"],{"task_id","contract_sha256"},"REQUEST_REFERENCE_SHAPE")
            need(same(reply["request"],{"task_id":contract["task_id"],
                  "contract_sha256":expected_contract_sha256}),"REQUEST_BINDING_MISMATCH")
        except (ValueError,TypeError,UnicodeError):
            return refuse("REQUEST_BINDING_MISMATCH")
        result["request_binding_matched"]=True
        candidate=reply["projection"]
    try:
        validate_projection(candidate)
    except (ValueError,TypeError,UnicodeError,OverflowError,RecursionError) as exc:
        # Do not echo arbitrary untrusted values or lexical validator messages.
        known={"ROOT_SHAPE","DECISION_ENUM","AUTHORITY_FLAGS","PIN_SHAPE","GATE_CONTEXT_SHAPE",
               "CLAIM_COUNT","CLAIM_SHAPE","SCALAR_TYPE","DUPLICATE_CLAIM_ID","MODE_ENUM",
               "CERTAINTY_ENUM","POLARITY_ENUM","SCOPE_SHAPE","EVIDENCE_SHAPE","DUPLICATE_EVIDENCE",
               "OPAQUE_STRING_LIMIT","OPAQUE_TYPE"}
        code=str(exc)
        return refuse(code if code in known else "PROJECTION_SCHEMA")
    result["schema_valid"]=True
    if not same(candidate,contract["expected_projection"]):
        return refuse("EXACT_PROJECTION_MISMATCH")
    result["projection_match"]=True
    result["status"]="HISTORICAL_MATCH_UNBOUND" if legacy else "BOUND_MATCH"
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--contract",type=Path,required=True,help="trusted caller's local raw contract file")
    parser.add_argument("--expected-contract-sha256",required=True,
                        help="independently frozen expected digest; not supplied by reply")
    parser.add_argument("--legacy-audit",action="store_true",help="explicit audit of historical unbound projection only")
    opt=parser.parse_args()
    try:
        with opt.contract.open("rb") as f: contract=f.read(MAX_BYTES+1)
        reply=sys.stdin.buffer.read(MAX_BYTES+1)
        result=check(reply,contract,opt.expected_contract_sha256,legacy=opt.legacy_audit)
        print(json.dumps(result,sort_keys=True,separators=(",",":")))
        # An unbound historical success deliberately has a different exit status.
        return 0 if result["status"]=="BOUND_MATCH" else 3 if result["status"]=="HISTORICAL_MATCH_UNBOUND" else 2
    except OSError:
        print("Recipient projection gate refused local input",file=sys.stderr)
        return 2
if __name__=="__main__":
    raise SystemExit(main())
