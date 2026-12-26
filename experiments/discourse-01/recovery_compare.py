"""Retrospective comparison of recovered replies, not the lost frozen scorer."""
import json,re,sys
from discourse import PROFILE,decode_transcript,lex
def json_tree(t,numeric=False):
 if isinstance(t,list):
  count=bool(t and t[0]=="count"and len(t)==5)
  return [json_tree(x,count and i in(2,3))for i,x in enumerate(t)]
 if numeric:
  if type(t)is not int or t<0:raise ValueError("integer")
  return str(t)
 if not isinstance(t,str):raise ValueError("text token")
 return lex.atom(t)
def english_tree(line):
 W=r"([^\s;:]+)"
 m=re.fullmatch(r"([A-Z][a-z]+) "+W+r" by "+W+r"(.*)",line)
 if not m:raise ValueError("English prefix")
 k,i,b,tail=m.groups();k=k.lower()
 def exact(pattern):
  x=re.fullmatch(pattern,tail)
  if not x:raise ValueError("English shape")
  return list(x.groups())
 if k=="scope":a=exact(r": "+W+r" "+W)
 elif k=="source":a=exact(r": (https://[^\s]+)")
 elif k=="claim":
  actor,mode,scope,cert,stmt,ev=exact(r" attributed "+W+r" "+W+r" in "+W+r" "+W+r": ([^;]+); evidence ([^;]+)")
  s=stmt.split(" ")
  if s[0]=="count"and len(s)==4:
   if not re.fullmatch(r"(?:0|[1-9][0-9]*)/(?:0|[1-9][0-9]*)",s[2]):raise ValueError("count")
   s=s[:2]+s[2].split("/")+s[3:]
  a=[actor,mode,scope,cert,s,["evidence",*ev.split(" ")]]
 elif k=="conflict":a=exact(r": "+W+r" vs "+W)
 elif k=="correct":
  a=exact(r" attributed "+W+r": "+W+r" -> "+W+r"; evidence ([^;]+)");a[-1]=["evidence",*a[-1].split(" ")]
 elif k=="withdraw":
  a=exact(r" attributed "+W+r": "+W+r"; evidence ([^;]+)");a[-1]=["evidence",*a[-1].split(" ")]
 elif k=="open":
  a=exact(r" in "+W+r": ([^;]+); reason "+W);a[1]=a[1].split(" ")
 elif k=="answer":a=exact(r": "+W+r" -> "+W)
 elif k=="depend":a=exact(r" in "+W+r": "+W+r" requires "+W+r" "+W)
 else:raise ValueError("unknown record")
 def enc(v):return [enc(x)for x in v]if isinstance(v,list)else lex.atom(v)
 return enc([k,i,b,*a])
def native(raw,fmt):
 if fmt=="sx":return raw
 if fmt=="json":return "\n".join(lex.sexp(json_tree(json.loads(x)))for x in raw.split("\n"))
 if fmt=="english":return "\n".join(lex.sexp(english_tree(x))for x in raw.split("\n"))
 raise ValueError("format")
def compare(rows):
 records={};out=[]
 for r in rows:
  c,f=r["case"],r["format"];key=(c,f)
  if key in records:raise ValueError("duplicate")
  h=f"(hello {PROFILE} {c} a b)"
  a=native(r["first"],f);b=native(r["second"],f)
  records[key]=(decode_transcript(h+"\n"+a),decode_transcript(h+"\n"+a+"\n"+b))
 for r in rows:
  c,f=r["case"],r["format"];a,b=records[c,f];x,y=records[c,"sx"]
  out.append(dict(case=c,format=f,first_equal_to_recovered_sx=a==x,full_equal_to_recovered_sx=b==y,response_bytes=len(r["first"].encode())+len(r["second"].encode())))
 return dict(method="retrospective cross-format equivalence, not independent gold or frozen scorer",rows=out)
if __name__=="__main__":print(json.dumps(compare(json.load(sys.stdin)),indent=2))
