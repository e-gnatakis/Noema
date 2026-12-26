"""Offline check of one observed active count against caller-pinned public JSON bytes."""
import base64
import binascii
import hashlib
import json
import math
import re
import sys
from discourse import decode_transcript,ledger,lex,MAX_TRANSCRIPT

PROFILE="NOEMA-LOCAL-COUNT/0.1"
MAX_EVIDENCE=2*1024*1024
MAX_INPUT=MAX_TRANSCRIPT+4*((MAX_EVIDENCE+2)//3)+65536
MANIFEST={"profile","claim_id","source_url","sha256","scope","metric","unit","collection","id_field","filter_field","filter_value"}

def _unique_pairs(pairs):
    out={}
    for key,v in pairs:
        if key in out:raise ValueError("duplicate JSON field")
        out[key]=v
    return out

def _reject_constant(_):raise ValueError("nonfinite JSON value")
def _strict_json(data):
    d=json.loads(data,object_pairs_hook=_unique_pairs,parse_constant=_reject_constant)
    def valid(x):
        if isinstance(x,str):x.encode("utf-8")
        elif isinstance(x,dict):
            for k,v in x.items():valid(k);valid(v)
        elif isinstance(x,list):
            for v in x:valid(v)
        elif isinstance(x,float) and not math.isfinite(x):raise ValueError("nonfinite JSON value")
    valid(d);return d

def _manifest(m):
    if not isinstance(m,dict) or set(m)!=MANIFEST or m["profile"]!=PROFILE:raise ValueError("manifest shape")
    lex.ident(m["claim_id"])
    lex.atom(m["source_url"]);lex.url(m["source_url"])
    if not isinstance(m["sha256"],str) or not re.fullmatch(r"[a-f0-9]{64}",m["sha256"]):raise ValueError("digest syntax")
    if not isinstance(m["scope"],dict) or set(m["scope"])!={"dimension","target"}:raise ValueError("scope shape")
    for x in (m["scope"]["dimension"],m["scope"]["target"],m["metric"],m["unit"],m["collection"],m["id_field"],m["filter_field"],m["filter_value"]):
        lex.atom(x)
        if not x:raise ValueError("empty manifest selector")

def verify_count(transcript,manifest,evidence_bytes):
    """Caller's manifest is the trust boundary; URLs are never opened."""
    _manifest(manifest)
    if not isinstance(evidence_bytes,bytes) or len(evidence_bytes)>MAX_EVIDENCE:raise ValueError("evidence size/type")
    result=dict(profile=PROFILE,binding={**manifest,"scope":dict(manifest["scope"])},status="INCONCLUSIVE",reason=None,structural_valid=False,source_binding_valid=False,digest_match=False,computed=None,reported=None,count_match=False,scientific_truth_verified=False,authorization_established=False)
    def stop(status,reason):
        result.update(status=status,reason=reason)
        return result
    try:d=decode_transcript(transcript)
    except ValueError:return stop("INCONCLUSIVE","INVALID_TRANSCRIPT")
    result["structural_valid"]=True
    records={x["id"]:x for x in d["records"]}
    claim=records.get(manifest["claim_id"])
    if not claim or claim["type"]!="claim":return stop("INCONCLUSIVE","CLAIM_NOT_FOUND")
    s=claim["statement"];scope=records[claim["scope"]]
    if (ledger(d["records"])["claim_states"][claim["id"]]!="active" or claim["mode"]!="observed" or claim["certainty"]!="certain" or s["kind"]!="count" or s["metric"]!=manifest["metric"] or s["unit"]!=manifest["unit"] or any(scope[k]!=manifest["scope"][k] for k in ("dimension","target"))):
        return stop("INCONCLUSIVE","CLAIM_NOT_APPLICABLE")
    result["reported"]={"passed":s["passed"],"total":s["total"]}
    if len(claim["evidence"])!=1 or records[claim["evidence"][0]]["url"]!=manifest["source_url"]:
        return stop("INCONCLUSIVE","SOURCE_BINDING_MISMATCH")
    result["source_binding_valid"]=True
    if hashlib.sha256(evidence_bytes).hexdigest()!=manifest["sha256"]:
        return stop("INCONCLUSIVE","DIGEST_MISMATCH")
    result["digest_match"]=True
    try:
        data=_strict_json(evidence_bytes.decode("utf-8"))
        if not isinstance(data,dict) or not isinstance(data.get(manifest["collection"]),list):raise ValueError("collection")
        rows=data[manifest["collection"]];ids=set();passed=0
        for row in rows:
            if not isinstance(row,dict):raise ValueError("record")
            identity=row.get(manifest["id_field"]);value=row.get(manifest["filter_field"])
            if not isinstance(identity,str) or not identity or identity in ids or not isinstance(value,str):raise ValueError("record fields")
            lex.atom(identity);lex.atom(value)
            ids.add(identity);passed+=value==manifest["filter_value"]
    except (ValueError,TypeError,UnicodeError,RecursionError,OverflowError):
        return stop("INCONCLUSIVE","INVALID_EVIDENCE")
    result["computed"]={"passed":passed,"total":len(rows)}
    result["count_match"]=result["computed"]==result["reported"]
    return stop("MATCH"if result["count_match"]else"MISMATCH","PINNED_COUNT_MATCH"if result["count_match"]else"PINNED_COUNT_MISMATCH")

def main():
    """JSON stdin {transcript,manifest,evidence_base64}; no URLs or paths opened."""
    try:
        raw=sys.stdin.buffer.read(MAX_INPUT+1)
        if len(raw)>MAX_INPUT:raise ValueError("input size")
        d=_strict_json(raw.decode("utf-8"))
        if not isinstance(d,dict) or set(d)!={"transcript","manifest","evidence_base64"}:raise ValueError("input fields")
        encoded=d["evidence_base64"]
        if not isinstance(encoded,str) or len(encoded)>4*((MAX_EVIDENCE+2)//3):raise ValueError("base64 size")
        evidence=base64.b64decode(encoded,validate=True)
        if base64.b64encode(evidence).decode("ascii")!=encoded:raise ValueError("base64 canonical")
        r=verify_count(d["transcript"],d["manifest"],evidence)
    except (ValueError,TypeError,UnicodeError,RecursionError,OverflowError,binascii.Error):
        print("Invalid count evidence input or manifest",file=sys.stderr);return 2
    print(json.dumps(r,ensure_ascii=True,indent=2))
    return 0 if r["status"]=="MATCH" else 1 if r["status"]=="MISMATCH" else 2
if __name__=="__main__":raise SystemExit(main())
