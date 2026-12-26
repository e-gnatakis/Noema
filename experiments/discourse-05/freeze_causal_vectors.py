"""Pre-code boundary cases plus independent grammar-only author cases."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).parent
H="(hello NOEMA-DISCOURSE/0.5 demo a b)"
S="(scope s1 b report sample-A)"
S2="(scope s2 b occurrence run-A)"
S3="(scope s3 b occurrence run-B)"
E="(source e1 b https://example.org/report)"
A="(claim c1 b Author reported s1 certain (occurrence (event raised input s2) affirm) (evidence e1))"
B="(claim c2 b Author reported s1 uncertain (occurrence (event changed output s3) affirm) (evidence e1))"
D="(claim c3 a Reporter alleged s1 certain (causal c1 c2 deny) (evidence e1))"
Q="(open q1 a s1 (causal c1 c2) unknown_evidence)"
def wire(*r):return "\n".join((H,S,S2,S3,E,*r))
def statement(a="c1",b="c2",p="deny"):return dict(kind="causal",cause_claim=a,effect_claim=b,polarity=p)
def query(a="c1",b="c2"):return dict(kind="causal",cause_claim=a,effect_claim=b)
def states(a="active",b="active"):return dict(cause=a,effect=b)
def valid(n,w,statements,queries,ends,claims,**kwargs):
    e=dict(causal={**statements,**queries},causal_endpoint_states=ends,claim_states=claims,successors={},conflict_states={},open_states={},dependency_states={},authorization_established=False)
    e.update(kwargs)
    return dict(name=n,transcript=w,valid=True,expect=e)
def bad(n,w):return dict(name=n,transcript=w,valid=False)
def boundaries():
    return [
        valid("boundary_uncertain_occurrence_anchor_allowed",wire(A,B,D),{"c3":statement()},{},{"c3":states()},{"c1":"active","c2":"active","c3":"active"}),
        valid("boundary_query_requires_explicit_answer",wire(A,B,D,Q),{"c3":statement()},{"q1":query()},{"c3":states(),"q1":states()},{"c1":"active","c2":"active","c3":"active"},open_states={"q1":"unresolved"}),
        valid("boundary_reverse_signature_is_distinct",wire(A,B,D,D.replace("claim c3","claim c4").replace("causal c1 c2","causal c2 c1").replace("deny","affirm")),{"c3":statement(),"c4":statement("c2","c1","affirm")},{},{"c3":states(),"c4":states()},{"c1":"active","c2":"active","c3":"active","c4":"active"}),
        valid("boundary_endpoint_withdraw_does_not_stale_answer",wire(A,B,D,Q,"(answer a1 b q1 c3)","(depend d1 a s1 report resolved q1)","(withdraw w1 b Author c2 (evidence e1))"),{"c3":statement()},{"q1":query()},{"c3":states(b="withdrawn"),"q1":states(b="withdrawn")},{"c1":"active","c2":"withdrawn","c3":"active"},open_states={"q1":"resolved"},dependency_states={"d1":"met"}),
        valid("boundary_stance_on_causal_claim",wire(A,B,D,"(stance t1 a Reviewer reported s1 certain c3 withhold (evidence e1))"),{"c3":statement()},{},{"c3":states()},{"c1":"active","c2":"active","c3":"active"},stance_target_states={"t1":"active"}),
        valid("boundary_no_self_coreference_for_identical_descriptions",wire(A,A.replace("claim c1","claim c2"),D),{"c3":statement()},{},{"c3":states()},{"c1":"active","c2":"active","c3":"active"}),
        bad("boundary_ref_to_other_relation",wire(A,B,D,D.replace("claim c3","claim c4").replace("causal c1 c2","causal c3 c2"))),
        bad("boundary_ref_to_scope",wire(A,B,D.replace("causal c1 c2","causal s2 c2"))),
        bad("boundary_ref_to_source",wire(A,B,D.replace("causal c1 c2","causal e1 c2"))),
        bad("boundary_missing_future_claim",wire(A,D,B)),
        bad("boundary_ref_to_stance",wire(A,B,"(stance t1 a Reviewer reported s1 certain c1 withhold (evidence e1))",D.replace("causal c1 c2","causal t1 c2"))),
        bad("boundary_duplicate_endpoint",wire(A,B,D.replace("causal c1 c2","causal c1 c1"))),
        bad("boundary_query_denied_endpoint",wire(A,B.replace("affirm","deny"),Q)),
        bad("boundary_quant_anchor",wire(A,B.replace("(occurrence (event changed output s3) affirm)","(quantity metric sample (rational 1 1) g (uncertainty not-stated))"),D)),
        bad("boundary_observation_anchor",wire(A,B.replace("(occurrence (event changed output s3) affirm)","(observation Lab s2 (event changed output s3) affirm)"),D)),
        bad("boundary_wrong_causal_scope",wire(A,B,D.replace("alleged s1","alleged s2"))),
        bad("boundary_unknown_relation_polarity",wire(A,B,D.replace("c2 deny","c2 uncertain"))),
        bad("boundary_query_polarity_not_legal",wire(A,B,Q.replace("causal c1 c2)","causal c1 c2 deny)"))),
        bad("boundary_relation_claim_missing_polarity",wire(A,B,D.replace("c2 deny)","c2)"))),
        bad("boundary_wrong_answer_signature",wire(A,B,D,Q.replace("c1 c2","c2 c1"),"(answer a1 b q1 c3)")),
        bad("boundary_uncertain_answer",wire(A,B,D.replace("certain","uncertain"),Q,"(answer a1 b q1 c3)")),
        bad("boundary_direct_all_pass",wire(A,B,D,"(depend d1 a s1 report all-pass c3)")),
        bad("boundary_direct_affirm",wire(A,B,D,"(depend d1 a s1 report affirm c3)")),
        bad("boundary_wrong_actor_correction",wire(A,B,D,D.replace("claim c3","claim c4").replace("deny","affirm"),"(correct r1 a Stranger c3 c4 (evidence e1))")),
    ]
def freeze():
    spec=HERE/"SPECIFICATION.md";author=HERE/"grammar-author-cases.json"
    cases=json.loads(author.read_text())
    if isinstance(cases,dict):cases=cases["cases"]
    assert len(cases)==24
    all_cases=cases+boundaries()
    assert len(all_cases)==48 and len({c["name"]for c in all_cases})==48
    return dict(profile="NOEMA-CAUSAL-VECTOR-FREEZE/0.1",spec_sha256=hashlib.sha256(spec.read_bytes()).hexdigest(),author_sha256=hashlib.sha256(author.read_bytes()).hexdigest(),method="24 independent grammar-only fictional cases and 24 prespecified boundary cases before codec; authored expectations not runtime output.",cases=all_cases)
if __name__=="__main__":print(json.dumps(freeze(),ensure_ascii=False,indent=2))
