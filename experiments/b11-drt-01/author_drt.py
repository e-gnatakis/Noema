"""One-way independent finite DRT-like fixture author from pinned reviewed canonical case."""
import hashlib
import json
from pathlib import Path
import sys

PIN="c24063662c41afb66a1fa7af45058c1d5499ffb04578aa63f99f10d83bc60043"
# Positional signature orders are explicitly authored from the written proposal.
OBJECT_ORDER={
 "Participant":(), "Turn":("sequence","speaker_id"), "SourceAnnotation":("packet_sections",),
 "TargetContext":("description",), "Proposition":("predicate",),
 "ClaimVersion":("content_ref","introduced_by","source_turn"), "Observation":("run_ref",),
 "TestRun":("name",), "Export":("run_ref","introduced_by","source_turn","completeness"),
 "MeasurementAspect":("aspect_kind",),
 "MagnitudeUnresolvedQualification":("target_proposition_ref","target_observation_ref","evidence_ref","source_turn"),
 "MeasurementMention":("anchor_ref","source_turn"),
 "BroaderMeasurementScopeDescriptor":("descriptor_kind","anchored_to_mention","resolution_state"),
 "MeasurementTargetAlternatives":("owner_ref","selection_state","selected_reading","source_turn"),
 "AttributedStatus":("holder_id","label","target_ref","source_turn"),
 "DisputedStatusAlternatives":("owner_ref","selection_state","selected_reading","source_turn"),
 "StatusCondition":("status_ref","condition_kind","evidence_ref","source_turn"),
 "CorrectionEvent":("author","tracked_participant","target_context_id","old_version_ref","proposed_replacement_ref","source_turn"),
 "InitialCurrent":("participant","target_context_id","version_ref"),
 "CurrentUseUpdate":("participant","target_context_id","prior_version_ref","new_version_ref","source_turn","correction_event_ref"),
 "ReportEvent":("reporter","source","content_ref","source_turn"), "CurrentReportEvent":("reporter","content_ref","source_turn"),
 "OpenCausalQuestion":("cause_literal","effect_ref","status","introduced_at","reaffirmed_at"),
 "ScopeAlternatives":("owner_ref","selection_state","selected_reading","source_turn"),
 "CurrentReferentAlternatives":("owner_ref","selection_state","selected_reading","source_turn"),
}
OBJECT_LITERALS={"sequence","packet_sections","description","predicate","name","completeness","aspect_kind","descriptor_kind","resolution_state","selection_state","selected_reading","label","condition_kind","cause_literal","status"}
FACT_ORDER={
 "causal_reduction_claim":("proposition_ref","policy_literal","metric_literal","scope_literal"),
 "asserts":("participant","proposition","source_turn"),"initial_current":("participant","target_context_id","version_ref"),
 "reports":("report_id","reporter","source","content_ref","source_turn"),
 "self_reports_not_checked":("participant","domain","source_turn"),
 "recorded_reduction":("proposition_ref","observation_ref"),"describes":("proposition","observation"),
 "recorded_in":("observation","run"),"reported_recording_scope_limited_to":("proposition","observation","run"),
 "not_independently_verified":("proposition",),
 "correction_proposed":("event_id","author","tracked_participant","target_context_id","old_version_ref","proposed_replacement_ref","source_turn"),
 "open_causal_question":("question","status"),"causal_question_about":("question","cause","effect"),
 "alternative_set_owner":("set_id","owner_ref"),
 "current_use_update":("update_id","participant","target_context_id","prior_version_ref","new_version_ref"),
 "adopted_at":("update_id","source_turn"),"adopts_correction":("update_id","correction_ref"),
 "reaffirmed_open":("question","source_turn"),"does_not_endorse":("participant","target"),
 "incomplete":("export","source_turn"),"aspect_of":("aspect","observation"),
 "qualifies":("qualification","proposition"),"magnitude_of":("qualification","observation"),
 "supported_by":("qualification","export"),"retained_in_history":("version_ref",),
 "occurs_in_context":("mention","context"),"has_target":("mention","alternative_set"),
 "status_attribution":("holder","status_id","target","label"),
 "status_condition":("id","status_ref","condition_kind","evidence_ref"),
 "refers_to_current":("participant","current_referent_set","source_turn"),
 "excludes":("current_referent_set","excluded_version_ref"),
 "reports_current":("report_id","reporter","content_ref","source_turn"),
}
FACT_LITERALS={"policy_literal","metric_literal","scope_literal","domain","status","cause","label","condition_kind"}
PLACEMENT={
 "t1":("B11:claim-slot:staging-reduction","P1","claim_1","B11:initial:A:staging-reduction"),
 "t2":("B11:report:1",),
 "t3":("P2","claim_2","O2","RUN2","B11:corr:1","Q1","B11:scope:3"),
 "t4":("B11:update:1",),
 "t6":("E2","MAG2","G6"),
 "t7":("M7","BMS7","T7","S7","D7","SC7"),
 "t8":("B11:current:8","B11:report:2"),
}
ANNOTATION_FACT_PLACEMENT={
 "independent-check-absent":"t3","scope-owner":"t3","measurement-context":"t7",
 "measurement-target":"t7","target-owner":"t7","disputed-owner":"t7","current-owner":"t8",
}
HEADER_KINDS={"Participant","Turn","SourceAnnotation"}
READING_KIND={"MeasurementTargetAlternatives":"T7","DisputedStatusAlternatives":"D7","ScopeAlternatives":"S3","CurrentReferentAlternatives":"CR8"}
def key(obj):return obj.get("id",obj.get("turn_id","B11:initial:A:staging-reduction"))
def kind(obj):return obj.get("type","Turn" if "turn_id" in obj else "InitialCurrent")
def source_key(src):return src["turn_id"] if src["kind"]=="turn" else src["annotation_id"]

def author(raw):
 assert hashlib.sha256(raw).hexdigest()==PIN
 c=json.loads(raw)
 header=dict(id="h001",referents=[],conditions=[])
 updates=[dict(id=f"k{i:03}",parent=(None if i==1 else f"k{i-1:03}"),turn_ref=None,speaker_ref=None,referents=[],conditions=[]) for i in range(1,9)]
 scopes={"header":header,**{f"t{i}":u for i,u in enumerate(updates,1)}}
 place={k:t for t,keys in PLACEMENT.items() for k in keys}
 local={}; locations={}; counter=0
 def declare(k,t,s):
  assert k not in local
  local[k]=f"r{len(local)+1:03}";locations[k]=s
  scopes[s]["referents"].append(dict(id=local[k],kind=t,canonical_key=k))
 def ref(k):return dict(ref=local[k])
 def lit(v):return dict(literal=v)
 def condition(k,predicate,*args):
  nonlocal counter
  counter+=1
  s=locations[k]
  # Authoring-time availability check, never projector execution.
  for x in args:
   if "ref" in x:
    target=next(z for z in local if local[z]==x["ref"])
    target_scope=locations[target]
    assert target_scope=="header" or (s!="header" and int(target_scope[1:])<=int(s[1:]))
  scopes[s]["conditions"].append(dict(id=f"c{counter:03}",predicate=predicate,args=[ref(k),*args]))
 for o in c["objects"]:
  k,t=key(o),kind(o)
  declare(k,t,"header" if t in HEADER_KINDS else place[k])
 for f in c["facts"]:
  k=f["fact_id"];src=f["source"];s=src["turn_id"] if src["kind"]=="turn" else ANNOTATION_FACT_PLACEMENT[k.removeprefix("B11:fact:")]
  declare(k,"Fact",s)
 for o in c["objects"]:
  for r in o.get("readings",[]):declare(r["reading_id"],"Reading",locations[key(o)])
 for i,u in enumerate(updates,1):
  t=next(o for o in c["objects"] if o.get("turn_id")==f"t{i}")
  u["turn_ref"]=local[t["turn_id"]];u["speaker_ref"]=local[t["speaker_id"]]
 for o in c["objects"]:
  k,t=key(o),kind(o)
  args=[lit(o[f]) if f in OBJECT_LITERALS else ref(o[f]) for f in OBJECT_ORDER[t]]
  if t=="Proposition":
   a=o["arguments"]
   if o["predicate"]=="causal_reduction":args.extend(lit(a[x]) for x in ("policy","metric","scope"))
   else:args.extend([ref(a["observation_ref"]),lit(a["metric"])])
  condition(k,"object:"+t,*args)
  for r in o.get("readings",[]):
   rid=r["reading_id"];condition(k,"reading-member",ref(rid))
   extra=[ref(r["target_ref"])] if "target_ref" in r else []
   condition(rid,"reading:"+READING_KIND[t],lit(r["reading_label"]),*extra)
   for target in r.get("included_fact_refs",[]):condition(rid,"reading-includes",ref(target))
 for entry in c["object_origins"]:
  k=entry["object_key"]
  for src in entry["origins"]:condition(k,"object-origin",ref(source_key(src)))
 for f in c["facts"]:
  k,p=f["fact_id"],f["predicate"];a=f["arguments"]
  assert set(a)==set(FACT_ORDER[p])
  condition(k,"fact:"+p,*(lit(a[x]) if x in FACT_LITERALS else ref(a[x]) for x in FACT_ORDER[p]))
  condition(k,"fact-source",ref(source_key(f["source"])))
 return dict(profile="NOEMA-B11-DRT-CARRIER/0.1",case_id="B11",header=header,updates=updates)

if __name__=="__main__":
 print(json.dumps(author(Path(sys.argv[1]).read_bytes()),ensure_ascii=False,indent=2))
