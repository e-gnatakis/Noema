"""Rebuilt NOEMA-DISCOURSE/0.1 experimental typed evidence ledger."""
import importlib.util
import sys
from pathlib import Path
_spec=importlib.util.spec_from_file_location("_discourse_lex",Path(__file__).resolve().parents[1]/"coordination-03/coord_v03.py")
lex=importlib.util.module_from_spec(_spec);sys.modules[_spec.name]=lex;_spec.loader.exec_module(lex)
PROFILE="NOEMA-DISCOURSE/0.1"
MAX_TRANSCRIPT=129*16385
F={"scope":("dimension","target"),"source":("url",),"claim":("actor","mode","scope","certainty","statement","evidence"),"conflict":("left","right"),"correct":("actor","old","new","evidence"),"withdraw":("actor","old","evidence"),"open":("scope","query","reason"),"answer":("question","claim"),"depend":("scope","target","condition","prerequisite")}
ENUM={"mode":{"alleged","observed","reported"},"certainty":{"certain","uncertain"},"reason":{"clarify_scope","unknown_evidence"},"condition":{"all-pass","affirm","resolved"}}
ID={"actor","scope","left","right","old","new","question","claim","prerequisite"}
req=lex.require
def statement(x,query=False):
 req(isinstance(x,list)and x and x[0]in("count","fact"),"statement kind")
 k=x[0]
 if k=="count":
  req(len(x)==(3 if query else 5),"count shape")
  d=dict(kind=k,metric=lex.decode(x[1]),unit=lex.decode(x[-1]))
  if not query:
   p,t=lex.uint(x[2]),lex.uint(x[3]);req(p<=t,"count exceeds total");d.update(passed=p,total=t)
 else:
  req(len(x)==(3 if query else 4),"fact shape")
  d=dict(kind=k,predicate=lex.decode(x[1]),subject=lex.decode(x[2]))
  if not query:req(x[3]in("affirm","deny"),"polarity");d["polarity"]=x[3]
 return d
def field(k,v):
 if k in ID:return lex.ident(v)
 if k in ENUM:req(isinstance(v,str)and v in ENUM[k],"enum");return v
 if k in ("dimension","target"):return lex.decode(v)
 if k=="url":return lex.url(lex.decode(v))
 if k in ("statement","query"):return statement(v,k=="query")
 req(k=="evidence" and isinstance(v,list)and 2<=len(v)<=17 and v[0]=="evidence","evidence required")
 a=[lex.ident(y)for y in v[1:]];req(len(a)==len(set(a)),"duplicate evidence");return a
def signature(s):return ("count",s["metric"],s["unit"])if s["kind"]=="count" else ("fact",s["predicate"],s["subject"])
def value(s):return (s["passed"],s["total"])if s["kind"]=="count" else s["polarity"]
def ledger(records):
 seen={};positions={};active={};successors={};answers={};conflicts={};deps={};scopes=set();sources=set();pairs=set()
 def prior(i,k=None):
  req(i in seen,"undefined/forward ref");v=seen[i];req(k is None or v["type"]==k,"reference kind");return v
 def current(i):
  v=prior(i,"claim");req(active[i]=="active","inactive claim");return v
 def evid(x):
  for i in x:prior(i,"source")
 def openstate(i):return "unresolved"if i not in answers else "resolved"if active[answers[i]]=="active"else"stale"
 for n,r in enumerate(records):
  k,i=r["type"],r["id"];req(i not in seen,"duplicate ID")
  if k=="scope":
   s=(r["dimension"],r["target"]);req(s not in scopes,"duplicate scope");scopes.add(s)
  elif k=="source":
   req(r["url"]not in sources,"duplicate source");sources.add(r["url"])
  elif k=="claim":prior(r["scope"],"scope");evid(r["evidence"]);active[i]="active"
  elif k=="conflict":
   a,b=current(r["left"]),current(r["right"]);pair=frozenset((a["id"],b["id"]))
   req(len(pair)==2 and pair not in pairs and a["scope"]==b["scope"]and signature(a["statement"])==signature(b["statement"])and value(a["statement"])!=value(b["statement"]),"invalid conflict");pairs.add(pair);conflicts[i]=tuple(pair)
  elif k=="correct":
   a,b=current(r["old"]),current(r["new"])
   req(positions[a["id"]]<positions[b["id"]]and a["actor"]==r["actor"]==b["actor"]and a["scope"]==b["scope"]and signature(a["statement"])==signature(b["statement"]),"invalid correction")
   req((value(a["statement"]),a["certainty"],a["mode"])!=(value(b["statement"]),b["certainty"],b["mode"]),"redundant correction");evid(r["evidence"]);active[a["id"]]="superseded";successors[a["id"]]=b["id"]
  elif k=="withdraw":
   a=current(r["old"]);req(a["actor"]==r["actor"],"withdrawal actor");evid(r["evidence"]);active[a["id"]]="withdrawn"
  elif k=="open":prior(r["scope"],"scope")
  elif k=="answer":
   q=prior(r["question"],"open");c=current(r["claim"])
   req(openstate(q["id"])!="resolved"and q["scope"]==c["scope"]and signature(q["query"])==signature(c["statement"])and c["certainty"]=="certain","invalid answer");answers[q["id"]]=c["id"]
  elif k=="depend":
   prior(r["scope"],"scope");p=prior(r["prerequisite"],"open"if r["condition"]=="resolved"else"claim")
   req(p["scope"]==r["scope"],"dependency scope")
   if r["condition"]!="resolved":req(p["statement"]["kind"]==("count"if r["condition"]=="all-pass"else"fact"),"dependency type")
   deps[i]=r
  seen[i]=r;positions[i]=n
 def dep(r):
  p=seen[r["prerequisite"]]
  if r["condition"]=="resolved":return "met"if openstate(p["id"])=="resolved"else"unknown"
  if active[p["id"]]!="active"or p["certainty"]!="certain":return"unknown"
  s=p["statement"]
  if r["condition"]=="all-pass":return "unknown"if s["total"]==0 else"met"if s["passed"]==s["total"]else"unmet"
  return "met"if s["polarity"]=="affirm"else"unmet"
 return dict(claim_states=active,successors=successors,conflict_states={i:"live"if all(active[x]=="active"for x in v)else"historical"for i,v in conflicts.items()},open_states={i:openstate(i)for i,r in seen.items()if r["type"]=="open"},dependency_states={i:dep(r)for i,r in deps.items()},authorization_established=False)
def decode_transcript(raw):
 try:
  req(isinstance(raw,str)and len(raw.encode())<=MAX_TRANSCRIPT,"transcript size")
  lines=raw.split("\n");req(2<=len(lines)<=129 and all(lines),"line count")
  h=lex.tree_of(lines[0]);req(5<=len(h)<=19 and h[:2]==["hello",PROFILE],"wrong hello")
  ctx=lex.ident(h[2]);participants=[lex.ident(x)for x in h[3:]];req(len(participants)==len(set(participants)),"duplicate participant")
  rs=[]
  for line in lines[1:]:
   t=lex.tree_of(line);req(len(t)>=3 and isinstance(t[0],str)and t[0]in F,"record type")
   k,i,s,*a=t;lex.ident(i);lex.ident(s);req(s in participants and len(a)==len(F[k]),"speaker/fields")
   rs.append(dict(type=k,id=i,speaker=s,**{key:field(key,v)for key,v in zip(F[k],a)}))
  ledger(rs);return dict(profile=PROFILE,context=ctx,participants=participants,records=rs)
 except (TypeError,KeyError,AttributeError,UnicodeError,OverflowError,RecursionError)as e:raise ValueError("malformed discourse")from e
def inspect_transcript(raw):
 d=decode_transcript(raw)
 return dict(profile=PROFILE,context=d["context"],participants=d["participants"],record_count=len(d["records"]),**ledger(d["records"]))
def _statement_tree(s,q=False):
 req(isinstance(s,dict),"statement")
 k=s.get("kind")
 if k=="count":
  req(set(s)==({"kind","metric","unit"} if q else {"kind","metric","unit","passed","total"}),"count fields")
  out=[k,lex.atom(s["metric"])]
  if not q:
   req(all(type(s[x])is int and s[x]>=0 for x in ("passed","total")),"integer required");out.extend([str(s["passed"]),str(s["total"])])
  return out+[lex.atom(s["unit"])]
 req(k=="fact" and set(s)==({"kind","predicate","subject"} if q else {"kind","predicate","subject","polarity"}),"fact fields")
 return [k,lex.atom(s["predicate"]),lex.atom(s["subject"])]+([]if q else [s["polarity"]])
def encode_transcript(d):
 try:
  req(isinstance(d,dict)and set(d)=={"profile","context","participants","records"}and d["profile"]==PROFILE,"root fields")
  req(isinstance(d["participants"],list)and isinstance(d["records"],list),"lists")
  lines=[lex.sexp(["hello",PROFILE,lex.ident(d["context"]),*[lex.ident(p)for p in d["participants"]]])]
  for r in d["records"]:
   k=r["type"];req(k in F and set(r)=={"type","id","speaker",*F[k]},"record fields")
   a=[]
   for key in F[k]:
    v=r[key]
    if key in ID:a.append(lex.ident(v))
    elif key in ("statement","query"):a.append(_statement_tree(v,key=="query"))
    elif key=="evidence":req(isinstance(v,list),"evidence list");a.append(["evidence",*[lex.ident(x)for x in v]])
    else:a.append(lex.atom(v))
   lines.append(lex.sexp([k,lex.ident(r["id"]),lex.ident(r["speaker"]),*a]))
  wire="\n".join(lines);req(decode_transcript(wire)==d,"noncanonical normalized transcript");return wire
 except (TypeError,KeyError,AttributeError,UnicodeError,OverflowError,RecursionError)as e:raise ValueError("malformed normalized transcript")from e
