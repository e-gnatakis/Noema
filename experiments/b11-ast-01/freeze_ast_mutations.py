"""Generate exact recursive AST carrier controls before adapter implementation."""
import copy,hashlib,json
from pathlib import Path
HERE=Path(__file__).parent
AUTHOR_SHA="1d49e7bbac0f522c4c7b8a09a2dd21503123367ae7476ad5547f90d8ca3c2c0d"
def encode(d):return json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def base():
    raw=(HERE/"author-ast.json").read_bytes();assert hashlib.sha256(raw).hexdigest()==AUTHOR_SHA;return json.loads(raw)
def walk(n):
    yield n
    for v in n.get("children",[]):yield from walk(v)
    for k in ("value","turn","speaker"):
        if isinstance(n.get(k),dict):yield from walk(n[k])
def record(g,k):return next(n for n in walk(g)if n.get("canonical_key")==k)
def role(n,k):return next(c for c in n["children"]if c["ctor"]=="Role"and c["role"]==k)
def mutate(g,op):
    x=copy.deepcopy(g);kind=op["kind"]
    if kind=="same":return encode(x)
    if kind=="rename_permute":
        nodes=list(walk(x));ids={n["id"]:f"ren{i+1}"for i,n in enumerate(nodes)}
        for n in nodes:
            n["id"]=ids[n["id"]]
            if n["ctor"]=="Ref":n["target"]=ids[n["target"]]
            if "children"in n and n["ctor"]not in("Case","Discourse"):n["children"].reverse()
        return encode(x)
    if kind=="raw":
        return {"utf8":b"\xff","duplicate_json":b'{"profile":"x","profile":"y"}',"nonfinite":b'{"x":NaN}',"oversize":b" "*1000001,"too_deep":b"["*25+b"0"+b"]"*25}[op["name"]]
    if kind=="swap_blocks":
        rows=x["children"][1]["children"];a,b=op["indices"];rows[a],rows[b]=rows[b],rows[a]
    elif kind=="block_target":
        x["children"][1]["children"][op["index"]][op["field"]]["target"]=record(x,op["value_key"])["id"]
    elif kind=="add_header":x["children"][0]["children"].append(op["node"])
    else:
        n=record(x,op["key"])
        if kind in("drop_record","move_record"):
            parent=next(p for p in walk(x)if n in p.get("children",[]));parent["children"].remove(n)
            if kind=="move_record":x["children"][1]["children"][op["index"]]["children"].append(n)
        elif kind=="set_record":n[op["field"]]=op["value"]
        elif kind=="drop_role":
            parent=n if "within"not in op else role(n,op["within"])["value"];parent["children"].remove(role(parent,op["role"]))
        elif kind=="duplicate_role":
            parent=n if "within"not in op else role(n,op["within"])["value"];r=copy.deepcopy(role(parent,op["role"]))
            if op.get("new_ids"):
                for i,z in enumerate(walk(r)):z["id"]=f"extra{i+1}"
            parent["children"].append(r)
        elif kind=="add_child":n["children"].append(op["child"])
        elif kind=="origin_target":
            o=next(c for c in n["children"]if c["ctor"]=="Origin");o["value"]["target"]=record(x,op["value_key"])["id"]
        else:
            parent=n if "within"not in op else role(n,op["within"])["value"];r=role(parent,op["role"]);v=r["value"]
            if kind=="ref_target":v["target"]=record(x,op["value_key"])["id"]if "value_key"in op else op["value"]
            elif kind=="set_literal":v["value"]=op["value"]
            elif kind=="set_role_name":r["role"]=op["value"]
            elif kind=="wrong_value_ctor":
                r["value"]={"id":v["id"],"ctor":"Literal","value":op["value"]}
            elif kind=="remove_ref_member":
                tid=record(x,op["value_key"])["id"];v["children"]=[z for z in v["children"]if z.get("target")!=tid]
            else:raise ValueError("unknown mutation")
    return encode(x)
def inventory():
    g=base();rows=[]
    def add(name,op,stage=None):
        raw=mutate(g,op);rows.append(dict(name=name,operation=op,accepted=stage is None,required_failed_stage=stage,input_sha256=hashlib.sha256(raw).hexdigest(),input_bytes=len(raw)))
    add("positive_authored",dict(kind="same"));add("positive_local_rename_permutation",dict(kind="rename_permute"))
    for n in walk(g):
        if n["ctor"].startswith("Fact:"):add("missing_fact:"+n["canonical_key"],dict(kind="drop_record",key=n["canonical_key"]),"canonical_positive_completeness")
    def f(s):return "B11:fact:"+s
    def ref(n,k,r,value=None,ref=None,stage="mapping",within=None):add(n,dict(kind="ref_target",key=k,role=r,**({"value_key":ref}if ref else{"value":value}),**({"within":within}if within else{})),stage)
    def lit(n,k,r,value,stage="canonical_roles",within=None):add(n,dict(kind="set_literal",key=k,role=r,value=value,**({"within":within}if within else{})),stage)
    add("broken_order",dict(kind="swap_blocks",indices=[1,2]),"chain")
    add("wrong_turn",dict(kind="block_target",index=2,field="turn",value_key="t4"),"chain")
    add("wrong_speaker",dict(kind="block_target",index=2,field="speaker",value_key="A"),"chain")
    add("duplicate_global_id",dict(kind="set_record",key="O2",field="id",value=record(g,"RUN2")["id"]),"identity")
    add("duplicate_canonical_key",dict(kind="set_record",key="O2",field="canonical_key",value="RUN2"),"identity")
    add("duplicate_role_same_ids",dict(kind="duplicate_role",key="O2",role="run_ref"),"identity")
    add("duplicate_role_new_ids",dict(kind="duplicate_role",key="O2",role="run_ref",new_ids=True),"mapping")
    add("unknown_ctor",dict(kind="set_record",key="O2",field="ctor",value="Object:Unknown"),"structural")
    add("drop_dangling_run",dict(kind="drop_record",key="RUN2"),"identity")
    add("missing_role",dict(kind="drop_role",key="O2",role="run_ref"),"mapping")
    add("unknown_role",dict(kind="set_role_name",key="O2",role="run_ref",value="ghost"),"mapping")
    ref("dangling","O2","run_ref",value="ghost",stage="identity")
    ref("wrong_ref_type","O2","run_ref",ref="P2")
    add("literal_in_ref_role",dict(kind="wrong_value_ctor",key="O2",role="run_ref",value="RUN2"),"mapping")
    ref("future_content_ref","claim_1","content_ref",ref="P2")
    ref("wrong_prior_valid_ref","claim_2","content_ref",ref="P1",stage="canonical_roles")
    add("wrong_placement",dict(kind="move_record",key="B11:update:1",index=2),"mapping")
    add("missing_proposition_metric",dict(kind="drop_role",key="P2",within="arguments",role="metric"),"mapping")
    lit("wrong_metric","P2","metric","latency",within="arguments")
    ref("wrong_d16_proposition",f("recorded-scope-limit"),"proposition",ref="P1",stage="canonical_roles")
    add("invented_t8_source",dict(kind="add_child",key="B11:report:2",child={"id":"extra1","ctor":"Role","role":"source","value":{"id":"extra2","ctor":"Ref","target":record(g,"A")["id"]}}),"mapping")
    add("wrong_origin_type",dict(kind="origin_target",key="P2",value_key="P1"),"mapping")
    add("wrong_valid_origin",dict(kind="origin_target",key="P2",value_key="t4"),"canonical_source_origins")
    add("wrong_fact_source_turn",dict(kind="origin_target",key=f("recorded-scope-limit"),value_key="t4"),"mapping")
    add("wrong_valid_annotation",dict(kind="origin_target",key=f("independent-check-absent"),value_key="B11:plural-gold-v0.1"),"canonical_source_origins")
    add("missing_reading",dict(kind="drop_record",key="B11:T7:magnitude_only"),"mapping")
    add("reading_wrong_ctor",dict(kind="set_record",key="B11:T7:magnitude_only",field="ctor",value="Reading:D7"),"mapping")
    ref("reading_wrong_valid_target","B11:T7:magnitude_only","target_ref",ref="BMS7",stage="canonical_roles")
    add("cr8_q1_removed",dict(kind="remove_ref_member",key="B11:R8:plus_open_causal_question",role="included_fact_refs",value_key="Q1"),"canonical_roles")
    add("reading_illicit_origin",dict(kind="add_child",key="B11:T7:magnitude_only",child={"id":"extra1","ctor":"Origin","value":{"id":"extra2","ctor":"Ref","target":record(g,"t7")["id"]}}),"mapping")
    lit("boolean_sequence","t1","sequence",True,"structural")
    lit("wrong_numeric_sequence","t3","sequence",4,"chain")
    lit("selected_parent","T7","selected_reading","B11:T7:magnitude_only","mapping")
    add("extra_header_participant",dict(kind="add_header",node={"id":"extra1","ctor":"Object:Participant","canonical_key":"Ghost","children":[{"id":"extra2","ctor":"Origin","value":{"id":"extra3","ctor":"Ref","target":record(g,"t1")["id"]}}]}),"canonical_positive_completeness")
    for n in ("utf8","duplicate_json","nonfinite","oversize","too_deep"):add(n,dict(kind="raw",name=n),"structural")
    assert len({r["name"]for r in rows})==len(rows)
    return dict(profile="NOEMA-B11-AST-MUTATION-FREEZE/0.1",author_ast_sha256=AUTHOR_SHA,grammar_sha256=hashlib.sha256((HERE/"AST-SPECIFICATION.md").read_bytes()).hexdigest(),method="Pre-adapter actual tree mutations, exact bytes and predeclared failure stages; authored migration, not blind inference.",cases=rows)
if __name__=="__main__":print(json.dumps(inventory(),ensure_ascii=False,indent=2))
