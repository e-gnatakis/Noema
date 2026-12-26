"""Finite B11 recursive typed AST projection from actual tree nodes only."""
import hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).parent
sys.path.insert(0,str(HERE.parent/"b11-canonical-01"))
import checkpoint as cp
from checkpoint_shapes import OBJECTS,FACT_ARGS,PROPOSITION_ARGS
PROFILE="NOEMA-B11-AST-CARRIER/0.1";HEADER_KINDS={"Participant","Turn","SourceAnnotation"}
PLACEMENT={k:t for t,keys in {
"t1":["B11:claim-slot:staging-reduction","P1","claim_1",cp.INIT_KEY],
"t2":["B11:report:1"],"t3":["P2","claim_2","O2","RUN2","B11:corr:1","Q1","B11:scope:3"],
"t4":["B11:update:1"],"t6":["E2","MAG2","G6"],"t7":["M7","BMS7","T7","S7","D7","SC7"],
"t8":["B11:current:8","B11:report:2"]}.items()for k in keys}
ANNOTATION_FACTS={"independent-check-absent":"t3","scope-owner":"t3","measurement-context":"t7","measurement-target":"t7","target-owner":"t7","disputed-owner":"t7","current-owner":"t8"}
READING_KIND={"MeasurementTargetAlternatives":"T7","DisputedStatusAlternatives":"D7","ScopeAlternatives":"S3","CurrentReferentAlternatives":"CR8"}
class Invalid(ValueError):
    def __init__(self,stage):super().__init__("invalid AST carrier");self.stage=stage
def need(v,stage="mapping"):
    if not v:raise Invalid(stage)
def structural(raw):
    try:
        need(type(raw)is bytes and 0<len(raw)<=cp.LIMIT,"structural")
        g=json.loads(raw.decode("utf-8"),object_pairs_hook=cp.pairs,parse_constant=cp.invalid_constant)
    except(ValueError,TypeError,KeyError,UnicodeError,RecursionError,OverflowError)as e:raise Invalid("structural")from e
    flat=[]
    def visit(n,path,depth):
        need(depth<=24 and type(n)is dict and cp.ident(n.get("id"))and isinstance(n.get("ctor"),str),"structural")
        ctor=n["ctor"];flat.append((n,path));need(len(flat)<=2048,"structural")
        common={"id","ctor"}
        if ctor=="Case":fields=common|{"profile","case_id","children"}
        elif ctor in("Header","Discourse","Arguments","Readings","RefSet"):fields=common|{"children"}
        elif ctor=="TurnBlock":fields=common|{"turn","speaker","children"}
        elif ctor=="Role":fields=common|{"role","value"}
        elif ctor in("Origin","Literal"):fields=common|{"value"}
        elif ctor=="Ref":fields=common|{"target"}
        elif ctor.startswith("Object:")and ctor[7:]in OBJECTS or ctor.startswith("Fact:")and ctor[5:]in FACT_ARGS or ctor.startswith("Reading:")and ctor[8:]in READING_KIND.values():fields=common|{"canonical_key","children"}
        else:raise Invalid("structural")
        need(set(n)==fields,"structural")
        if "canonical_key"in n:need(cp.ident(n["canonical_key"]),"structural")
        if ctor=="Role":need(cp.ident(n["role"]),"structural")
        if ctor=="Literal":need(cp.scalar(n["value"])or type(n["value"])is int or n["value"]is None,"structural")
        if ctor=="Ref":need(cp.ident(n["target"]),"structural")
        if "children"in n:
            need(type(n["children"])is list and len(n["children"])<=2048,"structural")
            for i,c in enumerate(n["children"]):visit(c,path+"/children/"+str(i),depth+1)
        if ctor in("Role","Origin"):visit(n["value"],path+"/value",depth+1)
        if ctor=="TurnBlock":
            visit(n["turn"],path+"/turn",depth+1);visit(n["speaker"],path+"/speaker",depth+1)
            need(n["turn"]["ctor"]==n["speaker"]["ctor"]=="Ref","structural")
    visit(g,"",0)
    need(g["ctor"]=="Case"and g["profile"]==PROFILE and g["case_id"]=="B11"and len(g["children"])==2 and [c["ctor"]for c in g["children"]]==["Header","Discourse"],"structural")
    h,d=g["children"];need(len(d["children"])==8 and all(b["ctor"]=="TurnBlock"for b in d["children"]),"structural")
    return g,flat
def identity(flat):
    nodes={};paths={};keys=set()
    for n,p in flat:
        need(n["id"]not in nodes,"identity");nodes[n["id"]]=n;paths[n["id"]]=p
        if "canonical_key"in n:need(n["canonical_key"]not in keys,"identity");keys.add(n["canonical_key"])
    for n,p in flat:
        if n["ctor"]=="Ref":need(n["target"]in nodes,"identity")
    return nodes,paths
def chain(g,nodes):
    h,d=g["children"];scopes=[h,*d["children"]];direct={};scope_of={};rank={s["id"]:i for i,s in enumerate(scopes)}
    for i,s in enumerate(scopes):
        for r in s["children"]:
            need(r["ctor"].startswith(("Object:","Fact:")),"mapping")
            kind=r["ctor"][7:]if r["ctor"].startswith("Object:")else"Fact"
            need((i==0)==(kind in HEADER_KINDS),"mapping")
            direct[r["id"]]=r;scope_of[r["id"]]=s["id"]
    turnmeta={}
    for r in h["children"]:
        if r["ctor"]=="Object:Turn":
            seq=[c["value"]for c in r["children"]if c["ctor"]=="Role"and c["role"]=="sequence"];speaker=[c["value"]for c in r["children"]if c["ctor"]=="Role"and c["role"]=="speaker_id"]
            need(len(seq)==len(speaker)==1 and seq[0]["ctor"]=="Literal"and type(seq[0]["value"])is int and speaker[0]["ctor"]=="Ref","chain")
            sid=speaker[0]["target"];need(sid in direct and direct[sid]["ctor"]=="Object:Participant"and scope_of[sid]==h["id"],"chain")
            turnmeta[r["id"]]=(seq[0]["value"],sid,r["canonical_key"])
    need(len(turnmeta)==8,"chain");turns={h["id"]:None}
    for i,b in enumerate(d["children"],1):
        turn=b["turn"]["target"];speaker=b["speaker"]["target"]
        need(turn in turnmeta and turnmeta[turn][0]==i and turnmeta[turn][1]==speaker,"chain")
        turns[b["id"]]=turnmeta[turn][2]
    return direct,scope_of,rank,turns
def mapping(g,nodes,paths,direct,scope_of,rank,turns,digest):
    h,d=g["children"];structure={g["id"],h["id"],d["id"]}
    for b in d["children"]:structure.update((b["id"],b["turn"]["id"],b["speaker"]["id"]))
    consumed=set(structure);records={};objects=[];facts=[];origins=[]
    def trace(r):return dict(record_node=r["id"],scope_id=scope_of[r["id"]],record_path=paths[r["id"]],node_ids=set(),ref_target_ids=set(),source_target_ids=set())
    def use(n,tr):
        need(n["id"]not in consumed);consumed.add(n["id"]);tr["node_ids"].add(n["id"])
    def rolemap(children):
        roles={};os=[]
        for c in children:
            if c["ctor"]=="Role":need(c["role"]not in roles);roles[c["role"]]=c
            elif c["ctor"]=="Origin":os.append(c)
            else:raise Invalid("mapping")
        return roles,os
    def target(n,allowed,tr):
        need(n["ctor"]=="Ref");use(n,tr);rid=n["target"];need(rid in direct)
        r=direct[rid];need(r["ctor"].startswith("Object:")and r["ctor"][7:]in allowed and rank[scope_of[rid]]<=rank[tr["scope_id"]])
        tr["ref_target_ids"].add(rid);return r
    def source(n,tr):
        use(n,tr);r=target(n["value"],("Turn","SourceAnnotation"),tr);need(scope_of[r["id"]]==h["id"])
        tr["source_target_ids"].add(r["id"])
        return dict(kind="turn",turn_id=r["canonical_key"])if r["ctor"]=="Object:Turn"else dict(kind="annotation",annotation_id=r["canonical_key"])
    def literal(n,spec,tr):
        need(n["ctor"]=="Literal");use(n,tr);v=n["value"]
        try:cp.shape(v,spec,[])
        except(ValueError,TypeError,KeyError,UnicodeError,RecursionError)as e:raise Invalid("mapping")from e
        return v
    def read_role(r,spec,tr,owner_kind=None):
        use(r,tr);return value(r["value"],spec,tr,owner_kind)
    def reading(r,kind,tr):
        need(r["ctor"]=="Reading:"+READING_KIND[kind]);use(r,tr);roles,os=rolemap(r["children"]);need(not os)
        shape={"reading_label":"text"}
        if kind=="MeasurementTargetAlternatives":shape["target_ref"]=("ref",("MeasurementAspect","BroaderMeasurementScopeDescriptor"))
        if kind=="CurrentReferentAlternatives":shape["included_fact_refs"]=("array",("ref",("ClaimVersion","Proposition","Observation","Export","MagnitudeUnresolvedQualification","OpenCausalQuestion")),1,6)
        need(set(roles)==set(shape))
        return dict(reading_id=r["canonical_key"],**{k:read_role(roles[k],s,tr)for k,s in shape.items()})
    def value(n,spec,tr,owner_kind=None):
        if isinstance(spec,str):return literal(n,spec,tr)
        if isinstance(spec,dict):
            need(n["ctor"]=="Arguments");use(n,tr);roles,os=rolemap(n["children"]);need(not os and set(roles)==set(spec))
            return {k:read_role(roles[k],s,tr)for k,s in spec.items()}
        op=spec[0]
        if op=="ref":return target(n,spec[1],tr)["canonical_key"]
        if op=="array":
            item=spec[1];need(n["ctor"]in("Readings","RefSet"));use(n,tr);cs=n["children"];need(spec[2]<=len(cs)<=spec[3])
            if owner_kind in READING_KIND:need(n["ctor"]=="Readings");return [reading(c,owner_kind,tr)for c in cs]
            need(n["ctor"]=="RefSet"and item[0]=="ref");out=[target(c,item[1],tr)["canonical_key"]for c in cs];need(len(out)==len(set(out)));return out
        raise Invalid("mapping")
    def final(t):return {k:sorted(v)if isinstance(v,set)else v for k,v in t.items()}
    for rid,r in direct.items():
        key=r["canonical_key"];ctor=r["ctor"];t=trace(r);turn=turns[scope_of[rid]];use(r,t);roles,os=rolemap(r["children"])
        if ctor.startswith("Fact:"):
            pred=ctor[5:];need(key.startswith("B11:fact:")and set(roles)==set(FACT_ARGS[pred])and len(os)==1)
            args={k:read_role(roles[k],s,t)for k,s in FACT_ARGS[pred].items()}
            src=source(os[0],t);expected=src["turn_id"]if src["kind"]=="turn"else ANNOTATION_FACTS.get(key[len("B11:fact:"):])
            need(turn==expected);facts.append(dict(fact_id=key,predicate=pred,arguments=args,source=src))
        else:
            kind=ctor[7:];need(kind in HEADER_KINDS or PLACEMENT.get(key)==turn)
            out={"turn_id":key}if kind=="Turn"else{}if kind=="InitialCurrent"else{"id":key,"type":kind}
            if kind=="InitialCurrent":need(key==cp.INIT_KEY)
            if kind=="Proposition":
                need(set(roles)=={"predicate","arguments"});pred=read_role(roles["predicate"],"text",t);need(pred in PROPOSITION_ARGS)
                out.update(predicate=pred,arguments=read_role(roles["arguments"],PROPOSITION_ARGS[pred],t))
            else:
                rem={k:v for k,v in OBJECTS[kind].items()if k not in out};need(set(roles)==set(rem))
                for k,s in rem.items():out[k]=read_role(roles[k],s,t,kind if k=="readings"else None)
            if "source_turn"in out:need(out["source_turn"]==turn)
            if kind=="OpenCausalQuestion":need(out["introduced_at"]==turn)
            need(1<=len(os)<=8);src=[source(o,t)for o in os];need(len({cp.compact(s)for s in src})==len(src))
            objects.append(out);origins.append(dict(object_key=key,origins=src))
        records[key]=final(t)
    need(consumed==set(nodes))
    covered=[i for t in records.values()for i in t["node_ids"]];need(len(set(covered))==len(covered)and not structure.intersection(covered)and structure.union(covered)==set(nodes))
    doc=dict(profile=cp.PROFILE,case_id="B11",objects=objects,facts=facts,object_origins=origins)
    try:cp.structural(doc)
    except(ValueError,TypeError,KeyError,UnicodeError,RecursionError)as e:raise Invalid("mapping")from e
    blocks=[dict(block_id=b["id"],turn_ref_node=b["turn"]["id"],speaker_ref_node=b["speaker"]["id"],turn_target=b["turn"]["target"],speaker_target=b["speaker"]["target"])for b in d["children"]]
    return cp.normalized(doc),dict(profile="NOEMA-B11-AST-TRACE/0.1",carrier_sha256=digest,root_id=g["id"],header_id=h["id"],discourse_id=d["id"],blocks=blocks,structure_node_ids=sorted(structure),records=records)
def project_ast(raw):
    g,flat=structural(raw);nodes,paths=identity(flat);direct,scope,rank,turns=chain(g,nodes)
    return mapping(g,nodes,paths,direct,scope,rank,turns,hashlib.sha256(raw).hexdigest())
def check_ast(raw):
    r=dict(profile=PROFILE,case_id="B11",accepted=False,carrier_stages={k:"NOT_EVALUATED"for k in("structural","identity","chain","mapping")},carrier_trace="NOT_EVALUATED",trace_summary=None,canonical=None,authorization_established=False);st=r["carrier_stages"]
    try:
        g,flat=structural(raw);st["structural"]="PASS";nodes,paths=identity(flat);st["identity"]="PASS"
        direct,scope,rank,turns=chain(g,nodes);st["chain"]="PASS";d,t=mapping(g,nodes,paths,direct,scope,rank,turns,hashlib.sha256(raw).hexdigest());st["mapping"]="PASS"
    except Invalid as e:st[e.stage]="FAIL";return r
    r["carrier_trace"]="LOCAL_RESOLVED";r["trace_summary"]=dict(carrier_sha256=t["carrier_sha256"],records=len(t["records"]),covered_ast_nodes=len(nodes),structural_nodes=len(t["structure_node_ids"]),ordered_blocks=len(t["blocks"]))
    r["canonical"]=cp.check(cp.compact(d).encode());r["accepted"]=r["canonical"]["accepted"];return r
def projection_bundle(raw):
    d,t=project_ast(raw);return dict(projection=d,trace=t,canonical=cp.check(cp.compact(d).encode()))
def replay_trace(raw,doc,trace):
    d,t=project_ast(raw);need(d==doc and t==trace);return True
