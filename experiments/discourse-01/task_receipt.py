"""Combine independent task-contract and pinned count verdicts in a replayable receipt."""
import argparse
import base64
import binascii
import hashlib
import json
import sys
from discourse import decode_transcript,MAX_TRANSCRIPT
from task_contract import check_append,_validate_contract
from evidence_count import verify_count,_manifest,_strict_json,MAX_EVIDENCE

PROFILE="NOEMA-TASK-RECEIPT/0.1"
MAX_INPUT=2*MAX_TRANSCRIPT+4*((MAX_EVIDENCE+2)//3)+262144
def canonical_json(value):
    """ASCII JSON: sorted object keys, compact separators, escapes, no NaN."""
    return json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(",",":"),allow_nan=False).encode("ascii")
def digest(data):return hashlib.sha256(data).hexdigest()
def build_receipt(prior,append,contract,manifest,evidence_bytes):
    """Pure local computation; caller owns task constraints and evidence pin."""
    _validate_contract(contract);_manifest(manifest)
    if not isinstance(prior,str) or not isinstance(append,str):raise ValueError("transcript input")
    p,a=prior.encode("utf-8"),append.encode("utf-8")
    if len(p)>MAX_TRANSCRIPT or len(a)>MAX_TRANSCRIPT:raise ValueError("transcript size")
    if not isinstance(evidence_bytes,bytes) or len(evidence_bytes)>MAX_EVIDENCE:raise ValueError("evidence size/type")
    hashes=dict(prior_utf8_sha256=digest(p),append_utf8_sha256=digest(a),
                task_contract_canonical_json_sha256=digest(canonical_json(contract)),
                evidence_manifest_canonical_json_sha256=digest(canonical_json(manifest)),
                evidence_bytes_sha256=digest(evidence_bytes))
    task=check_append(prior,append,contract)
    binding=False;binding_reason="INVALID_TRANSCRIPT";ev=None
    if task["structural_valid"]:
        before=decode_transcript(prior);combined=decode_transcript(prior+"\n"+append)
        new_claims=[r for r in combined["records"][len(before["records"]):] if r["type"]=="claim"]
        # The receipt is about the appended claim, not any other active claim
        # in history (even if that other claim is true and correctly pinned).
        binding=len(new_claims)==1 and new_claims[0]["id"]==manifest["claim_id"]
        binding_reason="NEW_CLAIM_BOUND" if binding else "MANIFEST_NOT_UNIQUE_NEW_CLAIM"
        if binding:
            ev=verify_count(prior+"\n"+append,manifest,evidence_bytes)
    issues=[]
    if not task["structural_valid"]:issues.append("STRUCTURAL_INVALID")
    elif not task["contract_valid"]:issues.append("TASK_CONTRACT_MISMATCH")
    if not binding:issues.append(binding_reason)
    if ev is not None and ev["status"]!="MATCH":issues.append(ev["reason"])
    if not task["structural_valid"]:status="INCONCLUSIVE"
    elif not task["contract_valid"] or ev is not None and ev["status"]=="MISMATCH":status="MISMATCH"
    elif not binding or ev is None or ev["status"]!="MATCH":status="INCONCLUSIVE"
    else:status="MATCH"
    body=dict(profile=PROFILE,status=status,input_hashes=hashes,task_contract=task,
              claim_binding_valid=binding,claim_binding_reason=binding_reason,evidence=ev,
              issues=issues,scientific_truth_verified=False,authorization_established=False)
    return {**body,"receipt_body_canonical_json_sha256":digest(canonical_json(body))}

def replay_receipt(expected,prior,append,contract,manifest,evidence_bytes):
    """Compare every recomputed byte, not merely a supplied self-hash."""
    actual=build_receipt(prior,append,contract,manifest,evidence_bytes)
    return dict(replay_consistent=canonical_json(expected)==canonical_json(actual),receipt=actual)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("command",choices=("build","replay"));a=p.parse_args()
    try:
        raw=sys.stdin.buffer.read(MAX_INPUT+1)
        if len(raw)>MAX_INPUT:raise ValueError("envelope size")
        d=_strict_json(raw.decode("utf-8"));keys={"prior","append","contract","manifest","evidence_base64"}
        if a.command=="replay":keys.add("expected_receipt")
        if not isinstance(d,dict) or set(d)!=keys:raise ValueError("input fields")
        encoded=d["evidence_base64"]
        if not isinstance(encoded,str) or len(encoded)>4*((MAX_EVIDENCE+2)//3):raise ValueError("base64 size")
        evidence=base64.b64decode(encoded,validate=True)
        if base64.b64encode(evidence).decode("ascii")!=encoded:raise ValueError("base64 canonical")
        args=(d["prior"],d["append"],d["contract"],d["manifest"],evidence)
        if a.command=="replay":
            r=replay_receipt(d["expected_receipt"],*args);code=0 if r["replay_consistent"] else 1
        else:
            r=build_receipt(*args);code=0 if r["status"]=="MATCH" else 1 if r["status"]=="MISMATCH" else 2
    except (ValueError,TypeError,UnicodeError,RecursionError,OverflowError,binascii.Error):
        print("Invalid task receipt input",file=sys.stderr);return 2
    print(json.dumps(r,ensure_ascii=True,indent=2));return code
if __name__=="__main__":raise SystemExit(main())
