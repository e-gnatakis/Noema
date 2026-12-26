"""Task-scoped append constraint checker, not a truth or gold oracle."""
import argparse
import json
import sys
from discourse import decode_transcript,lex,MAX_TRANSCRIPT,ENUM

PROFILE="NOEMA-TASK-CONTRACT/0.2"
# Only explicit task selectors. Observed numeric values, truth polarity and
# generated IDs intentionally cannot be baked into the task contract.
EQUALS={
 "scope":{"dimension","target"},
 "source":{"url"},
 "claim":{"actor","mode","scope","certainty","statement"},
 "conflict":set(),
 "correct":{"actor"},
 "withdraw":{"actor"},
 "open":{"scope","query","reason"},
 "answer":set(),
 "depend":{"scope","target","condition"},
}
REF_TYPES={"claim":{"evidence":{"source"}},"conflict":{"left":{"claim"},"right":{"claim"}},"correct":{"old":{"claim"},"new":{"claim"},"evidence":{"source"}},"withdraw":{"old":{"claim"},"evidence":{"source"}},"answer":{"question":{"open"},"claim":{"claim"}},"depend":{"prerequisite":{"claim","open"}}}

def _validate_contract(c):
 if not isinstance(c,dict) or set(c)!={"profile","speaker","records"} or c["profile"]!=PROFILE:raise ValueError("contract root")
 lex.ident(c["speaker"])
 rules=c["records"]
 if not isinstance(rules,list)or not 1<=len(rules)<=len(EQUALS):raise ValueError("bounded rules required")
 seen=set()
 for r in rules:
  if not isinstance(r,dict)or set(r)!={"type","equals","refs"}or not isinstance(r["type"],str)or r["type"]not in EQUALS:raise ValueError("contract rule")
  t=r["type"]
  if t in seen:raise ValueError("one rule per kind")
  seen.add(t)
  eq,refs=r["equals"],r["refs"]
  if not isinstance(eq,dict)or set(eq)-EQUALS[t]or not isinstance(refs,dict)or set(refs)-set(REF_TYPES.get(t,{})):raise ValueError("unsupported contract selector")
  for k,v in eq.items():
   if k in ("statement","query"):
    if not isinstance(v,dict)or v.get("kind")not in("count","fact"):raise ValueError("typed selector shape")
    keys={"kind","metric","unit"}if v["kind"]=="count"else{"kind","predicate","subject"}
    if set(v)!=keys:raise ValueError("computed numeric/polarity values forbidden in contract selector")
    for x in v.values():lex.atom(x)
   elif k in ("scope","actor"):lex.ident(v)
   elif k=="url":lex.atom(v);lex.url(v)
   elif k in ENUM:
    if not isinstance(v,str) or v not in ENUM[k]:raise ValueError("invalid explicit enum selector")
   else:lex.atom(v)
  for field,target in refs.items():
   if not isinstance(target,str) or target not in REF_TYPES[t][field] or target==t:raise ValueError("invalid rule reference kind")
   if t=="depend" and field=="prerequisite" and "condition" in eq and target!=("open" if eq["condition"]=="resolved" else "claim"):raise ValueError("dependency condition/reference mismatch")
 for r in rules:
  if set(r["refs"].values())-seen:raise ValueError("reference rule not present")
 by_type={r["type"]:r for r in rules}
 dep=by_type.get("depend")
 if dep and dep["refs"].get("prerequisite")=="claim":
  kind=by_type["claim"]["equals"].get("statement",{}).get("kind")
  cond=dep["equals"].get("condition")
  if kind and cond in ("all-pass","affirm") and kind!=("count" if cond=="all-pass"else"fact"):raise ValueError("dependency condition/claim selector mismatch")
 return rules

def _result(valid,issues):
 return dict(structural_valid=valid,contract_valid=valid and not issues,errors=issues,truth_verified=False,authorization_established=False)

def _matches(expected,observed):
 # Statement selectors constrain form only, not reported count/polarity.
 if isinstance(expected,dict):
  return isinstance(observed,dict)and all(k in observed and observed[k]==v for k,v in expected.items())
 return expected==observed

def check_append(prior,append,contract):
 rules=_validate_contract(contract)
 try:
  before=decode_transcript(prior)
  if not isinstance(append,str)or not append:raise ValueError("append required")
  after=decode_transcript(prior+"\n"+append)
 except (ValueError,TypeError,UnicodeError):
  # Do not expose arbitrary malformed content or internal exception context.
  return _result(False,[dict(code="STRUCTURAL_INVALID")])
 new=after["records"][len(before["records"]):]
 by_type={t:[]for t in EQUALS}
 for r in new:by_type[r["type"]].append(r)
 errors=[];roles={}
 declared={r["type"]for r in rules}
 for t,rows in by_type.items():
  if t not in declared and rows:errors.append(dict(code="UNEXPECTED_KIND",record_type=t,observed=len(rows)))
 for rule in rules:
  t=rule["type"];rows=by_type[t]
  if len(rows)!=1:errors.append(dict(code="CARDINALITY_MISMATCH",record_type=t,expected=1,observed=len(rows)));continue
  r=rows[0];roles[t]=r
  if r["speaker"]!=contract["speaker"]:errors.append(dict(code="FIELD_MISMATCH",record_type=t,field="speaker",expected=contract["speaker"],observed=r["speaker"]))
  for k,v in rule["equals"].items():
   obs=r.get(k)
   if not _matches(v,obs):
    # For typed selector feedback, reveal only requested shape keys, not
    # computed count/polarity or unrelated record content.
    if isinstance(v,dict)and isinstance(obs,dict):obs={x:obs.get(x)for x in v}
    errors.append(dict(code="FIELD_MISMATCH",record_type=t,field=k,expected=v,observed=obs))
 for rule in rules:
  t=rule["type"]
  if t not in roles:continue
  for k,ref_type in rule["refs"].items():
   expected_id=roles[ref_type]["id"] if ref_type in roles else None
   if expected_id is not None and roles[t][k]!=([expected_id] if k=="evidence" else expected_id):
    errors.append(dict(code="REFERENCE_MISMATCH",record_type=t,field=k,expected_role=ref_type,observed=roles[t][k]))
 return _result(True,errors)

def _unique_pairs(pairs):
 out={}
 for k,v in pairs:
  if k in out:raise ValueError("duplicate JSON field")
  out[k]=v
 return out

def main():
 """JSON stdin {prior,append,contract}; no file/source execution."""
 try:
  raw=sys.stdin.buffer.read(2*MAX_TRANSCRIPT+65537)
  if len(raw)>2*MAX_TRANSCRIPT+65536:raise ValueError("input too large")
  d=json.loads(raw,object_pairs_hook=_unique_pairs)
  if not isinstance(d,dict)or set(d)!={"prior","append","contract"}:raise ValueError("input fields")
  r=check_append(d["prior"],d["append"],d["contract"])
 except (ValueError,TypeError,UnicodeError,RecursionError)as e:
  print("Invalid task contract or input",file=sys.stderr);return 2
 print(json.dumps(r,ensure_ascii=True,indent=2));return 0 if r["contract_valid"] else 2
if __name__=="__main__":raise SystemExit(main())
