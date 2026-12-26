"""Generate exact finite mutation inventory before implementing the validator."""
import copy,hashlib,json
from pathlib import Path
HERE=Path(__file__).parent
GOLD_SHA="c24063662c41afb66a1fa7af45058c1d5499ffb04578aa63f99f10d83bc60043"
def encode(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")
def base():
    raw=(HERE/"author-canonical-case.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest()==GOLD_SHA
    return json.loads(raw)
def object_key(o):return o.get("id",o.get("turn_id","B11:initial:A:staging-reduction"))
def idx(d,group,key):
    keyfn={"objects":object_key,"facts":lambda x:x["fact_id"],"object_origins":lambda x:x["object_key"]}[group]
    return next(i for i,x in enumerate(d[group])if keyfn(x)==key)
def mutate(d,op):
    x=copy.deepcopy(d);kind=op["kind"]
    if kind=="same":return encode(x)
    if kind=="reverse_sets":
        for group in ("objects","facts","object_origins"):x[group].reverse()
        for o in x["objects"]:
            if "readings"in o:
                o["readings"].reverse()
                for r in o["readings"]:
                    if "included_fact_refs"in r:r["included_fact_refs"].reverse()
        for o in x["object_origins"]:o["origins"].reverse()
        return encode(x)
    if kind=="raw":
        return {"invalid_utf8":b"\xff","duplicate_json_name":b'{"profile":"x","profile":"y"}',"nonfinite":b'{"x":NaN}',"oversize":b" "*1000001,"too_deep":b"["*17+b"0"+b"]"*17}[op["name"]]
    group=op["group"];key=op["key"];i=idx(x,group,key)
    if kind=="delete_record":del x[group][i]
    elif kind=="duplicate_record":x[group].append(copy.deepcopy(x[group][i]))
    elif kind=="append_record":x[group].append(op["value"])
    else:
        target=x[group][i];path=op["path"]
        for p in path[:-1]:target=target[p]
        if kind=="set":target[path[-1]]=op["value"]
        elif kind=="delete":del target[path[-1]]
        elif kind=="append":target[path[-1]].append(op["value"])
        else:raise ValueError("unknown mutation")
    return encode(x)
def inventory():
    d=base();rows=[]
    def add(name,op,stage=None):
        raw=mutate(d,op);rows.append(dict(name=name,operation=op,accepted=stage is None,required_failed_stage=stage,input_sha256=hashlib.sha256(raw).hexdigest(),input_bytes=len(raw)))
    add("positive_exact",dict(kind="same"));add("positive_permuted_sets",dict(kind="reverse_sets"))
    for group,keyfn in (("objects",object_key),("facts",lambda x:x["fact_id"]),("object_origins",lambda x:x["object_key"])):
        for r in d[group]:
            k=keyfn(r);add("missing:"+group+":"+k,dict(kind="delete_record",group=group,key=k),"positive_completeness")
    def set_(name,group,key,path,value,stage="roles"):add(name,dict(kind="set",group=group,key=key,path=path,value=value),stage)
    def delete(name,group,key,path,stage="structural"):add(name,dict(kind="delete",group=group,key=key,path=path),stage)
    def append(name,group,key,path,value,stage):add(name,dict(kind="append",group=group,key=key,path=path,value=value),stage)
    def f(s):return "B11:fact:"+s
    for group,key in (("objects","O2"),("facts",f("recorded-scope-limit")),("object_origins","A")):
        add("duplicate:"+group,dict(kind="duplicate_record",group=group,key=key),"identity")
    set_("turn_sequence_duplicate","objects","t2",["sequence"],1,"identity")
    set_("turn_speaker_wrong","objects","t2",["speaker_id"],"C")
    set_("observation_wrong_ref_kind","objects","O2",["run_ref"],"E2","references")
    set_("recorded_in_literal_not_id","facts",f("run-scope"),["arguments","run"],"staging_run_2","references")
    set_("recorded_scope_rebound","facts",f("recorded-scope-limit"),["arguments","proposition"],"P1")
    set_("broad_metric_wrong","objects","P1",["arguments","metric"],"latency")
    set_("narrow_metric_wrong","objects","P2",["arguments","metric"],"latency")
    set_("assertion_swapped_actor","facts",f("narrow-assertion"),["arguments","participant"],"A")
    set_("source_wrong_valid_turn","facts",f("narrow-assertion"),["source","turn_id"],"t4","source_origins")
    set_("origin_wrong_valid_turn","object_origins","P2",["origins",0,"turn_id"],"t4","source_origins")
    set_("origin_dangling","object_origins","P2",["origins",0,"turn_id"],"t99","references")
    set_("annotation_wrong_kind","facts",f("independent-check-absent"),["source","annotation_id"],"A","references")
    append("origin_duplicate","object_origins","P2",["origins"],{"kind":"turn","turn_id":"t3"},"identity")
    set_("wrong_origin_key","object_origins","P2",["object_key"],"ghost","references")
    set_("report_original_source_swap","objects","B11:report:1",["source"],"C")
    set_("report_current_invented_source","objects","B11:report:2",["source"],"A","structural")
    set_("nonendorsement_changes_to_denial","facts",f("nonendorsement-original"),["predicate"],"denies_content","structural")
    set_("causal_question_changed_to_nonrelation","facts",f("causal-open"),["predicate"],"causal_nonrelation","structural")
    set_("false_telemetry","facts",f("independent-check-absent"),["predicate"],"negative_telemetry","structural")
    set_("other_run_result_fabricated","facts",f("scope-owner"),["predicate"],"no_reduction_other_runs","structural")
    set_("magnitude_numeric_value","objects","MAG2",["value"],42,"structural")
    set_("bms7_unknown_field","objects","BMS7",["chosen"],True,"structural")
    delete("bms7_missing_anchor","objects","BMS7",["anchored_to_mention"])
    set_("status_attribution_wrong_kind","facts",f("attributed-status"),["arguments","target"],"O2","references")
    set_("status_condition_id_rebound","facts",f("status-condition"),["arguments","id"],"S7","references")
    set_("status_condition_evidence_wrong_kind","objects","SC7",["evidence_ref"],"P2","references")
    set_("status_condition_kind_wrong","objects","SC7",["condition_kind"],"completed")
    set_("t7_target_pair_wrong","objects","T7",["readings",0,"target_ref"],"BMS7")
    set_("t7_reading_id_duplicate","objects","T7",["readings",1,"reading_id"],"B11:T7:magnitude_only","identity")
    set_("reading_id_object_collision","objects","T7",["readings",0,"reading_id"],"P2","identity")
    set_("t7_wrong_owner_kind","objects","T7",["owner_ref"],"B","references")
    set_("t7_wrong_owner_fact","facts",f("target-owner"),["arguments","owner_ref"],"B")
    set_("t7_child_selection","objects","T7",["readings",0,"selected"],True,"structural")
    set_("t7_parent_selected","objects","T7",["selected_reading"],"B11:T7:magnitude_only","structural")
    set_("t7_parent_state_wrong","objects","T7",["selection_state"],"resolved")
    set_("d7_null_target_not_absent","objects","D7",["readings",0,"target_ref"],None,"structural")
    set_("s3_reading_label_wrong","objects","B11:scope:3",["readings",0,"reading_label"],"other_runs_no_reduction")
    delete("cr8_q1_removed","objects","B11:current:8",["readings",1,"included_fact_refs",-1],"roles")
    append("cr8_original_added","objects","B11:current:8",["readings",0,"included_fact_refs"],"claim_1","roles")
    append("cr8_duplicate_ref","objects","B11:current:8",["readings",0,"included_fact_refs"],"P2","identity")
    set_("correction_actor_swapped","objects","B11:corr:1",["author"],"A","current_use")
    set_("adoption_actor_wrong","objects","B11:update:1",["participant"],"B","current_use")
    set_("adoption_premature","objects","B11:update:1",["source_turn"],"t3","current_use")
    set_("adoption_stale_prior","objects","B11:update:1",["prior_version_ref"],"claim_2","current_use")
    set_("adoption_wrong_context_type","objects","B11:update:1",["target_context_id"],"P1","references")
    set_("adoption_wrong_fact_source_turn","facts",f("adoption-turn"),["arguments","source_turn"],"t3","current_use")
    set_("adoption_fact_prior_wrong","facts",f("current-update"),["arguments","prior_version_ref"],"claim_2","current_use")
    set_("history_wrong_ref","facts",f("retained-history"),["arguments","version_ref"],"claim_2","current_use")
    extra=copy.deepcopy(d["facts"][0]);extra["fact_id"]="B11:fact:extra"
    add("extra_known_fact",dict(kind="append_record",group="facts",key=d["facts"][0]["fact_id"],value=extra),"positive_completeness")
    extra={"id":"extra","type":"Participant"};add("extra_known_object",dict(kind="append_record",group="objects",key="A",value=extra),"positive_completeness")
    for n in ("invalid_utf8","duplicate_json_name","nonfinite","oversize","too_deep"):add(n,dict(kind="raw",name=n),"structural")
    assert len({r["name"]for r in rows})==len(rows)
    return dict(profile="NOEMA-B11-CANONICAL-MUTATION-FREEZE/0.1",gold_sha256=GOLD_SHA,contract_sha256=hashlib.sha256((HERE/"PROPOSED-CHECKPOINT.md").read_bytes()).hexdigest(),method="Author source fixture and precode deterministic mutations. Required failed stage is predeclared; other stages may also fail. All exact input SHA-256 values frozen before validator.",cases=rows)
if __name__=="__main__":print(json.dumps(inventory(),ensure_ascii=False,indent=2))
