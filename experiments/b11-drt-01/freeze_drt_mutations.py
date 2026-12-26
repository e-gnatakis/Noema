"""Generate exact DRT carrier controls before adapter implementation."""
import copy,hashlib,json
from pathlib import Path
HERE=Path(__file__).parent
AUTHOR_SHA="91b09c54126b5b0248a57750d43625b2d1080b53b5a31132ad7f74177d9b2ad6"
def encode(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def base():
    raw=(HERE/"author-drt.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest()==AUTHOR_SHA
    return json.loads(raw)
def scopes(g):return [g["header"],*g["updates"]]
def referent(g,k):return next(r for s in scopes(g)for r in s["referents"]if r["canonical_key"]==k)
def condition(g,key,pred,target=None):
    rid=referent(g,key)["id"];tid=referent(g,target)["id"]if target else None
    return next((s,c)for s in scopes(g)for c in s["conditions"]if c["predicate"]==pred and c["args"][0]=={"ref":rid}and(tid is None or {"ref":tid}in c["args"][1:]))
def mutate(g,op):
    x=copy.deepcopy(g);kind=op["kind"]
    if kind=="same":return encode(x)
    if kind=="rename_permute":
        ids={s["id"]:f"scope{i+1}"for i,s in enumerate(scopes(x))}
        ids.update({r["id"]:f"r{i+1}"for i,r in enumerate(r for s in scopes(x)for r in s["referents"])})
        ids.update({c["id"]:f"c{i+1}"for i,c in enumerate(c for s in scopes(x)for c in s["conditions"])})
        for s in scopes(x):
            s["id"]=ids[s["id"]]
            for k in ("parent","turn_ref","speaker_ref"):
                if s.get(k)is not None:s[k]=ids[s[k]]
            for r in s["referents"]:r["id"]=ids[r["id"]]
            for c in s["conditions"]:
                c["id"]=ids[c["id"]]
                for a in c["args"]:
                    if "ref"in a:a["ref"]=ids[a["ref"]]
            s["referents"].reverse();s["conditions"].reverse()
        return encode(x)
    if kind=="raw":
        return {"utf8":b"\xff","duplicate_json":b'{"profile":"x","profile":"y"}',"nonfinite":b'{"x":NaN}',"oversize":b" "*1000001,"too_deep":b"["*17+b"0"+b"]"*17}[op["name"]]
    if kind=="swap_updates":
        a,b=op["indices"];x["updates"][a],x["updates"][b]=x["updates"][b],x["updates"][a]
    elif kind=="set_update":
        s=x["updates"][op["index"]];s[op["field"]]=referent(x,op["value_key"])["id"]if "value_key"in op else op["value"]
    elif kind=="drop_referent":
        r=referent(x,op["key"]);rid=r["id"]
        s=next(s for s in scopes(x)if r in s["referents"]);s["referents"].remove(r)
        if op.get("owned"):s["conditions"]=[c for c in s["conditions"]if c["args"][0]!={"ref":rid}]
    elif kind=="duplicate_referent":
        r=copy.deepcopy(referent(x,op["key"]));s=next(s for s in scopes(x)if r in s["referents"])
        if "id"in op:r["id"]=op["id"]
        s["referents"].append(r)
    elif kind=="move_record":
        r=referent(x,op["key"]);s=next(s for s in scopes(x)if r in s["referents"]);new=x["updates"][op["index"]]
        cs=[c for c in s["conditions"]if c["args"][0]=={"ref":r["id"]}]
        s["referents"].remove(r);new["referents"].append(r);s["conditions"]=[c for c in s["conditions"]if c not in cs];new["conditions"].extend(cs)
    else:
        s,c=condition(x,op["key"],op["predicate"],op.get("target"))
        if kind=="drop_condition":s["conditions"].remove(c)
        elif kind=="duplicate_condition":
            c=copy.deepcopy(c)
            if "id"in op:c["id"]=op["id"]
            s["conditions"].append(c)
        elif kind=="set_arg":c["args"][op["index"]]={"ref":referent(x,op["value_key"])["id"]}if "value_key"in op else op["value"]
        elif kind=="append_arg":c["args"].append(op["value"])
        elif kind=="swap_args":
            a,b=op["indices"];c["args"][a],c["args"][b]=c["args"][b],c["args"][a]
        elif kind=="set_predicate":c["predicate"]=op["value"]
        else:raise ValueError("unknown mutation")
    return encode(x)
def inventory():
    g=base();rows=[]
    def add(name,op,stage=None):
        raw=mutate(g,op);rows.append(dict(name=name,operation=op,accepted=stage is None,required_failed_stage=stage,input_sha256=hashlib.sha256(raw).hexdigest(),input_bytes=len(raw)))
    add("positive_authored",dict(kind="same"));add("positive_local_rename_permutation",dict(kind="rename_permute"))
    for s in scopes(g):
        for r in s["referents"]:
            if r["kind"]=="Fact":add("missing_fact:"+r["canonical_key"],dict(kind="drop_referent",key=r["canonical_key"],owned=True),"canonical_positive_completeness")
    def f(s):return "B11:fact:"+s
    def drop(n,k,p,t=None,stage="mapping"):add(n,dict(kind="drop_condition",key=k,predicate=p,**({"target":t}if t else{})),stage)
    def replace(n,k,p,i,value=None,ref=None,stage="mapping",target=None):
        add(n,dict(kind="set_arg",key=k,predicate=p,index=i,**({"value_key":ref}if ref else{"value":value}),**({"target":target}if target else{})),stage)
    def swap(n,k,p,a,b,stage="mapping"):add(n,dict(kind="swap_args",key=k,predicate=p,indices=[a,b]),stage)
    add("broken_order",dict(kind="swap_updates",indices=[1,2]),"chain")
    add("broken_parent",dict(kind="set_update",index=3,field="parent",value="ghost"),"chain")
    add("first_parent_not_null",dict(kind="set_update",index=0,field="parent",value=g["updates"][1]["id"]),"chain")
    add("wrong_update_speaker",dict(kind="set_update",index=2,field="speaker_ref",value_key="A"),"chain")
    add("wrong_update_turn",dict(kind="set_update",index=2,field="turn_ref",value_key="t4"),"chain")
    add("duplicate_referent_id",dict(kind="duplicate_referent",key="O2"),"identity")
    add("duplicate_canonical_key",dict(kind="duplicate_referent",key="O2",id="newref"),"identity")
    add("duplicate_condition_id",dict(kind="duplicate_condition",key="O2",predicate="object:Observation"),"identity")
    add("duplicate_condition_term",dict(kind="duplicate_condition",key="O2",predicate="object:Observation",id="newcond"),"identity")
    add("drop_dangling_run",dict(kind="drop_referent",key="RUN2",owned=True),"identity")
    drop("missing_object_condition","O2","object:Observation")
    replace("dangling_argument","O2","object:Observation",1,{"ref":"ghost"},stage="identity")
    replace("wrong_ref_type","O2","object:Observation",1,ref="P2")
    replace("ref_tag_used_as_literal","O2","object:Observation",1,{"literal":"RUN2"})
    replace("future_content_ref","claim_1","object:ClaimVersion",1,ref="P2")
    replace("wrong_prior_valid_ref","claim_2","object:ClaimVersion",1,ref="P1",stage="canonical_roles")
    swap("report_role_swap",f("initial-report"),"fact:reports",2,3,"canonical_roles")
    add("report_extra_arg",dict(kind="append_arg",key="B11:report:2",predicate="object:CurrentReportEvent",value={"literal":"A"}),"mapping")
    drop("missing_fact_source",f("recorded-scope-limit"),"fact-source")
    replace("wrong_origin_type","P2","object-origin",1,ref="P1")
    replace("valid_wrong_origin","P2","object-origin",1,ref="t4",stage="canonical_source_origins")
    replace("wrong_fact_source_turn",f("recorded-scope-limit"),"fact-source",1,ref="t4")
    replace("wrong_valid_annotation",f("independent-check-absent"),"fact-source",1,ref="B11:plural-gold-v0.1",stage="canonical_source_origins")
    drop("missing_reading_member","T7","reading-member","B11:T7:magnitude_only")
    replace("wrong_member_type","T7","reading-member",1,ref="M7",target="B11:T7:magnitude_only")
    replace("wrong_reading_scope","B11:T7:magnitude_only","reading:T7",2,ref="BMS7",stage="canonical_roles")
    drop("cr8_q1_removed","B11:R8:plus_open_causal_question","reading-includes","Q1",stage="canonical_roles")
    replace("wrong_d16_proposition",f("recorded-scope-limit"),"fact:reported_recording_scope_limited_to",1,ref="P1",stage="canonical_roles")
    replace("wrong_t3_literal_metric","P2","object:Proposition",3,{"literal":"latency"},stage="canonical_roles")
    add("unknown_predicate",dict(kind="set_predicate",key="O2",predicate="object:Observation",value="object:Unknown"),"mapping")
    add("wrong_placement",dict(kind="move_record",key="B11:update:1",index=2),"mapping")
    replace("bool_turn_sequence","t1","object:Turn",1,{"literal":True},stage="structural")
    for n in ("utf8","duplicate_json","nonfinite","oversize","too_deep"):add(n,dict(kind="raw",name=n),"structural")
    assert len({r["name"]for r in rows})==len(rows)
    return dict(profile="NOEMA-B11-DRT-MUTATION-FREEZE/0.1",author_drt_sha256=AUTHOR_SHA,grammar_sha256=hashlib.sha256((HERE/"DRT-SPECIFICATION.md").read_bytes()).hexdigest(),method="Pre-adapter deterministic actual carrier mutations and exact input SHA/declared stage. Authored migration, not blind inference.",cases=rows)
if __name__=="__main__":print(json.dumps(inventory(),ensure_ascii=False,indent=2))
