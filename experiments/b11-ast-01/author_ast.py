"""One-way independent typed AST fixture author from pinned reviewed canonical case."""
import hashlib
import json
from pathlib import Path
import sys
PIN="c24063662c41afb66a1fa7af45058c1d5499ffb04578aa63f99f10d83bc60043"
PLACEMENT={k:t for t,keys in {
 "t1":("B11:claim-slot:staging-reduction","P1","claim_1","B11:initial:A:staging-reduction"),
 "t2":("B11:report:1",),
 "t3":("P2","claim_2","O2","RUN2","B11:corr:1","Q1","B11:scope:3"),
 "t4":("B11:update:1",),
 "t6":("E2","MAG2","G6"),
 "t7":("M7","BMS7","T7","S7","D7","SC7"),
 "t8":("B11:current:8","B11:report:2")}.items() for k in keys}
HEADER={"Participant","Turn","SourceAnnotation"}
ANNOTATION_PLACEMENT={
 "independent-check-absent":"t3","scope-owner":"t3","measurement-context":"t7",
 "measurement-target":"t7","target-owner":"t7","disputed-owner":"t7","current-owner":"t8"}
READING_KIND={"MeasurementTargetAlternatives":"T7","DisputedStatusAlternatives":"D7","ScopeAlternatives":"S3","CurrentReferentAlternatives":"CR8"}
# Reference roles follow the exact checkpoint written object table.
OBJECT_REFS={
 "Participant":(), "Turn":("speaker_id",), "SourceAnnotation":(), "TargetContext":(),
 "Proposition":(), "ClaimVersion":("content_ref","introduced_by","source_turn"),
 "Observation":("run_ref",), "TestRun":(), "Export":("run_ref","introduced_by","source_turn"),
 "MeasurementAspect":(), "MagnitudeUnresolvedQualification":("target_proposition_ref","target_observation_ref","evidence_ref","source_turn"),
 "MeasurementMention":("anchor_ref","source_turn"), "BroaderMeasurementScopeDescriptor":("anchored_to_mention",),
 "MeasurementTargetAlternatives":("owner_ref","source_turn"), "AttributedStatus":("holder_id","target_ref","source_turn"),
 "DisputedStatusAlternatives":("owner_ref","source_turn"), "StatusCondition":("status_ref","evidence_ref","source_turn"),
 "CorrectionEvent":("author","tracked_participant","target_context_id","old_version_ref","proposed_replacement_ref","source_turn"),
 "InitialCurrent":("participant","target_context_id","version_ref"),
 "CurrentUseUpdate":("participant","target_context_id","prior_version_ref","new_version_ref","source_turn","correction_event_ref"),
 "ReportEvent":("reporter","source","content_ref","source_turn"), "CurrentReportEvent":("reporter","content_ref","source_turn"),
 "OpenCausalQuestion":("effect_ref","introduced_at","reaffirmed_at"),
 "ScopeAlternatives":("owner_ref","source_turn"), "CurrentReferentAlternatives":("owner_ref","source_turn")}
FACT_LITERAL_FIELDS={
 "causal_reduction_claim":("policy_literal","metric_literal","scope_literal"), "self_reports_not_checked":("domain",),
 "open_causal_question":("status",), "causal_question_about":("cause",), "status_attribution":("label",),
 "status_condition":("condition_kind",)}
def key(o):return o.get("id",o.get("turn_id","B11:initial:A:staging-reduction"))
def kind(o):return o.get("type","Turn" if "turn_id" in o else "InitialCurrent")
def source_key(s):return s["turn_id"] if s["kind"]=="turn" else s["annotation_id"]

def author(raw):
 assert hashlib.sha256(raw).hexdigest()==PIN
 c=json.loads(raw);local={};place={};counter=0
 def fresh():
  nonlocal counter
  counter+=1;return f"a{counter:04}"
 def declare(k,s):
  assert k not in local
  local[k]=fresh();place[k]=s
 def node(ctor,**fields):return dict(id=fresh(),ctor=ctor,**fields)
 def ref(owner,k):
  assert place[k]=="header" or (place[owner]!="header" and int(place[k][1:])<=int(place[owner][1:]))
  return node("Ref",target=local[k])
 def lit(v):return node("Literal",value=v)
 def role(f,value):return node("Role",role=f,value=value)
 def origin(owner,s):return node("Origin",value=ref(owner,source_key(s)))
 def record(k,ctor,children):return dict(id=local[k],ctor=ctor,canonical_key=k,children=children)
 for o in c["objects"]:declare(key(o),"header" if kind(o) in HEADER else PLACEMENT[key(o)])
 for f in c["facts"]:declare(f["fact_id"],f["source"]["turn_id"] if f["source"]["kind"]=="turn" else ANNOTATION_PLACEMENT[f["fact_id"].removeprefix("B11:fact:")])
 for o in c["objects"]:
  for r in o.get("readings",[]):declare(r["reading_id"],place[key(o)])
 origins={o["object_key"]:o["origins"] for o in c["object_origins"]}
 groups={"header":[],**{f"t{i}":[] for i in range(1,9)}}
 def reading(r,owner_kind):
  rid=r["reading_id"];children=[role("reading_label",lit(r["reading_label"]))]
  if "target_ref" in r:children.append(role("target_ref",ref(rid,r["target_ref"])))
  if "included_fact_refs" in r:children.append(role("included_fact_refs",node("RefSet",children=[ref(rid,x)for x in r["included_fact_refs"]])))
  return record(rid,"Reading:"+READING_KIND[owner_kind],children)
 for o in c["objects"]:
  k,t=key(o),kind(o);children=[]
  for f,v in o.items():
   if f in ("id","type","turn_id"):continue
   if f=="arguments":
    args=[role(a,ref(k,z) if a=="observation_ref" else lit(z))for a,z in v.items()]
    children.append(role(f,node("Arguments",children=args)))
   elif f=="readings":
    children.append(role(f,node("Readings",children=[reading(r,t)for r in v])))
   else:children.append(role(f,ref(k,v) if f in OBJECT_REFS[t] else lit(v)))
  children.extend(origin(k,s)for s in origins[k])
  groups[place[k]].append(record(k,"Object:"+t,children))
 for f in c["facts"]:
  k,p=f["fact_id"],f["predicate"];children=[]
  for a,v in f["arguments"].items():
   children.append(role(a,lit(v) if a in FACT_LITERAL_FIELDS.get(p,()) else ref(k,v)))
  children.append(origin(k,f["source"]))
  groups[place[k]].append(record(k,"Fact:"+p,children))
 header=node("Header",children=groups["header"])
 blocks=[]
 for i in range(1,9):
  t=f"t{i}";o=next(o for o in c["objects"] if o.get("turn_id")==t)
  # TurnBlock metadata refs refer directly to predeclared header objects.
  blocks.append(node("TurnBlock",turn=node("Ref",target=local[t]),speaker=node("Ref",target=local[o["speaker_id"]]),children=groups[t]))
 discourse=node("Discourse",children=blocks)
 return node("Case",profile="NOEMA-B11-AST-CARRIER/0.1",case_id="B11",children=[header,discourse])

if __name__=="__main__":
 print(json.dumps(author(Path(sys.argv[1]).read_bytes()),ensure_ascii=False,indent=2))
