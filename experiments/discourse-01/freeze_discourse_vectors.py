"""Freeze fictional grammar-author cases and lexical boundary vectors before JS decoder."""
import hashlib,json
from pathlib import Path
from discourse import decode_transcript,inspect_transcript
HERE=Path(__file__).parent
REF="4cf55df2013b355a3f2a2cbab14c8274ba0e7648"
H="(hello NOEMA-DISCOURSE/0.1 demo a b)"
S="(scope s1 b registry sample)"
E="(source e1 b https://example.org/study)"
Q="(claim c1 b b observed s1 certain (count matches 1 2 records) (evidence e1))"
def script(*parts):return "\n".join((H,*parts))
def boundary_cases():
 out=[]
 def add(name,valid,transcript,meaning=None):out.append(dict(name=name,valid=valid,transcript=transcript,meaning=meaning or name,author="boundary-generator"))
 add("two-participants",True,script(S))
 add("sixteen-participants",True,script(S).replace("demo a b","demo "+" ".join(["a","b"]+[f"p{i}"for i in range(14)])))
 add("seventeen-participants",False,script(S).replace("demo a b","demo "+" ".join(["a","b"]+[f"p{i}"for i in range(15)])))
 add("duplicate-participants",False,script(S).replace("demo a b","demo a b a"))
 add("one-participant",False,script(S).replace("demo a b","demo b"))
 add("max-records",True,script(*(f"(scope s{i} b reg t{i})"for i in range(1,129))))
 add("too-many-records",False,script(*(f"(scope s{i} b reg t{i})"for i in range(1,130))))
 add("max-id",True,script("(scope "+"s"*64+" b reg t)"))
 add("too-long-id",False,script("(scope "+"s"*65+" b reg t)"))
 add("unicode-text-1024-codepoints",True,script("(scope s1 b reg "+"😀"*1024+")"))
 add("unicode-text-too-long",False,script("(scope s1 b reg "+"😀"*1025+")"))
 add("nfc-nfd-distinct",True,script("(scope s1 b reg café)","(scope s2 b reg café)"))
 add("required-quoted-unicode",True,script('(scope s1 b reg "café (sample) 😀")'))
 add("quoted-bare-noncanonical",False,script('(scope s1 b reg "sample")'))
 add("noncanonical-escape",False,script('(scope s1 b reg "café \\u0028sample)")'))
 add("whitespace-only-text",False,script('(scope s1 b reg " ")'))
 add("extra-space",False,script(S.replace("scope s1","scope  s1")))
 add("tab-separator",False,script(S.replace("scope s1","scope\ts1")))
 add("trailing-newline",False,script(S)+"\n")
 add("blank-line",False,H+"\n\n"+S)
 add("DEL",False,script(S.replace("sample","sample\x7f")))
 add("max-count",True,script(S,E,Q.replace("1 2","999999999 999999999")))
 for name,v in [("count-too-large","1000000000 1000000000"),("count-leading-zero","01 2"),("count-plus"," +1 2"),("count-negative","-1 2"),("count-passed-exceeds-total","3 2")]:
  add(name,False,script(S,E,Q.replace("1 2",v)))
 sources=[f"(source e{i} b https://example.org/study/{i})" for i in range(1,18)]
 for n,ok in [(16,True),(17,False)]:
  add(f"evidence-{n}",ok,script(S,*sources[:n],Q.replace("(evidence e1)","(evidence "+" ".join(f"e{i}" for i in range(1,n+1))+")")))
 for name,url,ok in [("https-port443","https://example.org:443/a",True),("ipv4-valid","https://127.0.0.1/path",True),("ipv4-leading-zero","https://127.00.0.1/path",False),("ipv4-short","https://127.0.1/path",False),("https-unicode-path","https://example.org/café",True),("https-percent-good","https://example.org/%2F",True),("https-percent-invalid","https://example.org/%2",False),("http","http://example.org/study",False),("https-query","https://example.org/x?a=1",False),("https-fragment","https://example.org/x#y",False),("https-userinfo","https://user@example.org/study",False),("https-port-other","https://example.org:8080/a",False),("https-host-no-dot","https://localhost/a",False),("https-quoted-parentheses",'"https://example.org/a(b)"',True)]:
  add(name,ok,script(S,f"(source e1 b {url})"))
 add("frame-too-large",False,script("(scope s1 b reg "+"x"*16384+")"))
 add("depth-too-large",False,script("(scope s1 b reg "+"("*10+"x"+")"*10+")"))
 add("unknown-record",False,script("(authorize x b s1)"))
 return out
def freeze():
 independent=json.loads((HERE/"grammar-author-cases.json").read_text())
 cases=[dict(x,author="grammar-only-independent")for x in independent]+boundary_cases()
 names=set()
 for x in cases:
  assert x["name"] not in names;names.add(x["name"])
  try:
   decoded=decode_transcript(x["transcript"]);state=inspect_transcript(x["transcript"])
   x.update(reference_valid=True,normalized=decoded,state=state)
  except (ValueError,TypeError,UnicodeError,RecursionError):x.update(reference_valid=False,normalized=None,state=None)
  x["expected_agrees_reference"]=x["reference_valid"]==x["valid"]
 return dict(profile="NOEMA-DISCOURSE-INTEROP-FREEZE/0.1",reference_commit=REF,method="Independent grammar-only authored cases + explicit lexical boundary generator. Python exact normalization and ledger observation frozen before independent JS decoder. Expected/reference disagreements retained; all fictional.",cases=cases)
if __name__=="__main__":print(json.dumps(freeze(),ensure_ascii=False,indent=2))
