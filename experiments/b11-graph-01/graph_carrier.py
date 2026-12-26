"""Finite B11 graph projection, from actual local nodes/edges only."""
import hashlib,json,sys
from pathlib import Path
from collections import defaultdict
HERE=Path(__file__).parent
sys.path.insert(0,str(HERE.parent/"b11-canonical-01"))
import checkpoint as cp
from checkpoint_shapes import OBJECTS,FACT_ARGS,PROPOSITION_ARGS
PROFILE="NOEMA-B11-GRAPH-CARRIER/0.1"
KINDS=set(OBJECTS)|{"Fact","Reading"}
EDGE_KINDS={"role","object_origin","fact_source"}
class GraphInvalid(ValueError):
    def __init__(self,stage):super().__init__("invalid graph carrier");self.stage=stage
def need(v,stage="mapping"):
    if not v:raise GraphInvalid(stage)
def structural(raw):
    try:g=cp.parse(raw)
    except (ValueError,TypeError,KeyError,UnicodeError,RecursionError,OverflowError)as e:raise GraphInvalid("structural")from e
    need(type(g)is dict and set(g)=={"profile","case_id","nodes","edges"}and g["profile"]==PROFILE and g["case_id"]=="B11","structural")
    need(type(g["nodes"])is list and 1<=len(g["nodes"])<=256 and type(g["edges"])is list and len(g["edges"])<=1024,"structural")
    for n in g["nodes"]:
        need(type(n)is dict and set(n)=={"id","kind","canonical_key","attributes"}and cp.ident(n["id"])and cp.ident(n["canonical_key"])and isinstance(n["kind"],str)and n["kind"]in KINDS,"structural")
        attrs=n["attributes"];need(type(attrs)is dict and len(attrs)<=32,"structural")
        for k,v in attrs.items():need(cp.ident(k)and(cp.scalar(v)or type(v)is int or v is None),"structural")
    for e in g["edges"]:
        need(type(e)is dict and set(e)=={"id","kind","from","to","role"}and all(cp.ident(e[k])for k in ("id","from","to","role"))and isinstance(e["kind"],str)and e["kind"]in EDGE_KINDS,"structural")
    return g
def identity(g):
    nodes={};keys=set();all_ids=set();tuples=set();outgoing=defaultdict(list)
    for n in g["nodes"]:
        need(n["id"]not in all_ids and n["canonical_key"]not in keys,"identity")
        all_ids.add(n["id"]);keys.add(n["canonical_key"]);nodes[n["id"]]=n
    for e in g["edges"]:
        t=(e["kind"],e["from"],e["to"],e["role"])
        need(e["id"]not in all_ids and t not in tuples and e["from"]in nodes and e["to"]in nodes,"identity")
        all_ids.add(e["id"]);tuples.add(t);outgoing[e["from"]].append(e)
    return nodes,outgoing
def project_mapping(g,nodes,outgoing,raw_digest):
    used_edges=set();owned_readings=set();used_attrs=defaultdict(set)
    objects=[];facts=[];origins=[];trace={}
    def new_trace(n):return {"record_node":n["id"],"node_ids":{n["id"]},"edge_ids":set(),"source_node_ids":set()}
    def attr(n,k,spec):
        need(k in n["attributes"]and k not in used_attrs[n["id"]]);v=n["attributes"][k]
        try:cp.shape(v,spec,[])
        except (ValueError,TypeError,KeyError,UnicodeError,RecursionError):raise GraphInvalid("mapping")
        used_attrs[n["id"]].add(k);return v
    def select(n,kind,role,allowed,lo,hi,tr):
        es=[e for e in outgoing[n["id"]]if e["kind"]==kind and e["role"]==role]
        need(lo<=len(es)<=hi);targets=[]
        for e in es:
            t=nodes[e["to"]];need(t["kind"]in allowed and e["id"]not in used_edges)
            used_edges.add(e["id"]);tr["edge_ids"].add(e["id"]);tr["node_ids"].add(t["id"]);targets.append(t)
            if kind!="role":tr["source_node_ids"].add(t["id"])
        return targets
    def ref(n,path,types,tr):return select(n,"role",path,types,1,1,tr)[0]["canonical_key"]
    def source(n):return {"kind":"turn","turn_id":n["canonical_key"]}if n["kind"]=="Turn"else{"kind":"annotation","annotation_id":n["canonical_key"]}
    def reading(r,shape,tr):
        need(r["id"]not in owned_readings);owned_readings.add(r["id"])
        out={"reading_id":r["canonical_key"]}
        for key,spec in shape.items():
            if key!="reading_id":out[key]=field(r,key,spec,tr)
        return out
    def field(n,path,spec,tr):
        if isinstance(spec,str):return attr(n,path,spec)
        if isinstance(spec,dict):return {k:field(n,path+"."+k,s,tr)for k,s in spec.items()}
        op=spec[0]
        if op=="ref":return ref(n,path,spec[1],tr)
        if op=="array":
            item=spec[1]
            if path=="readings":
                ts=select(n,"role",path,("Reading",),spec[2],spec[3],tr)
                return [reading(t,item,tr)for t in ts]
            need(isinstance(item,tuple)and item[0]=="ref")
            return [t["canonical_key"]for t in select(n,"role",path,item[1],spec[2],spec[3],tr)]
        if op in("proposition_arguments","fact_arguments"):
            registry=PROPOSITION_ARGS if op=="proposition_arguments"else FACT_ARGS
            p=n["attributes"].get("predicate");need(isinstance(p,str)and p in registry)
            return field(n,path,registry[p],tr)
        raise GraphInvalid("mapping")
    def final_trace(tr):return {k:sorted(v)if isinstance(v,set)else v for k,v in tr.items()}
    for n in g["nodes"]:
        kind=n["kind"];key=n["canonical_key"]
        if kind=="Reading":continue
        tr=new_trace(n)
        if kind=="Fact":
            need(key.startswith("B11:fact:"))
            out={"fact_id":key,"predicate":attr(n,"predicate","text")}
            need(out["predicate"]in FACT_ARGS)
            out["arguments"]=field(n,"arguments",FACT_ARGS[out["predicate"]],tr)
            out["source"]=source(select(n,"fact_source","source",("Turn","SourceAnnotation"),1,1,tr)[0])
            facts.append(out)
        else:
            if kind=="Turn":out={"turn_id":key}
            elif kind=="InitialCurrent":
                need(key==cp.INIT_KEY);out={}
            else:out={"id":key,"type":kind}
            for name,spec in OBJECTS[kind].items():
                if name not in out:out[name]=field(n,name,spec,tr)
            objects.append(out)
            os=select(n,"object_origin","origin",("Turn","SourceAnnotation"),1,8,tr)
            origins.append({"object_key":key,"origins":[source(t)for t in os]})
        trace[key]=final_trace(tr)
    need(owned_readings=={n["id"]for n in g["nodes"]if n["kind"]=="Reading"})
    need(used_edges=={e["id"]for e in g["edges"]})
    need(all(used_attrs[n["id"]]==set(n["attributes"])for n in g["nodes"]))
    # The complete direct local trace covers all actual candidate carriers;
    # node ID recurrence across traces is permitted, edge recurrence is not.
    traced_nodes={i for t in trace.values()for i in t["node_ids"]}
    traced_edges=[i for t in trace.values()for i in t["edge_ids"]]
    need(traced_nodes==set(nodes)and len(traced_edges)==len(set(traced_edges))==len(g["edges"]))
    document={"profile":cp.PROFILE,"case_id":"B11","objects":objects,"facts":facts,"object_origins":origins}
    # Structural mapping into the canonical shape never loads author gold.
    try:cp.structural(document)
    except (ValueError,TypeError,KeyError,UnicodeError,RecursionError)as e:raise GraphInvalid("mapping")from e
    return cp.normalized(document),{"profile":"NOEMA-B11-GRAPH-TRACE/0.1","graph_sha256":raw_digest,"records":trace}
def project_graph(raw):
    """Graph-derived projection and exact trace only; no canonical gold load."""
    g=structural(raw);nodes,out=identity(g)
    return project_mapping(g,nodes,out,hashlib.sha256(raw).hexdigest())
def check_graph(raw):
    r={"profile":PROFILE,"case_id":"B11","accepted":False,"graph_stages":{k:"NOT_EVALUATED"for k in ("structural","identity","mapping")},"carrier_trace":"NOT_EVALUATED","trace_summary":None,"canonical":None,"authorization_established":False}
    st=r["graph_stages"]
    try:
        g=structural(raw);st["structural"]="PASS";nodes,out=identity(g);st["identity"]="PASS"
        doc,trace=project_mapping(g,nodes,out,hashlib.sha256(raw).hexdigest());st["mapping"]="PASS"
    except GraphInvalid as e:
        st[e.stage]="FAIL";return r
    r["carrier_trace"]="LOCAL_RESOLVED"
    r["trace_summary"]={"graph_sha256":trace["graph_sha256"],"records":len(trace["records"]),"covered_nodes":len(g["nodes"]),"covered_edges":len(g["edges"])}
    r["canonical"]=cp.check(cp.compact(doc).encode());r["accepted"]=r["canonical"]["accepted"]
    return r
def projection_bundle(raw):
    doc,trace=project_graph(raw)
    canonical=cp.check(cp.compact(doc).encode())
    return {"projection":doc,"trace":trace,"canonical":canonical}
def replay_trace(raw,projection,trace):
    actual,local=project_graph(raw)
    need(actual==projection and local==trace)
    return True
