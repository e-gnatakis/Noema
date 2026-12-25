"""Deterministic positional symbolic subset, not learned latent communication."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/"run-002"))
from run002_semantic_target import validate_run002_target,PROFILE as TARGET
BOOK_RAW=(ROOT/"codebook.json").read_bytes()
BOOK=json.loads(BOOK_RAW); BOOK_SHA=hashlib.sha256(BOOK_RAW).hexdigest()
NODES=BOOK["nodes"];PROPS={"r","m","n","l"};VERSION=1;MAX_BYTES=65536
def canonical(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def req(c,m):
 if not c:raise ValueError(m)
def node_encode(n):
 if not isinstance(n,dict):return n
 kind=n["kind"];name=n["predicate"] if kind=="proposition" else kind
 tag,fields=next((k,v[1:]) for k,v in NODES.items() if v[0]==name)
 source=n["roles"] if tag in PROPS else n
 return [tag]+[node_encode(source[f.rstrip("?")]) for f in fields if f.rstrip("?") in source]
def node_decode(v,depth=0):
 req(depth<=16,"wire nesting")
 if not isinstance(v,list):return v
 req(v and isinstance(v[0],str) and v[0] in NODES,"unsupported tag")
 tag=v[0];name,*fields=NODES[tag]
 req(len(fields)-(fields[-1].endswith("?"))<=len(v)-1<=len(fields),"wrong arity")
 args={f.rstrip("?"):node_decode(x,depth+1) for f,x in zip(fields,v[1:])}
 return {"kind":"proposition","predicate":name,"roles":args} if tag in PROPS else {"kind":name,**args}
def encode(target):
 validate_run002_target(target)
 rows=[]
 for r in target["records"]:
  req(r["act_id"] is None,"subset only supports null act_id")
  base=[r["speaker"],r["item"],node_encode(r["content"])]
  rows.append(["o",*base,r["truth_alternatives"],r["preferred_alternative"]] if r["type"]=="open_item" else ["c",*base,r["complete"]] if "complete" in r else ["a",*base])
 wire=canonical([VERSION,BOOK_SHA,target["participants"],rows])
 req(len(wire)<=MAX_BYTES,"wire size limit")
 return wire
def decode(raw):
 req(isinstance(raw,bytes) and len(raw)<=MAX_BYTES,"wire bytes limit")
 try:v=json.loads(raw.decode("utf-8"))
 except (UnicodeError,RecursionError) as exc:raise ValueError("invalid wire") from exc
 req(isinstance(v,list) and len(v)==4 and type(v[0]) is int and v[0]==VERSION and v[1]==BOOK_SHA,"version/codebook mismatch")
 req(isinstance(v[3],list),"records must be array")
 rows=[]
 for r in v[3]:
  req(isinstance(r,list) and r and isinstance(r[0],str) and r[0] in BOOK["records"] and len(r)==1+len(BOOK["records"][r[0]]),"record tag/arity")
  tag,speaker,item,body,*tail=r
  out={"type":"open_item" if tag=="o" else "assertion","act_id":None,"speaker":speaker,"item":item,"author":speaker,"content":node_decode(body)}
  if tag=="c":out["complete"]=tail[0]
  if tag=="o":out.update(truth_alternatives=tail[0],preferred_alternative=tail[1])
  rows.append(out)
 result={"profile":TARGET,"participants":v[2],"records":rows}
 validate_run002_target(result)
 req(encode(result)==raw,"noncanonical or unsupported wire")
 return result

def encode_batch(targets):
 """One codebook pin for a batch; all packets independently roundtrip."""
 req(isinstance(targets,list) and 1<=len(targets)<=100,"batch count")
 payload=[json.loads(encode(x))[2:] for x in targets]
 raw=canonical([VERSION,BOOK_SHA,payload])
 req(len(raw)<=MAX_BYTES,"batch size limit")
 return raw

def decode_batch(raw):
 req(isinstance(raw,bytes) and len(raw)<=MAX_BYTES,"batch bytes limit")
 try:v=json.loads(raw.decode("utf-8"))
 except (UnicodeError,RecursionError) as exc:raise ValueError("invalid batch") from exc
 req(isinstance(v,list) and len(v)==3 and type(v[0]) is int and v[0]==VERSION and v[1]==BOOK_SHA and isinstance(v[2],list),"batch version/codebook mismatch")
 req(1<=len(v[2])<=100,"batch count")
 result=[]
 for item in v[2]:
  req(isinstance(item,list) and len(item)==2,"batch item arity")
  result.append(decode(canonical([VERSION,BOOK_SHA,*item])))
 req(encode_batch(result)==raw,"noncanonical batch")
 return result
