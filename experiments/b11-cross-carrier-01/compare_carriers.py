"""Actual finite authored graph/DRT/AST comparison, not model benchmarking."""
import argparse,hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).parent
for n in ("canonical","graph","drt","ast"):sys.path.insert(0,str(HERE.parent/("b11-"+n+"-01")))
import checkpoint as cp
import graph_carrier as graph
import drt_carrier as drt
import ast_carrier as ast
import freeze_graph_mutations as gm
import freeze_drt_mutations as dm
import freeze_ast_mutations as am
PLAN_SHA="e9724cbf2bb00f5724557e7a96971a0e69fbb57f127319d51830bbfed7635c2a"
ARMS={"graph":(graph.project_graph,graph.GraphInvalid,gm),"drt":(drt.project_drt,drt.Invalid,dm),"ast":(ast.project_ast,ast.Invalid,am)}
def digest(raw):return hashlib.sha256(raw).hexdigest()
def require(b):
    if not b:raise ValueError("cross-carrier pin or expected outcome mismatch")
def encode(v):return cp.compact(v).encode()
def load_plan():
    raw=(HERE/"comparison-plan.json").read_bytes();require(digest(raw)==PLAN_SHA)
    p=json.loads(raw);require(p["canonical_author_sha256"]==cp.GOLD_SHA)
    return p
def load_inputs(name,pin):
    d=HERE.parent/("b11-"+name+"-01");raw=(d/("author-"+name+".json")).read_bytes();inv=(d/(name+"-mutation-inventory.json")).read_bytes()
    require(digest(raw)==pin["author_sha256"] and len(raw)==pin["author_bytes"] and digest(inv)==pin["mutation_inventory_sha256"])
    return raw,{r["name"]:r for r in json.loads(inv)["cases"]}
def actual_input(name,arm,loaded):
    raw,rows=loaded
    if arm["selector"]=="RAW_AUTHOR":b=raw
    else:
        row=rows[arm["selector"]];require(row["input_sha256"]==arm["input_sha256"]and row["required_failed_stage"]==arm["verdict"])
        b=ARMS[name][2].mutate(json.loads(raw),row["operation"])
    require(digest(b)==arm["input_sha256"]and len(b)==arm["input_bytes"]);return b
def evaluate(name,raw,arm):
    project,invalid,_=ARMS[name];r=dict(input_sha256=digest(raw),input_bytes=len(raw),compact_json_bytes=len(encode(json.loads(raw))),local_projection="REJECTED",local_failed_stage=None,projection_sha256=None,projection_bytes=None,trace_sha256=None,trace_records=None,canonical_accepted=None,canonical_failed_stages=None)
    try:doc,trace=project(raw)
    except invalid as e:
        r["local_failed_stage"]=e.stage;require(arm["projection_sha256"]is None and arm["verdict"]==e.stage)
        return r,None
    b=encode(doc);r.update(local_projection="RESOLVED",projection_sha256=digest(b),projection_bytes=len(b),trace_sha256=digest(encode(trace)),trace_records=len(trace["records"]))
    require(r["projection_sha256"]==arm["projection_sha256"])
    semantic=cp.check(b);r["canonical_accepted"]=semantic["accepted"];r["canonical_failed_stages"]=[k for k,v in semantic["stages"].items()if v=="FAIL"]
    # Preserve the actual locally projected disputed fields for readable inspection.
    f=next((x for x in doc["facts"]if x["fact_id"]=="B11:fact:recorded-scope-limit"),None)
    r["recorded_scope_limit"]=f
    r["p2_object_origins"]=next((o["origins"]for o in doc["object_origins"]if o["object_key"]=="P2"),None)
    if arm["verdict"]=="ACCEPTED":require(semantic["accepted"])
    else:require(not semantic["accepted"]and arm["verdict"].startswith("canonical_")and arm["verdict"][len("canonical_"):]in r["canonical_failed_stages"])
    return r,b
def run():
    p=load_plan();loaded={n:load_inputs(n,pin)for n,pin in p["carrier_pins"].items()};cases=[]
    for c in p["cases"]:
        rows={};projected={}
        for name,arm in c["arms"].items():
            rows[name],projected[name]=evaluate(name,actual_input(name,arm,loaded[name]),arm)
        pairwise={}
        names=list(ARMS)
        for i,a in enumerate(names):
            for b in names[i+1:]:
                x,y=projected[a],projected[b];pairwise[a+"__"+b]="NOT_EVALUATED"if None in(x,y)else"EQUAL"if x==y else"DIFFERENT"
        all_equal="NOT_EVALUATED"if None in projected.values()else"EQUAL"if len(set(projected.values()))==1 else"DIFFERENT"
        require(pairwise==c["expected_pairwise"]and all_equal==c["expected_all_equal"])
        cases.append(dict(name=c["name"],arms=rows,pairwise_exact_projection=pairwise,all_projection_equal=all_equal,all_canonical_accepted=all(x["canonical_accepted"]is True for x in rows.values())))
    return dict(profile="NOEMA-B11-CROSS-CARRIER-REPORT/0.1",plan_sha256=PLAN_SHA,canonical_author_sha256=cp.GOLD_SHA,cases=cases,all_preregistered_expectations_met=True,scope="Three authored finite carriers and deterministic previously frozen controls. Exact semantic projection equality is distinct from canonical source-case acceptance. Local traces not authenticated; no general language, candidate ranking, model/token or underlying truth claim.")
def summary(r):
    print("B11 finite cross-carrier comparison")
    print("Case | Graph canonical | DRT canonical | AST canonical | All exact projections equal")
    for c in r["cases"]:
        def display(a):
            if a["local_projection"]=="REJECTED":return "local reject ("+a["local_failed_stage"]+")"
            return "accepted"if a["canonical_accepted"]else"reject ("+",".join(a["canonical_failed_stages"])+")"
        print(c["name"]+" | "+" | ".join(display(c["arms"][n])for n in ARMS)+" | "+c["all_projection_equal"])
    print("\nEqual projections can omit the same required fact, carry the same wrong role, or use the same wrong source. Equality is not source fidelity.")
    print("Broken carriers produce no comparable projection. Every resolved carrier trace remains local; no underlying telemetry or general ranking is established.")
    p=r["cases"][0]["arms"];print("Original authored bytes / compact JSON bytes (descriptive, not token or quality scores): "+", ".join(n+" "+str(p[n]["input_bytes"])+"/"+str(p[n]["compact_json_bytes"])for n in ARMS))
if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("--summary",action="store_true");args=a.parse_args()
    try:
        r=run()
        if args.summary:summary(r)
        else:print(json.dumps(r,ensure_ascii=False,indent=2))
    except (ValueError,TypeError,KeyError,UnicodeError,RuntimeError,OSError)as e:
        print("Comparison failed or input pin mismatched",file=sys.stderr);raise SystemExit(2)
