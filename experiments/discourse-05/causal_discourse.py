"""Experimental NOEMA-DISCOURSE/0.5 exact attributed causal claims and open queries."""
import importlib.util
import sys
from pathlib import Path
_spec=importlib.util.spec_from_file_location("_causal_previous_discourse",Path(__file__).resolve().parents[1]/"discourse-04/stance_discourse.py")
previous=importlib.util.module_from_spec(_spec);sys.modules[_spec.name]=previous;_spec.loader.exec_module(previous)
legacy=previous.legacy;lex=previous.lex;req=lex.require
PROFILE="NOEMA-DISCOURSE/0.5";MAX_TRANSCRIPT=previous.MAX_TRANSCRIPT
F=previous.F
ID=previous.ID
events=previous.previous

def statement(t,query=False):
    if not isinstance(t,list)or not t or t[0]!="causal":return events.statement(t,query)
    req(len(t)==(3 if query else 4),"causal shape")
    out=dict(kind="causal",cause_claim=lex.ident(t[1]),effect_claim=lex.ident(t[2]))
    if not query:req(t[-1] in ("affirm","deny"),"causal polarity");out["polarity"]=t[-1]
    return out

def field(name,v):
    if name in ("statement","query"):return statement(v,name=="query")
    return previous.field(name,v)

def _statement_tree(s,q=False):
    if not isinstance(s,dict)or s.get("kind")!="causal":return events._statement_tree(s,q)
    req(set(s)==({"kind","cause_claim","effect_claim"}if q else{"kind","cause_claim","effect_claim","polarity"}),"causal fields")
    t=["causal",lex.ident(s["cause_claim"]),lex.ident(s["effect_claim"])]
    if not q:t.append(s["polarity"])
    req(statement(t,q)==s,"causal canonical projection");return t

def _is_causal(r):
    return r.get("statement",r.get("query",{})).get("kind")=="causal"

def signature(s):
    if s["kind"]=="causal":return ("causal",s["cause_claim"],s["effect_claim"])
    return events.signature(s)
def central(s):
    if s["kind"]=="causal":return s["polarity"]
    return events.central(s)
def compatible(a,b):return a["scope"]==b["scope"] and signature(a["statement"])==signature(b["statement"])
def changed(a,b):
    return (central(a["statement"])!=central(b["statement"]) or a["mode"]!=b["mode"]or a["certainty"]!=b["certainty"]
        or a["statement"].get("uncertainty")!=b["statement"].get("uncertainty"))

def ledger(records):
    # Exact earlier views for legacy-only transcript. With causal records,
    # validate exact historical endpoints in the same ordered ledger.
    if not any(map(_is_causal,records)):return previous.ledger(records)
    history={};scopes=set();urls=set();claims={};successors={};questions={};conflicts={};pairs=set();deps={};causal={};stances={}
    def prior(ref,kind=None):
        req(ref in history,"undefined/forward ref")
        i,r=history[ref];req(kind is None or r["type"]==kind,"reference kind");return i,r
    def active(ref):
        i,r=prior(ref,"claim");req(claims[ref]=="active","inactive claim");return i,r
    def sources(refs):
        for ref in refs:prior(ref,"source")
    def embedded_scopes(s):
        if s["kind"]in events.EXTENDED:prior(s["event"]["scope"],"scope")
        if s["kind"]=="observation":prior(s["observation_scope"],"scope")
    def causal_refs(r,s):
        if s["kind"]!="causal":return
        a,b=s["cause_claim"],s["effect_claim"];req(a!=b,"distinct causal endpoints")
        for ref in (a,b):
            _,target=prior(ref,"claim")
            req(target["scope"]==r["scope"]and target["statement"]["kind"]=="occurrence"and target["statement"]["polarity"]=="affirm","causal occurrence anchor")
        causal[r["id"]]=(a,b)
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
            prior(r["scope"],"scope");embedded_scopes(r["statement"]);causal_refs(r,r["statement"]);sources(r["evidence"]);claims[key]="active"
        elif k=="stance":
            prior(r["scope"],"scope");_,target=prior(r["target_claim"],"claim")
            req(target["scope"]==r["scope"],"stance target scope");sources(r["evidence"]);stances[key]=target["id"]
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
            prior(r["scope"],"scope");embedded_scopes(r["query"]);causal_refs(r,r["query"]);questions[key]=None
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
    state=dict(claim_states=claims,successors=successors,conflict_states={i:"live"if all(claims[c]=="active"for c in members)else"historical"for i,members in conflicts.items()},
                open_states={i:qstate(i)for i in questions},dependency_states={i:dependency(r)for i,r in deps.items()},authorization_established=False)
    if stances:state["stance_target_states"]={i:claims[c]for i,c in stances.items()}
    state["causal_endpoint_states"]={i:dict(cause=claims[a],effect=claims[b])for i,(a,b)in causal.items()}
    return state

def decode_transcript(raw):
    try:
        req(isinstance(raw,str)and len(raw.encode("utf-8"))<=MAX_TRANSCRIPT,"transcript size")
        lines=raw.split("\n");req(2<=len(lines)<=129 and all(lines),"line count")
        h=lex.tree_of(lines[0]);req(5<=len(h)<=19 and h[:2]==["hello",PROFILE],"wrong profile")
        ctx=lex.ident(h[2]);participants=[lex.ident(v)for v in h[3:]];req(len(set(participants))==len(participants),"duplicate participant")
        records=[]
        for line in lines[1:]:
            t=lex.tree_of(line);req(len(t)>=3 and isinstance(t[0],str)and t[0]in F,"record type")
            k,i,s,*v=t;lex.ident(i);lex.ident(s);req(s in participants and len(v)==len(F[k]),"record fields")
            records.append(dict(type=k,id=i,speaker=s,**{name:field(name,w)for name,w in zip(F[k],v)}))
        ledger(records)
        return dict(profile=PROFILE,context=ctx,participants=participants,records=records)
    except (TypeError,KeyError,AttributeError,UnicodeError,OverflowError,RecursionError)as e:raise ValueError("malformed causal discourse")from e

def inspect_transcript(raw):
    d=decode_transcript(raw)
    return dict(profile=PROFILE,context=d["context"],participants=d["participants"],record_count=len(d["records"]),**ledger(d["records"]))

def encode_transcript(d):
    try:
        req(isinstance(d,dict)and set(d)=={"profile","context","participants","records"}and d["profile"]==PROFILE,"root fields")
        req(isinstance(d["participants"],list)and 2<=len(d["participants"])<=16 and isinstance(d["records"],list)and 1<=len(d["records"])<=128,"bounded lists")
        lines=[lex.sexp(["hello",PROFILE,lex.ident(d["context"]),*[lex.ident(p)for p in d["participants"]]])]
        for r in d["records"]:
            k=r["type"];req(k in F and set(r)=={"type","id","speaker",*F[k]},"record fields")
            args=[]
            for name in F[k]:
                v=r[name]
                if name in ID:args.append(lex.ident(v))
                elif name in ("statement","query"):args.append(_statement_tree(v,name=="query"))
                elif name=="evidence":req(isinstance(v,list),"evidence list");args.append(["evidence",*[lex.ident(i)for i in v]])
                else:args.append(lex.atom(v))
            lines.append(lex.sexp([k,lex.ident(r["id"]),lex.ident(r["speaker"]),*args]))
        raw="\n".join(lines);req(decode_transcript(raw)==d,"noncanonical normalized causal discourse");return raw
    except (TypeError,KeyError,AttributeError,UnicodeError,OverflowError,RecursionError)as e:raise ValueError("malformed normalized causal discourse")from e

def project_previous(raw):
    d=decode_transcript(raw);req(not any(map(_is_causal,d["records"])),"causal projection unsupported")
    projected=raw.replace("(hello "+PROFILE+" ","(hello "+previous.PROFILE+" ",1)
    req(previous.decode_transcript(projected)==dict(d,profile=previous.PROFILE),"previous normalized mismatch")
    req(previous.inspect_transcript(projected)==dict(inspect_transcript(raw),profile=previous.PROFILE),"previous state mismatch")
    return projected

def project_event(raw):return previous.project_previous(project_previous(raw))
def project_quantity(raw):return previous.project_quantity(project_previous(raw))
def project_legacy(raw):return previous.project_legacy(project_previous(raw))
