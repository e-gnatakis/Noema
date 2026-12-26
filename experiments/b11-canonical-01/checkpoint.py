"""Finite proposed B11 canonical source-case validator, not a general model."""
import copy,hashlib,json,re
from pathlib import Path
from checkpoint_shapes import OBJECTS,FACT_ARGS,FACT,OBJECT_ORIGIN,ORIGINS,PROPOSITION_ARGS
HERE=Path(__file__).parent
PROFILE="NOEMA-B11-CANONICAL-CHECKPOINT/0.1"
GOLD_SHA="c24063662c41afb66a1fa7af45058c1d5499ffb04578aa63f99f10d83bc60043"
LIMIT=1_000_000;DEPTH=16;RECORDS=128
STAGES=("structural","identity","references","positive_completeness","roles","source_origins","current_use")
KNOWN_FORBIDDEN={"denies_content","denies_reading","false_claim","negative_telemetry","causal_nonrelation","no_reduction_other_runs"}
ID_RE=re.compile(r"[A-Za-z][A-Za-z0-9:_.-]{0,127}")
INIT_KEY="B11:initial:A:staging-reduction"
class Invalid(ValueError):pass
def require(v): 
    if not v:raise Invalid("invalid checkpoint")
def pairs(items):
    out={}
    for k,v in items:require(k not in out);out[k]=v
    return out
def invalid_constant(_):raise Invalid("nonfinite")
def scalar(s):
    return isinstance(s,str)and bool(s)and len(s)<=1024 and all(ord(c)>=32 and ord(c)!=127 and not 0xd800<=ord(c)<=0xdfff for c in s)
def ident(s):return scalar(s)and ID_RE.fullmatch(s)is not None
def parse(raw):
    require(type(raw)is bytes and 0<len(raw)<=LIMIT)
    d=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=invalid_constant)
    stack=[(d,0)]
    while stack:
        x,depth=stack.pop();require(depth<=DEPTH)
        if isinstance(x,dict):stack.extend((v,depth+1)for v in x.values())
        elif isinstance(x,list):stack.extend((v,depth+1)for v in x)
    return d
def compact(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False)
def object_kind(o):
    require(type(o)is dict)
    if "type"in o:
        k=o["type"];require(isinstance(k,str)and k in OBJECTS and k not in("Turn","InitialCurrent"));return k
    if "turn_id"in o:return "Turn"
    return "InitialCurrent"
def object_key(o):
    k=object_kind(o)
    if k=="Turn":return o["turn_id"]
    if k=="InitialCurrent":return INIT_KEY
    return o["id"]
def shape(value,spec,refs,parent=None):
    if spec=="text":require(scalar(value));return
    if spec=="id":require(ident(value));return
    if spec=="turn_sequence":require(type(value)is int and 1<=value<=8);return
    if spec=="null":require(value is None);return
    if isinstance(spec,dict):
        require(type(value)is dict and set(value)==set(spec))
        for name,sub in spec.items():shape(value[name],sub,refs,value)
        return
    op=spec[0]
    if op=="ref":require(ident(value));refs.append((value,spec[1]));return
    if op=="array":
        require(type(value)is list and spec[2]<=len(value)<=spec[3])
        for item in value:shape(item,spec[1],refs)
        return
    if op=="origin":
        require(type(value)is dict and isinstance(value.get("kind"),str)and value["kind"]in ORIGINS)
        shape(value,ORIGINS[value["kind"]],refs);return
    if op=="proposition_arguments":
        pred=parent["predicate"];require(isinstance(pred,str)and pred in PROPOSITION_ARGS)
        shape(value,PROPOSITION_ARGS[pred],refs);return
    if op=="fact_arguments":
        pred=parent["predicate"];require(isinstance(pred,str)and pred in FACT_ARGS)
        shape(value,FACT_ARGS[pred],refs);return
    raise Invalid("unknown structural descriptor")
def structural(d):
    require(type(d)is dict and set(d)=={"profile","case_id","objects","facts","object_origins"}and d["profile"]==PROFILE and d["case_id"]=="B11")
    for group in ("objects","facts","object_origins"):require(type(d[group])is list and len(d[group])<=RECORDS)
    refs=[]
    for o in d["objects"]:shape(o,OBJECTS[object_kind(o)],refs)
    for f in d["facts"]:shape(f,FACT,refs);require(f["fact_id"].startswith("B11:fact:"))
    for origin in d["object_origins"]:shape(origin,OBJECT_ORIGIN,refs)
    return refs
def identity(d):
    ids=set();turn_sequences=set();fact_terms=set();origin_keys=set();index={}
    def add(i,k):
        require(i not in ids);ids.add(i);index[i]=k
    def distinct(values):require(len(values)==len(set(values)))
    for o in d["objects"]:
        k=object_kind(o);add(object_key(o),k)
        if k=="Turn":
            require(o["sequence"]not in turn_sequences);turn_sequences.add(o["sequence"])
        for r in o.get("readings",[]):
            add(r["reading_id"],"Reading")
            if "included_fact_refs"in r:distinct(r["included_fact_refs"])
    for f in d["facts"]:
        add(f["fact_id"],"Fact")
        # No duplicate semantic term under a second independent fact ID.
        term=(f["predicate"],compact(f["arguments"]));require(term not in fact_terms);fact_terms.add(term)
    for o in d["object_origins"]:
        k=o["object_key"];require(k not in origin_keys);origin_keys.add(k)
        distinct([compact(s)for s in o["origins"]])
    return index
def references(refs,index):require(all(i in index and index[i]in types for i,types in refs))
def exact_sets(d,gold):
    return all(set(keys(d,group))==set(keys(gold,group))for group in ("objects","facts","object_origins"))
def keys(d,group):
    keyfn={"objects":object_key,"facts":lambda x:x["fact_id"],"object_origins":lambda x:x["object_key"]}[group]
    return [keyfn(x)for x in d[group]]
def normalized(d):
    out=copy.deepcopy(d)
    out["objects"].sort(key=object_key);out["facts"].sort(key=lambda f:f["fact_id"]);out["object_origins"].sort(key=lambda o:o["object_key"])
    for o in out["objects"]:
        if "readings"in o:
            o["readings"].sort(key=lambda r:r["reading_id"])
            for r in o["readings"]:
                if "included_fact_refs"in r:r["included_fact_refs"].sort()
    for o in out["object_origins"]:o["origins"].sort(key=compact)
    return out
def map_by(d,group):return dict(zip(keys(d,group),d[group]))
def roles(d,gold):
    # Compare identities common to both sets. Completeness is a separate stage.
    for group in ("objects","facts"):
        a=map_by(d,group);b=map_by(gold,group)
        for k in a.keys()&b.keys():
            av,bv=a[k],b[k]
            if group=="facts":
                av={x:y for x,y in av.items()if x!="source"};bv={x:y for x,y in bv.items()if x!="source"}
            require(av==bv)
def source_origins(d,gold):
    require(map_by(d,"object_origins")==map_by(gold,"object_origins"))
    a=map_by(d,"facts");b=map_by(gold,"facts")
    for k in a.keys()&b.keys():require(a[k]["source"]==b[k]["source"])
def current_use(d):
    """Replay the explicit source-case update; no implicit proposal adoption."""
    objects=map_by(d,"objects");facts=map_by(d,"facts")
    def of_kind(k):return [o for o in d["objects"]if object_kind(o)==k]
    def single(k):
        rows=of_kind(k);require(len(rows)==1);return rows[0]
    def fact(pred):
        rows=[f for f in facts.values()if f["predicate"]==pred];require(len(rows)==1);return rows[0]
    def turn(ref):return objects[ref]
    def origin(t):return {"kind":"turn","turn_id":t}
    def exact_fact(pred,arguments,t):
        f=fact(pred);require(f["arguments"]==arguments and f["source"]==origin(t))
    i=single("InitialCurrent");c=single("CorrectionEvent");u=single("CurrentUseUpdate")
    prior=i["version_ref"];new=u["new_version_ref"];actor=i["participant"];ctx=i["target_context_id"]
    initial_turn=objects[prior]["source_turn"];proposed=c["source_turn"];adopted=u["source_turn"]
    require(turn(initial_turn)["speaker_id"]==actor and objects[prior]["introduced_by"]==actor)
    require(c["author"]==turn(proposed)["speaker_id"]and c["tracked_participant"]==actor and c["target_context_id"]==ctx and c["old_version_ref"]==prior and c["proposed_replacement_ref"]==new)
    require(objects[new]["source_turn"]==proposed and objects[new]["introduced_by"]==c["author"] and new!=prior)
    require(u["participant"]==actor==turn(adopted)["speaker_id"]and u["target_context_id"]==ctx and u["prior_version_ref"]==prior and u["correction_event_ref"]==c["id"])
    require(turn(initial_turn)["sequence"]<turn(proposed)["sequence"]<turn(adopted)["sequence"])
    exact_fact("initial_current",dict(i),initial_turn)
    exact_fact("correction_proposed",dict(event_id=c["id"],**{k:c[k]for k in ("author","tracked_participant","target_context_id","old_version_ref","proposed_replacement_ref","source_turn")}),proposed)
    exact_fact("current_use_update",dict(update_id=u["id"],**{k:u[k]for k in ("participant","target_context_id","prior_version_ref","new_version_ref")}),adopted)
    exact_fact("adopted_at",dict(update_id=u["id"],source_turn=adopted),adopted)
    exact_fact("adopts_correction",dict(update_id=u["id"],correction_ref=c["id"]),adopted)
    history=fact("retained_in_history");require(history["arguments"]=={"version_ref":prior}and history["source"]["kind"]=="turn")
    t=history["source"]["turn_id"];require(turn(t)["speaker_id"]==actor and turn(t)["sequence"]>turn(adopted)["sequence"])
    ts=sorted(of_kind("Turn"),key=lambda x:x["sequence"])
    require([x["sequence"]for x in ts]==list(range(1,9)))
    return dict(participant=actor,target_context_id=ctx,current_by_turn={x["turn_id"]:prior if x["sequence"]<turn(adopted)["sequence"]else new for x in ts},retained_history=[prior],unresolved_alternatives=sorted(o["id"]for o in d["objects"]if "readings"in o and o["selection_state"]=="unresolved"))
def load_gold():
    raw=(HERE/"author-canonical-case.json").read_bytes()
    if hashlib.sha256(raw).hexdigest()!=GOLD_SHA:raise RuntimeError("pinned author fixture mismatch")
    d=parse(raw);refs=structural(d);index=identity(d);references(refs,index);current_use(d)
    return normalized(d)
def check(raw):
    result=dict(profile=PROFILE,case_id="B11",accepted=False,stages={k:"NOT_EVALUATED"for k in STAGES},explicit_forbidden_predicate_count=None,carrier_trace="NOT_EVALUATED",authorization_established=False,current_use=None)
    stages=result["stages"]
    try:
        d=parse(raw)
        if type(d)is dict and type(d.get("facts"))is list:
            result["explicit_forbidden_predicate_count"]=sum(1 for f in d["facts"]if type(f)is dict and isinstance(f.get("predicate"),str)and f["predicate"]in KNOWN_FORBIDDEN)
        refs=structural(d);stages["structural"]="PASS"
    except (Invalid,ValueError,TypeError,KeyError,UnicodeError,RecursionError,OverflowError):
        stages["structural"]="FAIL";return result
    gold=load_gold()
    def stage(name,fn):
        try:out=fn()
        except (Invalid,ValueError,TypeError,KeyError,UnicodeError,RecursionError,OverflowError):
            stages[name]="FAIL";return None
        stages[name]="PASS";return out
    index=stage("identity",lambda:identity(d))
    stage("positive_completeness",lambda:require(exact_sets(d,gold)))
    if index is None:return result
    stage("references",lambda:references(refs,index))
    norm=normalized(d)
    stage("roles",lambda:roles(norm,gold))
    stage("source_origins",lambda:source_origins(norm,gold))
    if stages["references"]=="PASS":
        view=stage("current_use",lambda:current_use(d))
    else:view=None
    result["accepted"]=all(v=="PASS"for v in stages.values())
    if result["accepted"]:result["current_use"]=view
    return result
def canonicalize(raw):
    r=check(raw);require(r["accepted"]);return compact(normalized(parse(raw)))+"\n"
