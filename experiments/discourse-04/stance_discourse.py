"""Experimental NOEMA-DISCOURSE/0.4 exact attributed stance toward a prior claim."""
import importlib.util
import sys
from pathlib import Path
_spec=importlib.util.spec_from_file_location("_stance_previous_discourse",Path(__file__).resolve().parents[1]/"discourse-03/event_discourse.py")
previous=importlib.util.module_from_spec(_spec);sys.modules[_spec.name]=previous;_spec.loader.exec_module(previous)
legacy=previous.legacy;lex=previous.lex;req=lex.require
PROFILE="NOEMA-DISCOURSE/0.4";MAX_TRANSCRIPT=previous.MAX_TRANSCRIPT
F={**legacy.F,"stance":("actor","mode","scope","certainty","target_claim","stance","evidence")}
ID=legacy.ID|{"target_claim"}
STANCE={"endorse","reject","withhold"}

def field(name,v):
    if name=="target_claim":return lex.ident(v)
    if name=="stance":
        req(isinstance(v,str)and v in STANCE,"stance enum");return v
    return previous._field(name,v)

def ledger(records):
    # Stance does not modify any existing record state. Validate its exact
    # references against complete prior history, then let unchanged previous
    # reducer check the other records. Global ID uniqueness is checked before
    # filtering and earlier record references to stance necessarily fail.
    prior={};targets={};old=[]
    def reference(i,kind):
        req(i in prior and prior[i]["type"]==kind,"stance prior reference kind")
        return prior[i]
    for r in records:
        i=r["id"];req(i not in prior,"duplicate ID")
        if r["type"]=="stance":
            reference(r["scope"],"scope")
            target=reference(r["target_claim"],"claim")
            req(target["scope"]==r["scope"],"stance target scope")
            for ref in r["evidence"]:reference(ref,"source")
            targets[i]=target["id"]
        else:old.append(r)
        prior[i]=r
    state=previous._ledger(old)
    if targets:state["stance_target_states"]={i:state["claim_states"][c]for i,c in targets.items()}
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
    except (TypeError,KeyError,AttributeError,UnicodeError,OverflowError,RecursionError)as e:raise ValueError("malformed stance discourse")from e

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
                elif name in ("statement","query"):args.append(previous._statement_tree(v,name=="query"))
                elif name=="evidence":req(isinstance(v,list),"evidence list");args.append(["evidence",*[lex.ident(i)for i in v]])
                else:args.append(lex.atom(v))
            lines.append(lex.sexp([k,lex.ident(r["id"]),lex.ident(r["speaker"]),*args]))
        raw="\n".join(lines);req(decode_transcript(raw)==d,"noncanonical normalized stance discourse");return raw
    except (TypeError,KeyError,AttributeError,UnicodeError,OverflowError,RecursionError)as e:raise ValueError("malformed normalized stance discourse")from e

def project_previous(raw):
    d=decode_transcript(raw);req(not any(r["type"]=="stance"for r in d["records"]),"stance projection unsupported")
    projected=raw.replace("(hello "+PROFILE+" ","(hello "+previous.PROFILE+" ",1)
    req(previous.decode_transcript(projected)==dict(d,profile=previous.PROFILE),"previous normalized mismatch")
    req(previous.inspect_transcript(projected)==dict(inspect_transcript(raw),profile=previous.PROFILE),"previous state mismatch")
    return projected

def project_quantity(raw):return previous.project_previous(project_previous(raw))
def project_legacy(raw):return previous.project_legacy(project_previous(raw))
