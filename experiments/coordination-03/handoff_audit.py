"""Post-freeze evidence audit; preserves both original scorers and outcomes."""
import argparse
import hashlib
import json
from pathlib import Path
import re

import handoff_benchmark as v1
import handoff_benchmark_v02 as v2

HERE=Path(__file__).parent
FILES=("coord_v03.py","demo_v03.py","handoff_benchmark.py","handoff_benchmark_v02.py",
       "heldout/cases.json","heldout/manifest.json","heldout-v02/cases.json","heldout-v02/manifest.json","handoff_audit.py")

def dependency_manifest():
    return dict(schema="NOEMA-HANDOFF-AUDIT/0.1",
                files={x:hashlib.sha256((HERE/x).read_bytes()).hexdigest()for x in FILES})

def verify_dependency_manifest(m):
    return m==dependency_manifest()

def _violations(raw,decoded):
    issues=[]
    # Terminal relay LF is allowed consistently with the frozen decoder; the
    # remainder must be a single line. This is separate from native syntax.
    line=raw[:-1] if raw.endswith("\n") else raw
    if "\n" in line or "\r" in line: issues.append("not_single_line")
    if decoded:
        clauses=decoded["limitations"]+decoded["blockers"]
        if any(re.search(r"[;|\n\r]|\b(?:counts|artifacts|sources|limitations|blockers)\s*:",x,re.I)for x in clauses):
            issues.append("forbidden_clause_delimiter")
    return issues

def audit_run(version,rows):
    # The frozen scorer validates row shapes, duplicate slots, retry linkage
    # and retry authorization. Its output remains the original primary score.
    primary=version.score_run(rows)
    slots=[];finals={}
    totals=dict(application_bytes=0,attempts=0,retries=0,explicit_fallbacks=0,final_format_valid=0,
                final_critical_exact=0,final_alias_exact=0,final_semantic_review_required=0)
    for r in rows:
        case,fmt,turn=r["case"],r["format"],r["turn"]
        attempts=[];cost=len(version.prompt(case,fmt,turn).encode());issues=[]
        for a in r["attempts"]:
            raw,retry=a["response"],a["retry_prompt"]
            result=version.score(case,fmt,turn,raw)
            flags=_violations(raw,result.get("reply"))
            fallback=bool(re.match(r"\s*(?:plaintext\s+)?fallback\s*:",raw,re.I))
            attempts.append(dict(response_bytes=len(raw.encode()),retry_prompt_bytes=len(retry.encode()),
                                 format_valid=result["valid"],explicit_fallback=fallback,violations=flags,
                                 error=result.get("error")))
            issues.extend(flags)
            cost+=len(raw.encode())+len(retry.encode())
        final=result;finals[(case,fmt,turn)]=final["valid"]
        slot=dict(case=case,format=fmt,turn=turn,application_bytes=cost,attempts=attempts,
                  retry_count=len(attempts)-1,explicit_fallbacks=sum(x["explicit_fallback"] for x in attempts),
                  final_format_valid=final["valid"],final_critical_exact=final["valid"] and not final["critical_mismatches"],
                  final_alias_exact=final["exact"],final_semantic_review_required=final["semantic_review_required"],
                  violations=sorted(set(issues)))
        slots.append(slot)
        totals["application_bytes"]+=cost;totals["attempts"]+=len(attempts)
        totals["retries"]+=slot["retry_count"];totals["explicit_fallbacks"]+=slot["explicit_fallbacks"]
        for k in ("final_format_valid","final_critical_exact","final_alias_exact","final_semantic_review_required"):totals[k]+=slot[k]
    # The documented v1 run stops after terminal malformed initial reply.
    # Retain any contrary observations, but do not describe them as compliant.
    for s in slots:
        if s["turn"]==2 and not finals[(s["case"],s["format"],1)]:
            s["violations"].append("followup_after_invalid_final")
    eligible=primary["complete_matrix"] and all(s["final_format_valid"] and not s["violations"] and not s["final_semantic_review_required"] for s in slots)
    return dict(schema="NOEMA-HANDOFF-AUDIT/0.1",complete_matrix=primary["complete_matrix"],received_turns=len(slots),
                original_primary_eligible=primary["eligible_for_comparison"],eligible_for_primary_semantic_comparison=eligible,
                slots=slots,totals=totals)

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="cmd",required=True)
    sub.add_parser("manifest")
    q=sub.add_parser("audit");q.add_argument("version",choices=("v1","v2"));q.add_argument("responses",type=Path)
    ns=p.parse_args()
    if ns.cmd=="manifest":result=dependency_manifest()
    else:result=audit_run(v1 if ns.version=="v1" else v2,json.loads(ns.responses.read_text(encoding="utf-8")))
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=="__main__":main()
