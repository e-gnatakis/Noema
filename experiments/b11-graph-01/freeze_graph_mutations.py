"""Generate exact graph-carrier mutation controls before adapter implementation."""
import copy,hashlib,json
from pathlib import Path
HERE=Path(__file__).parent
GRAPH_SHA="00d7d9c5ef1b53543d3c95967fd2904115f8528da5b5811029d9384c3abaa522"
def encode(d):return json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def base():
    raw=(HERE/"author-graph.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest()==GRAPH_SHA
    return json.loads(raw)
def node(g,k):return next(n for n in g["nodes"]if n["canonical_key"]==k)
def edge(g,source,kind,role,target=None):
    sid=node(g,source)["id"];tid=node(g,target)["id"]if target is not None else None
    return next(e for e in g["edges"]if e["from"]==sid and e["kind"]==kind and e["role"]==role and(tid is None or e["to"]==tid))
def mutate(g,op):
    x=copy.deepcopy(g);kind=op["kind"]
    if kind=="same":return encode(x)
    if kind=="rename_permute":
        ids={n["id"]:f"rn{i+1}"for i,n in enumerate(x["nodes"])}
        for n in x["nodes"]:n["id"]=ids[n["id"]]
        for i,e in enumerate(x["edges"]):e["id"]=f"re{i+1}";e["from"]=ids[e["from"]];e["to"]=ids[e["to"]]
        x["nodes"].reverse();x["edges"].reverse();return encode(x)
    if kind=="raw":
        return {"utf8":b"\xff","duplicate_json":b'{"profile":"x","profile":"y"}',"nonfinite":b'{"x":NaN}',"oversize":b" "*1000001,"too_deep":b"["*17+b"0"+b"]"*17}[op["name"]]
    if kind=="drop_node":
        n=node(x,op["key"]);nid=n["id"];x["nodes"].remove(n)
        if op.get("incident"):x["edges"]=[e for e in x["edges"]if nid not in(e["from"],e["to"])]
    elif kind=="duplicate_node":
        n=copy.deepcopy(node(x,op["key"]))
        if "id"in op:n["id"]=op["id"]
        x["nodes"].append(n)
    elif kind=="add_node":x["nodes"].append(op["node"])
    elif kind=="set_node":node(x,op["key"])[op["field"]]=op["value"]
    elif kind=="set_attr":node(x,op["key"])["attributes"][op["field"]]=op["value"]
    elif kind=="del_attr":del node(x,op["key"])["attributes"][op["field"]]
    elif kind=="add_edge":
        e={"id":op["id"],"kind":op["edge_kind"],"from":node(x,op["source"])["id"],"to":node(x,op["target"])["id"],"role":op["role"]}
        x["edges"].append(e)
    else:
        e=edge(x,op["source"],op["edge_kind"],op["role"],op.get("target"))
        if kind=="drop_edge":x["edges"].remove(e)
        elif kind=="duplicate_edge":
            e=copy.deepcopy(e)
            if "id"in op:e["id"]=op["id"]
            x["edges"].append(e)
        elif kind=="set_edge":
            e[op["field"]]=node(x,op["value_key"])["id"]if "value_key"in op else op["value"]
        else:raise ValueError("unknown graph mutation")
    return encode(x)
def inventory():
    g=base();rows=[]
    def add(name,op,stage=None):
        raw=mutate(g,op);rows.append(dict(name=name,operation=op,accepted=stage is None,required_failed_stage=stage,input_sha256=hashlib.sha256(raw).hexdigest(),input_bytes=len(raw)))
    add("positive_authored_graph",dict(kind="same"));add("positive_local_rename_permutation",dict(kind="rename_permute"))
    for n in g["nodes"]:
        if n["kind"]=="Fact":add("missing_fact:"+n["canonical_key"],dict(kind="drop_node",key=n["canonical_key"],incident=True),"canonical_positive_completeness")
    def f(s):return "B11:fact:"+s
    def drop(name,s,k,r,t=None,stage="mapping"):
        op=dict(kind="drop_edge",source=s,edge_kind=k,role=r)
        if t is not None:op["target"]=t
        add(name,op,stage)
    def replace(name,s,k,r,target,stage="mapping",t=None):
        op=dict(kind="set_edge",source=s,edge_kind=k,role=r,field="to",value_key=target)
        if t is not None:op["target"]=t
        add(name,op,stage)
    def fresh(name,s,k,r,target,stage="mapping"):
        add(name,dict(kind="add_edge",id="newedge",source=s,edge_kind=k,role=r,target=target),stage)
    add("drop_dangling_object",dict(kind="drop_node",key="RUN2",incident=False),"identity")
    add("drop_object_and_edges",dict(kind="drop_node",key="RUN2",incident=True),"mapping")
    add("duplicate_local_node",dict(kind="duplicate_node",key="O2"),"identity")
    add("duplicate_canonical_key",dict(kind="duplicate_node",key="O2",id="newnode"),"identity")
    add("duplicate_local_edge",dict(kind="duplicate_edge",source="O2",edge_kind="role",role="run_ref"),"identity")
    add("duplicate_edge_tuple",dict(kind="duplicate_edge",source="O2",edge_kind="role",role="run_ref",id="newedge"),"identity")
    add("local_node_edge_collision",dict(kind="set_node",key="O2",field="id",value=g["edges"][0]["id"]),"identity")
    add("dangling_edge",dict(kind="set_edge",source="O2",edge_kind="role",role="run_ref",field="to",value="ghost"),"identity")
    drop("missing_required_ref","O2","role","run_ref")
    replace("wrong_effect_ref_kind","Q1","role","effect_ref","P2")
    fresh("multiple_role_edges","claim_2","role","introduced_by","A")
    fresh("unknown_role_edge","O2","role","metric","P2")
    fresh("bad_origin_role","O2","object_origin","invented","t2")
    drop("missing_fact_source",f("recorded-scope-limit"),"fact_source","source")
    fresh("multiple_fact_sources",f("recorded-scope-limit"),"fact_source","source","t4")
    replace("fact_source_wrong_kind",f("recorded-scope-limit"),"fact_source","source","P2")
    replace("fact_source_wrong_valid_turn",f("recorded-scope-limit"),"fact_source","source","t4","canonical_source_origins")
    drop("missing_object_origin","P2","object_origin","origin")
    replace("object_origin_wrong_valid_turn","P2","object_origin","origin","t4","canonical_source_origins")
    replace("object_origin_wrong_kind","P2","object_origin","origin","P1")
    replace("wrong_valid_claim_ref","claim_2","role","content_ref","P1","canonical_roles")
    replace("wrong_scope_limit_proposition",f("recorded-scope-limit"),"role","arguments.proposition","P1","canonical_roles")
    replace("wrong_reading_target","B11:T7:magnitude_only","role","target_ref","BMS7","canonical_roles")
    drop("reading_owner_missing","T7","role","readings","B11:T7:magnitude_only")
    fresh("reading_owner_multiple","D7","role","readings","B11:T7:magnitude_only")
    fresh("reading_origin_invented","B11:T7:magnitude_only","object_origin","origin","t7")
    add("orphan_reading",dict(kind="add_node",node={"id":"newnode","kind":"Reading","canonical_key":"ghostreading","attributes":{"reading_label":"ghost"}}),"mapping")
    fresh("cr8_old_claim_invented","B11:R8:observation_plus_qualification","role","included_fact_refs","claim_1","canonical_roles")
    drop("cr8_q1_removed","B11:R8:plus_open_causal_question","role","included_fact_refs","Q1","canonical_roles")
    add("reading_selected_child",dict(kind="set_attr",key="B11:T7:magnitude_only",field="selected",value="yes"),"mapping")
    add("parent_selected",dict(kind="set_attr",key="T7",field="selected_reading",value="B11:T7:magnitude_only"),"mapping")
    add("reference_hidden_as_attr",dict(kind="set_attr",key="O2",field="run_ref",value="RUN2"),"mapping")
    add("current_report_invented_source",dict(kind="set_attr",key="B11:report:2",field="source",value="A"),"mapping")
    add("missing_literal_predicate",dict(kind="del_attr",key=f("recorded-scope-limit"),field="predicate"),"mapping")
    add("wrong_literal_metric",dict(kind="set_attr",key="P2",field="arguments.metric",value="latency"),"canonical_roles")
    add("wrong_turn_numeric_sequence",dict(kind="set_attr",key="t3",field="sequence",value=4),"canonical_identity")
    replace("premature_adoption","B11:update:1","role","source_turn","t3","canonical_current_use")
    for n in ("utf8","duplicate_json","nonfinite","oversize","too_deep"):add(n,dict(kind="raw",name=n),"structural")
    assert len({r["name"]for r in rows})==len(rows)
    return dict(profile="NOEMA-B11-GRAPH-MUTATION-FREEZE/0.1",author_graph_sha256=GRAPH_SHA,grammar_sha256=hashlib.sha256((HERE/"GRAPH-SPECIFICATION.md").read_bytes()).hexdigest(),method="Pre-adapter deterministic actual graph mutations, exact bytes and expected failed stages. Author graph derived from reviewed case, not blind inference.",cases=rows)
if __name__=="__main__":print(json.dumps(inventory(),ensure_ascii=False,indent=2))
