"""Experimental NOEMA-DISCOURSE/0.3 occurrence and observation act extension."""
import importlib.util
import sys
from pathlib import Path
_spec=importlib.util.spec_from_file_location("_event_previous_discourse",Path(__file__).resolve().parents[1]/"discourse-02/quantity_discourse.py")
previous=importlib.util.module_from_spec(_spec);sys.modules[_spec.name]=previous;_spec.loader.exec_module(previous)
legacy=previous.legacy;lex=previous.lex
PROFILE="NOEMA-DISCOURSE/0.3"
MAX_TRANSCRIPT=previous.MAX_TRANSCRIPT
req=lex.require
EXTENDED=("occurrence","observation")

def event_description(t):
    req(isinstance(t,list)and len(t)==4 and t[0]=="event","event description shape")
    return dict(kind="event_description",predicate=lex.decode(t[1]),subject=lex.decode(t[2]),scope=lex.ident(t[3]))

def statement(t,query=False):
    if not isinstance(t,list)or not t or t[0]not in EXTENDED:return previous.statement(t,query)
    k=t[0]
    if k=="occurrence":
        req(len(t)==(2 if query else 3),"occurrence shape")
        out=dict(kind=k,event=event_description(t[1]))
    else:
        req(len(t)==(4 if query else 5),"observation shape")
        out=dict(kind=k,observer=lex.ident(t[1]),observation_scope=lex.ident(t[2]),event=event_description(t[3]))
    if not query:
        req(t[-1]in("affirm","deny"),"reported polarity");out["polarity"]=t[-1]
    return out

def _field(key,v):
    if key in ("statement","query"):return statement(v,key=="query")
    return previous._field(key,v)

def _is_extended(r):
    return r.get("statement",r.get("query",{})).get("kind")in EXTENDED

def _event_signature(e):return (e["predicate"],e["subject"],e["scope"])

def signature(s):
    k=s["kind"]
    if k=="occurrence":return (k,*_event_signature(s["event"]))
    if k=="observation":return (k,s["observer"],s["observation_scope"],*_event_signature(s["event"]))
    return previous.signature(s)

def central(s):
    if s["kind"]in EXTENDED:return s["polarity"]
    return previous.central(s)

def compatible(a,b):
    return a["scope"]==b["scope"] and signature(a["statement"])==signature(b["statement"])

def changed(a,b):
    return (central(a["statement"])!=central(b["statement"]) or a["mode"]!=b["mode"] or a["certainty"]!=b["certainty"]
        or a["statement"].get("uncertainty")!=b["statement"].get("uncertainty"))

def _ledger(records):
    # Exact previous-profile state when no new types occur. New acts remain
    # typed records rather than opaque fact/quantity proxies.
    if not any(map(_is_extended,records)):return previous._ledger(records)
    history={};scopes=set();urls=set();claims={};successors={};questions={};conflicts={};pairs=set();deps={}
    def prior(ref,kind=None):
        req(ref in history,"undefined/forward ref")
        i,r=history[ref];req(kind is None or r["type"]==kind,"reference kind");return i,r
    def active(ref):
        i,r=prior(ref,"claim");req(claims[ref]=="active","inactive claim");return i,r
    def sources(refs):
        for ref in refs:prior(ref,"source")
    def embedded_scopes(s):
        if s["kind"]in EXTENDED:prior(s["event"]["scope"],"scope")
        if s["kind"]=="observation":prior(s["observation_scope"],"scope")
    def qstate(ref):
        c=questions[ref]
        return "unresolved"if c is None else "resolved"if claims[c]=="active"else"stale"
    for index,r in enumerate(records):
        key,k=r["id"],r["type"];req(key not in history,"duplicate ID")
        if k=="scope":
            s=(r["dimension"],r["target"]);req(s not in scopes,"duplicate scope");scopes.add(s)
        elif k=="source":
            u=r["url"];req(u not in urls,"duplicate source");urls.add(u)
        elif k=="claim":
            prior(r["scope"],"scope");embedded_scopes(r["statement"]);sources(r["evidence"]);claims[key]="active"
        elif k=="conflict":
            _,a=active(r["left"]);_,b=active(r["right"]);pair=frozenset((r["left"],r["right"]))
            req(len(pair)==2 and pair not in pairs and compatible(a,b)and central(a["statement"])!=central(b["statement"]),"invalid conflict")
            pairs.add(pair);conflicts[key]=(r["left"],r["right"])
        elif k=="correct":
            i,a=active(r["old"]);j,b=active(r["new"])
            req(i<j and a["actor"]==r["actor"]==b["actor"]and compatible(a,b)and changed(a,b),"invalid correction")
            sources(r["evidence"]);claims[r["old"]]="superseded";successors[r["old"]]=r["new"]
        elif k=="withdraw":
            _,a=active(r["old"]);req(a["actor"]==r["actor"],"withdrawal actor")
            sources(r["evidence"]);claims[r["old"]]="withdrawn"
        elif k=="open":
            prior(r["scope"],"scope");embedded_scopes(r["query"]);questions[key]=None
        elif k=="answer":
            _,q=prior(r["question"],"open");_,c=active(r["claim"])
            req(qstate(q["id"])!="resolved"and q["scope"]==c["scope"]and signature(q["query"])==signature(c["statement"])and c["certainty"]=="certain","invalid answer")
            questions[q["id"]]=c["id"]
        elif k=="depend":
            prior(r["scope"],"scope");_,p=prior(r["prerequisite"],"open"if r["condition"]=="resolved"else"claim")
            req(p["scope"]==r["scope"],"dependency scope")
            if r["condition"]!="resolved":
                req(p["statement"]["kind"]==("count"if r["condition"]=="all-pass"else"fact"),"dependency type")
            deps[key]=r
        history[key]=(index,r)
    def dependency(r):
        p=history[r["prerequisite"]][1]
        if r["condition"]=="resolved":return "met"if qstate(p["id"])=="resolved"else"unknown"
        if claims[p["id"]]!="active"or p["certainty"]!="certain":return"unknown"
        s=p["statement"]
        if r["condition"]=="all-pass":return "unknown"if s["total"]==0 else"met"if s["passed"]==s["total"]else"unmet"
        return "met"if s["polarity"]=="affirm"else"unmet"
    return dict(claim_states=claims,successors=successors,conflict_states={i:"live"if all(claims[c]=="active"for c in members)else"historical"for i,members in conflicts.items()},
                open_states={i:qstate(i)for i in questions},dependency_states={i:dependency(r)for i,r in deps.items()},authorization_established=False)

def decode_transcript(raw):
    try:
        req(isinstance(raw,str)and len(raw.encode("utf-8"))<=MAX_TRANSCRIPT,"transcript size")
        lines=raw.split("\n");req(2<=len(lines)<=129 and all(lines),"line count")
        h=lex.tree_of(lines[0]);req(5<=len(h)<=19 and h[:2]==["hello",PROFILE],"wrong profile")
        ctx=lex.ident(h[2]);participants=[lex.ident(x)for x in h[3:]];req(len(set(participants))==len(participants),"duplicate participant")
        records=[]
        for line in lines[1:]:
            t=lex.tree_of(line);req(len(t)>=3 and isinstance(t[0],str)and t[0]in legacy.F,"record type")
            k,i,s,*v=t;lex.ident(i);lex.ident(s);req(s in participants and len(v)==len(legacy.F[k]),"record fields")
            records.append(dict(type=k,id=i,speaker=s,**{name:_field(name,x)for name,x in zip(legacy.F[k],v)}))
        _ledger(records)
        return dict(profile=PROFILE,context=ctx,participants=participants,records=records)
    except (TypeError,KeyError,AttributeError,UnicodeError,OverflowError,RecursionError)as e:raise ValueError("malformed event discourse")from e

def inspect_transcript(raw):
    d=decode_transcript(raw);return dict(profile=PROFILE,context=d["context"],participants=d["participants"],record_count=len(d["records"]),**_ledger(d["records"]))

def _event_tree(e):
    req(isinstance(e,dict)and set(e)=={"kind","predicate","subject","scope"}and e["kind"]=="event_description","event fields")
    t=["event",lex.atom(e["predicate"]),lex.atom(e["subject"]),lex.ident(e["scope"])]
    req(event_description(t)==e,"event projection");return t

def _statement_tree(s,q=False):
    if not isinstance(s,dict)or s.get("kind")not in EXTENDED:return previous._statement_tree(s,q)
    k=s["kind"];fields={"kind","event"}
    if k=="observation":fields.update(("observer","observation_scope"))
    if not q:fields.add("polarity")
    req(set(s)==fields,"event statement fields")
    t=[k]
    if k=="observation":t.extend((lex.ident(s["observer"]),lex.ident(s["observation_scope"])))
    t.append(_event_tree(s["event"]))
    if not q:t.append(s["polarity"])
    req(statement(t,q)==s,"event statement projection");return t

def encode_transcript(d):
    try:
        req(isinstance(d,dict)and set(d)=={"profile","context","participants","records"}and d["profile"]==PROFILE,"root fields")
        req(isinstance(d["participants"],list)and 2<=len(d["participants"])<=16 and isinstance(d["records"],list)and 1<=len(d["records"])<=128,"bounded lists")
        lines=[lex.sexp(["hello",PROFILE,lex.ident(d["context"]),*[lex.ident(p)for p in d["participants"]]])]
        for r in d["records"]:
            k=r["type"];req(k in legacy.F and set(r)=={"type","id","speaker",*legacy.F[k]},"record fields")
            args=[]
            for key in legacy.F[k]:
                v=r[key]
                if key in legacy.ID:args.append(lex.ident(v))
                elif key in ("statement","query"):args.append(_statement_tree(v,key=="query"))
                elif key=="evidence":req(isinstance(v,list),"evidence list");args.append(["evidence",*[lex.ident(x)for x in v]])
                else:args.append(lex.atom(v))
            lines.append(lex.sexp([k,lex.ident(r["id"]),lex.ident(r["speaker"]),*args]))
        wire="\n".join(lines);req(decode_transcript(wire)==d,"noncanonical normalized transcript");return wire
    except (TypeError,KeyError,AttributeError,UnicodeError,OverflowError,RecursionError)as e:raise ValueError("malformed normalized event discourse")from e

def project_previous(raw):
    d=decode_transcript(raw);req(not any(map(_is_extended,d["records"])),"occurrence/observation projection unsupported")
    projected=raw.replace("(hello "+PROFILE+" ","(hello "+previous.PROFILE+" ",1)
    req(previous.decode_transcript(projected)==dict(d,profile=previous.PROFILE),"previous normalized mismatch")
    req(previous.inspect_transcript(projected)==dict(inspect_transcript(raw),profile=previous.PROFILE),"previous state mismatch")
    return projected

def project_legacy(raw):
    return previous.project_legacy(project_previous(raw))
