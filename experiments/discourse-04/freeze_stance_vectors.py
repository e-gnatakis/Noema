"""Combine independent written-grammar expectations and explicit boundary cases before code."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).parent
SPEC_COMMIT="fd53935e486ac33b6f7475ca1c6b4a4fdbef158c"
H="(hello NOEMA-DISCOURSE/0.4 demo a b)"
S="(scope s1 b sample sample-A)"
E="(source e1 b https://example.org/report)"
C="(claim c1 b Author reported s1 certain (fact calibrated sensor affirm) (evidence e1))"
def record(i="t1",target="c1",s="withhold",mode="reported",certainty="certain",actor="Reviewer",evidence=None):
 return {"type":"stance","id":i,"speaker":"a","actor":actor,"mode":mode,"scope":"s1","certainty":certainty,"target_claim":target,"stance":s,"evidence":evidence or ["e1"]}
def state(claims=None,successors=None,conflicts=None,opens=None,deps=None,targets=None):
 d={"claim_states":claims or {},"successors":successors or {},"conflict_states":conflicts or {},"open_states":opens or {},"dependency_states":deps or {},"authorization_established":False}
 if targets is not None:d["stance_target_states"]=targets
 return d
def wire(*r):return "\n".join((H,S,E,*r))
def boundary_cases():
 out=[]
 def add(name,valid,raw,stances=None,states=None):
  out.append(dict(name=name,valid=valid,transcript=raw,expect=dict(stances=stances or {},**(states or state()))if valid else None,author="boundary-generator"))
 t="(stance t1 a Reviewer reported s1 certain c1 withhold (evidence e1))"
 add("no-stance-view",True,wire(C),states=state({"c1":"active"}))
 add("historical-target-after-withdrawal",True,wire(C,"(withdraw w1 a Author c1 (evidence e1))",t),{"t1":record()},state({"c1":"withdrawn"},targets={"t1":"withdrawn"}))
 add("quantity-target-attitude-not-truth",True,wire("(claim c1 b Author reported s1 certain (quantity sample-metric subject (rational 1 3) g (uncertainty not-stated)) (evidence e1))",t),{"t1":record()},state({"c1":"active"},targets={"t1":"active"}))
 add("occurrence-target-reject-not-denial",True,wire("(claim c1 b Author reported s1 certain (occurrence (event moved sample s1) affirm) (evidence e1))",t.replace("withhold","reject")),{"t1":record(s="reject")},state({"c1":"active"},targets={"t1":"active"}))
 add("duplicate-reports-separate-ids",True,wire(C,t,t.replace("stance t1","stance t2")),{"t1":record(),"t2":record(i="t2")},state({"c1":"active"},targets={"t1":"active","t2":"active"}))
 sources=[f"(source e{i} b https://example.org/s/{i})" for i in range(2,18)]
 for n,ok in [(16,True),(17,False)]:
  refs=[f"e{i}" for i in range(1,n+1)]
  add(f"stance-evidence-{n}",ok,wire(*sources[:n-1],C,t.replace("(evidence e1)","(evidence "+" ".join(refs)+")")),{"t1":record(evidence=refs)}if ok else None,state({"c1":"active"},targets={"t1":"active"})if ok else None)
 add("duplicate-stance-evidence",False,wire(C,t.replace("(evidence e1)","(evidence e1 e1)")))
 add("source-not-target-claim",False,wire(C,t.replace("c1 withhold","e1 withhold")))
 add("stance-not-target-claim",False,wire(C,t,t.replace("stance t1","stance t2").replace("c1 withhold","t1 withhold")))
 add("target-claim-forward",False,wire(t,C))
 add("scope-mismatch",False,wire("(scope s2 b sample other)",C,t.replace("reported s1","reported s2")))
 add("scope-wrong-kind",False,wire(C,t.replace("reported s1","reported e1")))
 add("evidence-forward",False,wire(C,t.replace("evidence e1","evidence e2"),"(source e2 b https://example.org/other)"))
 add("evidence-wrong-kind",False,wire(C,t.replace("evidence e1","evidence c1")))
 add("unknown-stance-token",False,wire(C,t.replace("withhold","nonendorse")))
 add("stance-missing-evidence",False,wire(C,t.replace(" (evidence e1)","")))
 add("stance-record-id-collision",False,wire(C,t.replace("stance t1","stance c1")))
 add("direct-affirm-stance",False,wire(C,t,"(depend d1 b s1 review affirm t1)"))
 add("direct-resolved-stance",False,wire(C,t,"(depend d1 b s1 review resolved t1)"))
 add("withdraw-stance-record",False,wire(C,t,"(withdraw w1 b Reviewer t1 (evidence e1))"))
 add("correct-to-stance-record",False,wire(C,t,"(correct r1 a Author c1 t1 (evidence e1))"))
 add("answer-from-stance",False,wire(C,t,"(open q1 a s1 (fact calibrated sensor) unknown_evidence)","(answer r1 b q1 t1)"))
 add("old-profile-stance",False,wire(C,t).replace("NOEMA-DISCOURSE/0.4","NOEMA-DISCOURSE/0.3",1))
 return out
def freeze():
 independent=json.loads((HERE/"grammar-author-cases.json").read_text())
 cases=[dict(x,author="grammar-only-independent")for x in independent]+boundary_cases()
 assert len({x["name"]for x in cases})==len(cases)
 return dict(profile="NOEMA-STANCE-CONFORMANCE-FREEZE/0.1",spec_commit=SPEC_COMMIT,spec_sha256=hashlib.sha256((HERE/"SPECIFICATION.md").read_bytes()).hexdigest(),
 method="Independent written grammar labels/normalized stance/state and explicit boundary expectations before any implementation. All fictional. Legacy corpora frozen separately. No inferred endorsement or runtime code used.",cases=cases)
if __name__=="__main__":print(json.dumps(freeze(),ensure_ascii=False,indent=2))
