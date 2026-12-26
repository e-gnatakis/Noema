"""Finite ordered B11 DRT-like carrier; actual positional conditions only."""
import hashlib,sys
from pathlib import Path
from collections import defaultdict
HERE=Path(__file__).parent
sys.path.insert(0,str(HERE.parent/"b11-canonical-01"))
import checkpoint as cp
from checkpoint_shapes import OBJECTS,FACT_ARGS,PROPOSITION_ARGS
PROFILE="NOEMA-B11-DRT-CARRIER/0.1";HEADER_KINDS={"Participant","Turn","SourceAnnotation"}
KINDS=set(OBJECTS)|{"Fact","Reading"}
PLACEMENT={k:t for t,keys in {
"t1":[ "B11:claim-slot:staging-reduction","P1","claim_1",cp.INIT_KEY],
"t2":["B11:report:1"],
"t3":["P2","claim_2","O2","RUN2","B11:corr:1","Q1","B11:scope:3"],
"t4":["B11:update:1"],"t6":["E2","MAG2","G6"],
"t7":["M7","BMS7","T7","S7","D7","SC7"],
"t8":["B11:current:8","B11:report:2"]}.items()for k in keys}
ANNOTATION_FACTS={"independent-check-absent":"t3","scope-owner":"t3","measurement-context":"t7","measurement-target":"t7","target-owner":"t7","disputed-owner":"t7","current-owner":"t8"}
READING_KIND={"MeasurementTargetAlternatives":"T7","DisputedStatusAlternatives":"D7","ScopeAlternatives":"S3","CurrentReferentAlternatives":"CR8"}
class Invalid(ValueError):
    def __init__(self,stage):super().__init__("invalid DRT carrier");self.stage=stage
def need(v,stage="mapping"):
    if not v:raise Invalid(stage)
def structural(raw):
    try:g=cp.parse(raw)
    except (ValueError,TypeError,KeyError,UnicodeError,RecursionError,OverflowError)as e:raise Invalid("structural")from e
    need(type(g)is dict and set(g)=={"profile","case_id","header","updates"}and g["profile"]==PROFILE and g["case_id"]=="B11","structural")
    need(type(g["updates"])is list and len(g["updates"])==8,"structural")
    scopes=[g["header"],*g["updates"]];n=c=0
    for i,s in enumerate(scopes):
        fields={"id","referents","conditions"}if i==0 else{"id","referents","conditions","parent","turn_ref","speaker_ref"}
        need(type(s)is dict and set(s)==fields and cp.ident(s["id"]),"structural")
        if i:need((s["parent"]is None or cp.ident(s["parent"]))and cp.ident(s["turn_ref"])and cp.ident(s["speaker_ref"]),"structural")
        need(type(s["referents"])is list and type(s["conditions"])is list,"structural")
        n+=len(s["referents"]);c+=len(s["conditions"]);need(n<=256 and c<=1024,"structural")
        for r in s["referents"]:
            need(type(r)is dict and set(r)=={"id","kind","canonical_key"}and cp.ident(r["id"])and cp.ident(r["canonical_key"])and isinstance(r["kind"],str)and r["kind"]in KINDS,"structural")
        for co in s["conditions"]:
            need(type(co)is dict and set(co)=={"id","predicate","args"}and cp.ident(co["id"])and cp.ident(co["predicate"])and type(co["args"])is list and 1<=len(co["args"])<=16,"structural")
            for a in co["args"]:
                need(type(a)is dict and(set(a)=={"ref"}and cp.ident(a["ref"])or set(a)=={"literal"}and(cp.scalar(a["literal"])or type(a["literal"])is int or a["literal"]is None)),"structural")
    return g
def identity(g):
    ids=set();keys=set();refs={};scope_of={};rank={};conditions=defaultdict(list);all_conditions={}
    scopes=[g["header"],*g["updates"]]
    for i,s in enumerate(scopes):
        need(s["id"]not in ids,"identity");ids.add(s["id"]);rank[s["id"]]=i
        for r in s["referents"]:
            need(r["id"]not in ids and r["canonical_key"]not in keys,"identity")
            ids.add(r["id"]);keys.add(r["canonical_key"]);refs[r["id"]]=r;scope_of[r["id"]]=s["id"]
        terms=set()
        for c in s["conditions"]:
            term=cp.compact([c["predicate"],c["args"]]);need(c["id"]not in ids and term not in terms,"identity")
            ids.add(c["id"]);terms.add(term);all_conditions[c["id"]]=(s["id"],c)
    for sid,c in all_conditions.values():
        for a in c["args"]:
            if "ref"in a:need(a["ref"]in refs,"identity")
        need("ref"in c["args"][0],"mapping");owner=c["args"][0]["ref"]
        need(scope_of[owner]==sid,"mapping")
        conditions[owner].append(c)
    return refs,scope_of,rank,conditions,all_conditions
def ordered_chain(g,refs,scope_of,conditions):
    h=g["header"]["id"];turnmeta={}
    for rid,r in refs.items():
        if scope_of[rid]==h and r["kind"]=="Turn":
            c=[c for c in conditions[rid]if c["predicate"]=="object:Turn"]
            need(len(c)==1,"chain");a=c[0]["args"]
            need(len(a)==3 and type(a[1].get("literal"))is int and "ref"in a[2]and refs[a[2]["ref"]]["kind"]=="Participant"and scope_of[a[2]["ref"]]==h,"chain")
            turnmeta[rid]=(a[1]["literal"],a[2]["ref"],r["canonical_key"])
    need(len(turnmeta)==8,"chain")
    previous=None;turn_by_scope={h:None}
    for i,s in enumerate(g["updates"],1):
        need(s["parent"]==previous and s["turn_ref"]in turnmeta,"chain");seq,speaker,key=turnmeta[s["turn_ref"]]
        need(seq==i and s["speaker_ref"]==speaker,"chain");turn_by_scope[s["id"]]=key;previous=s["id"]
    return turn_by_scope
def mapping(g,refs,scope_of,rank,conditions,all_conditions,turns,digest):
    h=g["header"]["id"];used=set();owned=set();records={};objects=[];facts=[];origins=[]
    for rid,r in refs.items():need((scope_of[rid]==h)==(r["kind"]in HEADER_KINDS));need(r["kind"]in HEADER_KINDS or r["kind"]in("Fact","Reading")or PLACEMENT.get(r["canonical_key"])==turns[scope_of[rid]])
    for sid,c in all_conditions.values():
        for a in c["args"]:
            if "ref"in a:need(rank[scope_of[a["ref"]]]<=rank[sid])
    def trace(r):return dict(record_referent=r["id"],scope_id=scope_of[r["id"]],referent_ids={r["id"]},condition_ids=set(),source_referent_ids=set())
    def choose(r,p,lo,hi,tr):
        cs=[c for c in conditions[r["id"]]if c["predicate"]==p];need(lo<=len(cs)<=hi)
        for c in cs:
            need(c["id"]not in used);used.add(c["id"]);tr["condition_ids"].add(c["id"])
            tr["referent_ids"].update(a["ref"]for a in c["args"]if "ref"in a)
        return cs
    def read(a,spec):
        if isinstance(spec,str):
            need("literal"in a);v=a["literal"]
            try:cp.shape(v,spec,[])
            except(ValueError,TypeError,KeyError,UnicodeError,RecursionError):raise Invalid("mapping")
            return v
        need(spec[0]=="ref" and "ref"in a);r=refs[a["ref"]];need(r["kind"]in spec[1]);return r["canonical_key"]
    def read_fields(args,shape):
        need(len(args)==len(shape));return {k:read(a,s)for (k,s),a in zip(shape.items(),args)}
    def source(a,tr):
        need("ref"in a);r=refs[a["ref"]];need(r["kind"]in("Turn","SourceAnnotation")and scope_of[r["id"]]==h)
        tr["source_referent_ids"].add(r["id"])
        return dict(kind="turn",turn_id=r["canonical_key"])if r["kind"]=="Turn"else dict(kind="annotation",annotation_id=r["canonical_key"])
    def reading(r,owner_kind,tr):
        need(r["kind"]=="Reading"and r["id"]not in owned and scope_of[r["id"]]==tr["scope_id"]);owned.add(r["id"])
        kind=READING_KIND[owner_kind];a=choose(r,"reading:"+kind,1,1,tr)[0]["args"]
        out={"reading_id":r["canonical_key"]}
        if kind=="T7":
            out.update(read_fields(a[1:],{"reading_label":"text","target_ref":("ref",("MeasurementAspect","BroaderMeasurementScopeDescriptor"))}))
        else:out.update(read_fields(a[1:],{"reading_label":"text"}))
        if kind=="CR8":
            rows=choose(r,"reading-includes",1,6,tr);inc=[]
            for c in rows:
                need(len(c["args"])==2);inc.append(read(c["args"][1],("ref",("ClaimVersion","Proposition","Observation","Export","MagnitudeUnresolvedQualification","OpenCausalQuestion"))))
            need(len(inc)==len(set(inc)));out["included_fact_refs"]=inc
        return out
    def finalize(tr):return {k:sorted(v)if isinstance(v,set)else v for k,v in tr.items()}
    for rid,r in refs.items():
        key=r["canonical_key"];kind=r["kind"]
        if kind=="Reading":continue
        tr=trace(r);turn=turns[scope_of[rid]]
        if kind=="Fact":
            need(key.startswith("B11:fact:"));fcs=[c for c in conditions[rid]if c["predicate"].startswith("fact:")];need(len(fcs)==1)
            pred=fcs[0]["predicate"][5:];need(pred in FACT_ARGS)
            a=choose(r,"fact:"+pred,1,1,tr)[0]["args"]
            args=read_fields(a[1:],FACT_ARGS[pred])
            a=choose(r,"fact-source",1,1,tr)[0]["args"];need(len(a)==2);src=source(a[1],tr)
            expected=src["turn_id"]if src["kind"]=="turn"else ANNOTATION_FACTS.get(key[len("B11:fact:"):])
            need(turn==expected);facts.append(dict(fact_id=key,predicate=pred,arguments=args,source=src))
        else:
            a=choose(r,"object:"+kind,1,1,tr)[0]["args"]
            out={"turn_id":key}if kind=="Turn"else{}if kind=="InitialCurrent"else{"id":key,"type":kind}
            if kind=="InitialCurrent":need(key==cp.INIT_KEY)
            if kind=="Proposition":
                need(len(a)>=2);p=read(a[1],"text");need(p in PROPOSITION_ARGS)
                out.update(predicate=p,arguments=read_fields(a[2:],PROPOSITION_ARGS[p]))
            else:
                rem={k:v for k,v in OBJECTS[kind].items()if k not in out and k!="readings"}
                out.update(read_fields(a[1:],rem))
            if kind in READING_KIND:
                rows=choose(r,"reading-member",2,2,tr);rs=[]
                for c in rows:
                    a=c["args"];need(len(a)==2 and "ref"in a[1]);rs.append(reading(refs[a[1]["ref"]],kind,tr))
                out["readings"]=rs
            if "source_turn"in out:need(out["source_turn"]==turn)
            if kind=="OpenCausalQuestion":need(out["introduced_at"]==turn)
            os=[]
            for c in choose(r,"object-origin",1,8,tr):
                need(len(c["args"])==2);os.append(source(c["args"][1],tr))
            objects.append(out);origins.append(dict(object_key=key,origins=os))
        records[key]=finalize(tr)
    need(owned=={rid for rid,r in refs.items()if r["kind"]=="Reading"});need(used==set(all_conditions))
    need({i for t in records.values()for i in t["referent_ids"]}==set(refs))
    consumed=[i for t in records.values()for i in t["condition_ids"]];need(len(consumed)==len(set(consumed))==len(all_conditions))
    doc=dict(profile=cp.PROFILE,case_id="B11",objects=objects,facts=facts,object_origins=origins)
    try:cp.structural(doc)
    except(ValueError,TypeError,KeyError,UnicodeError,RecursionError):raise Invalid("mapping")
    chain=[{k:s[k]for k in ("id","parent","turn_ref","speaker_ref")}for s in g["updates"]]
    return cp.normalized(doc),dict(profile="NOEMA-B11-DRT-TRACE/0.1",carrier_sha256=digest,header_id=h,chain=chain,records=records)
def project_drt(raw):
    g=structural(raw);refs,scope,rank,conditions,allc=identity(g);turns=ordered_chain(g,refs,scope,conditions)
    return mapping(g,refs,scope,rank,conditions,allc,turns,hashlib.sha256(raw).hexdigest())
def check_drt(raw):
    r=dict(profile=PROFILE,case_id="B11",accepted=False,carrier_stages={k:"NOT_EVALUATED"for k in("structural","identity","chain","mapping")},carrier_trace="NOT_EVALUATED",trace_summary=None,canonical=None,authorization_established=False)
    st=r["carrier_stages"]
    try:
        g=structural(raw);st["structural"]="PASS";refs,scope,rank,conditions,allc=identity(g);st["identity"]="PASS"
        turns=ordered_chain(g,refs,scope,conditions);st["chain"]="PASS";d,t=mapping(g,refs,scope,rank,conditions,allc,turns,hashlib.sha256(raw).hexdigest());st["mapping"]="PASS"
    except Invalid as e:st[e.stage]="FAIL";return r
    r["carrier_trace"]="LOCAL_RESOLVED";r["trace_summary"]=dict(carrier_sha256=t["carrier_sha256"],records=len(t["records"]),covered_referents=len(refs),covered_conditions=len(allc),ordered_updates=len(t["chain"]))
    r["canonical"]=cp.check(cp.compact(d).encode());r["accepted"]=r["canonical"]["accepted"];return r
def projection_bundle(raw):
    d,t=project_drt(raw);return dict(projection=d,trace=t,canonical=cp.check(cp.compact(d).encode()))
def replay_trace(raw,doc,trace):
    d,t=project_drt(raw);need(d==doc and t==trace);return True
