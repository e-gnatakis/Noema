"""Combine independent written-grammar expectations and explicit boundary cases before code."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).parent
SPEC_COMMIT="8d5d566f8c9afdff988e18c0478f944ba4f379c2"
H="(hello NOEMA-DISCOURSE/0.3 demo a b)"
S="(scope s1 b report statement-context)"
T="(scope s2 b event occurrence-scope)"
O="(scope s3 b observation observation-scope)"
E="(source e1 b https://example.org/report)"
def wire(*lines):return "\n".join((H,S,T,O,E,*lines))
def ev(p="changed",subject="sample",scope="s2"):return {"kind":"event_description","predicate":p,"subject":subject,"scope":scope}
def occurrence(pol="affirm",e=None):return {"kind":"occurrence","event":e or ev(),"polarity":pol}
def observation(pol="affirm",observer="Lab",scope="s3",e=None):return {"kind":"observation","observer":observer,"observation_scope":scope,"event":e or ev(),"polarity":pol}
def state(claims=None,successors=None,conflicts=None,opens=None,deps=None):
 return {"claim_states":claims or {},"successors":successors or {},"conflict_states":conflicts or {},"open_states":opens or {},"dependency_states":deps or {},"authorization_established":False}
def boundary_cases():
 out=[]
 def add(name,valid,raw,statements=None,queries=None,states=None):
  out.append(dict(name=name,valid=valid,transcript=raw,expect=dict(statements=statements or {},queries=queries or {},**(states or state()))if valid else None,author="boundary-generator"))
 c1="(claim c1 b Team reported s1 certain (occurrence (event changed sample s2) affirm) (evidence e1))"
 c2="(claim c2 b Team reported s1 certain (observation Lab s3 (event changed sample s2) deny) (evidence e1))"
 add("same-scope-is-explicit",True,wire(c2.replace("Lab s3","Lab s1").replace("sample s2","sample s1")),{"c2":observation("deny",scope="s1",e=ev(scope="s1"))},states=state({"c2":"active"}))
 add("repeated-description-not-identity",True,wire(c1,c1.replace("claim c1","claim c2")),{"c1":occurrence(),"c2":occurrence()},states=state({"c1":"active","c2":"active"}))
 add("unicode-description-exact",True,wire(c1.replace("changed sample","changed \"café observation\"")),{"c1":occurrence(e=ev(subject="café observation"))},states=state({"c1":"active"}))
 add("mixed-quantity/act",True,wire("(claim q1 b Lab reported s1 certain (quantity metric subject (rational 1 3) g (uncertainty not-stated)) (evidence e1))",c2),{"c2":observation("deny")},states=state({"q1":"active","c2":"active"}))
 add("event-scope-missing",False,wire(c1.replace("sample s2","sample missing")))
 add("event-scope-wrong-kind",False,wire(c1.replace("sample s2","sample e1")))
 add("obs-scope-wrong-kind",False,wire(c2.replace("Lab s3","Lab e1")))
 add("obs-scope-missing",False,wire(c2.replace("Lab s3","Lab missing")))
 add("event-ref-forward",False,"\n".join((H,S,O,E,c1,T)))
 add("observation-ref-forward",False,"\n".join((H,S,T,E,c2,O)))
 add("query-event-ref-forward",False,"\n".join((H,S,O,E,"(open q1 a s1 (occurrence (event changed sample s2)) unknown_evidence)",T)))
 add("query-observation-ref-wrong-kind",False,wire("(open q1 a s1 (observation Lab e1 (event changed sample s2)) unknown_evidence)"))
 add("bare-event-not-statement",False,wire(c1.replace("(occurrence (event changed sample s2) affirm)","(event changed sample s2)")))
 add("invented-event-id",False,wire(c1.replace("(event changed sample s2)","(event Ev1 changed sample s2)")))
 add("missing-event-scope",False,wire(c1.replace("(event changed sample s2)","(event changed sample)")))
 add("invalid-observer-id",False,wire(c2.replace("Lab s3","\"Lab Team\" s3")))
 add("missing-polarity",False,wire(c1.replace("s2) affirm)","s2))")))
 add("unsupported-causal-relation",False,wire(c1.replace("(occurrence (event changed sample s2) affirm)","(cause (event changed sample s2) (event changed other s3))")))
 add("old-profile-occurrence",False,wire(c1).replace("NOEMA-DISCOURSE/0.3","NOEMA-DISCOURSE/0.2",1))
 add("old-profile-observation",False,wire(c2).replace("NOEMA-DISCOURSE/0.3","NOEMA-DISCOURSE/0.1",1))
 add("different-observation-scope-not-correction",False,wire(c2,c2.replace("claim c2","claim c3").replace("Lab s3","Lab s1").replace("deny","affirm"),"(correct r1 a Team c2 c3 (evidence e1))"))
 add("event-occurrence-not-answer-to-observation",False,wire(c1,"(open q1 a s1 (observation Lab s3 (event changed sample s2)) unknown_evidence)","(answer a1 b q1 c1)"))
 add("direct-event-all-pass",False,wire(c1,"(depend d1 a s1 target all-pass c1)"))
 add("direct-observation-affirm",False,wire(c2,"(depend d1 a s1 target affirm c2)"))
 return out
def freeze():
 original=HERE/"grammar-author-original.json";correction=HERE/"grammar-author-clarification.json"
 independent=json.loads(original.read_text());clarification=json.loads(correction.read_text())
 for x in independent:
  if x["name"]in clarification:
   changed=clarification[x["name"]];assert set(changed)<= {"conflict_states","open_states"} and x["valid"]
   x["expect"].update(changed)
 cases=[dict(x,author="grammar-only-independent")for x in independent]+boundary_cases()
 assert len({x["name"]for x in cases})==len(cases)
 return dict(profile="NOEMA-OCCURRENCE-OBSERVATION-CONFORMANCE-FREEZE/0.1",spec_commit=SPEC_COMMIT,spec_sha256=hashlib.sha256((HERE/"SPECIFICATION.md").read_bytes()).hexdigest(),
 author_original_sha256=hashlib.sha256(original.read_bytes()).hexdigest(),author_clarification_sha256=hashlib.sha256(correction.read_bytes()).hexdigest(),
 author_clarification="Before any implementation, author clarified only existing conflict/open state labels (active→live, open→unresolved) against written legacy grammar; original retained, no trial/retry or after-code gold alteration.",
 method="Independent written grammar labels/normalized new fields/state and explicit boundary expectations before any implementation. All fictional except an authored reported packet recomputation-status occurrence. Legacy corpora frozen separately. No inference or event code used.",cases=cases)
if __name__=="__main__":print(json.dumps(freeze(),ensure_ascii=False,indent=2))
