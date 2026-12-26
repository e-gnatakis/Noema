"""Experimental NOEMA-DISCOURSE/0.2 exact rational quantity extension."""
import importlib.util
import math
import re
import sys
from pathlib import Path
_spec=importlib.util.spec_from_file_location("_quantity_legacy_discourse",Path(__file__).resolve().parents[1]/"discourse-01/discourse.py")
legacy=importlib.util.module_from_spec(_spec);sys.modules[_spec.name]=legacy;_spec.loader.exec_module(legacy)
lex=legacy.lex
PROFILE="NOEMA-DISCOURSE/0.2"
MAX_TRANSCRIPT=legacy.MAX_TRANSCRIPT
req=lex.require
SIGNED=re.compile(r"0|-?[1-9][0-9]{0,17}")
POSITIVE=re.compile(r"[1-9][0-9]{0,17}")

def rational(t):
    req(isinstance(t,list)and len(t)==3 and t[0]=="rational","rational shape")
    n,d=t[1:]
    req(isinstance(n,str)and SIGNED.fullmatch(n)and isinstance(d,str)and POSITIVE.fullmatch(d),"rational token")
    req(math.gcd(abs(int(n)),int(d))==1,"rational must be reduced")
    return dict(numerator=n,denominator=d)

def leq(a,b):
    return int(a["numerator"])*int(b["denominator"])<=int(b["numerator"])*int(a["denominator"])

def uncertainty(t,center):
    req(isinstance(t,list)and len(t)>=2 and t[0]=="uncertainty","uncertainty shape")
    if len(t)==2 and t[1] in ("not-stated","unknown"):
        return dict(kind=t[1])
    req(len(t)==4 and t[1]=="containing-range","uncertainty kind")
    lo,hi=rational(t[2]),rational(t[3])
    req(leq(lo,center)and leq(center,hi),"containing range")
    return dict(kind="containing-range",lower=lo,upper=hi)

def statement(t,query=False):
    if not isinstance(t,list)or not t or t[0]!="quantity":
        return legacy.statement(t,query)
    req(len(t)==(4 if query else 6),"quantity shape")
    out=dict(kind="quantity",metric=lex.decode(t[1]),subject=lex.decode(t[2]),unit=lex.decode(t[3]if query else t[4]))
    if not query:
        v=rational(t[3]);out.update(value=v,uncertainty=uncertainty(t[5],v))
    return out

def _field(key,v):
    if key in ("statement","query"):return statement(v,key=="query")
    return legacy.field(key,v)

def _is_quantity(r):
    return r.get("statement",r.get("query",{})).get("kind")=="quantity"

def signature(s):
    if s["kind"]=="quantity":return ("quantity",s["metric"],s["subject"],s["unit"])
    return legacy.signature(s)

def central(s):
    if s["kind"]=="quantity":
        v=s["value"];return (v["numerator"],v["denominator"])
    return legacy.value(s)

def compatible(a,b):
    return a["scope"]==b["scope"] and signature(a["statement"])==signature(b["statement"])

def changed(a,b):
    return (central(a["statement"])!=central(b["statement"]) or a["mode"]!=b["mode"] or a["certainty"]!=b["certainty"]
        or a["statement"].get("uncertainty")!=b["statement"].get("uncertainty"))

def _ledger(records):
    # Existing byte- and state-compatible legacy-only route. Mixed quantities
    # require the versioned reducer below, not an opaque fact/count proxy.
    if not any(map(_is_quantity,records)):return legacy.ledger(records)
    history={};scopes=set();urls=set();claims={};successors={};questions={};conflicts={};pairs=set();deps={}
    def prior(ref,kind=None):
        req(ref in history,"undefined/forward ref")
        i,r=history[ref];req(kind is None or r["type"]==kind,"reference kind");return i,r
    def active(ref):
        i,r=prior(ref,"claim");req(claims[ref]=="active","inactive claim");return i,r
    def sources(refs):
        for ref in refs:prior(ref,"source")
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
            prior(r["scope"],"scope");sources(r["evidence"]);claims[key]="active"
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
            prior(r["scope"],"scope");questions[key]=None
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
    except (TypeError,KeyError,AttributeError,UnicodeError,OverflowError,RecursionError)as e:raise ValueError("malformed quantity discourse")from e

def inspect_transcript(raw):
    d=decode_transcript(raw);return dict(profile=PROFILE,context=d["context"],participants=d["participants"],record_count=len(d["records"]),**_ledger(d["records"]))

def _rational_tree(r):
    req(isinstance(r,dict)and set(r)=={"numerator","denominator"},"rational fields")
    t=["rational",r["numerator"],r["denominator"]];req(rational(t)==r,"rational projection");return t

def _uncertainty_tree(u,center):
    req(isinstance(u,dict),"uncertainty fields")
    if u.get("kind")in("unknown","not-stated"):
        req(set(u)=={"kind"},"uncertainty fields");t=["uncertainty",u["kind"]]
    else:
        req(u.get("kind")=="containing-range"and set(u)=={"kind","lower","upper"},"range fields")
        t=["uncertainty","containing-range",_rational_tree(u["lower"]),_rational_tree(u["upper"])]
    req(uncertainty(t,center)==u,"uncertainty projection");return t

def _statement_tree(s,q=False):
    if not isinstance(s,dict)or s.get("kind")!="quantity":return legacy._statement_tree(s,q)
    req(set(s)==({"kind","metric","subject","unit"}if q else{"kind","metric","subject","value","unit","uncertainty"}),"quantity fields")
    out=["quantity",lex.atom(s["metric"]),lex.atom(s["subject"])]
    if not q:out.append(_rational_tree(s["value"]))
    out.append(lex.atom(s["unit"]))
    if not q:out.append(_uncertainty_tree(s["uncertainty"],s["value"]))
    req(statement(out,q)==s,"quantity projection");return out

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
    except (TypeError,KeyError,AttributeError,UnicodeError,OverflowError,RecursionError)as e:raise ValueError("malformed normalized quantity discourse")from e

def project_legacy(raw):
    d=decode_transcript(raw)
    req(not any(map(_is_quantity,d["records"])),"quantity projection unsupported")
    projected=raw.replace("(hello "+PROFILE+" ","(hello "+legacy.PROFILE+" ",1)
    old=legacy.decode_transcript(projected)
    req(old==dict(d,profile=legacy.PROFILE),"legacy normalized mismatch")
    state=inspect_transcript(raw);req(legacy.inspect_transcript(projected)==dict(state,profile=legacy.PROFILE),"legacy state mismatch")
    return projected
