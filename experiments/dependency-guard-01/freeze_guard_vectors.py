"""Combine independent fictional guard-author cases and prespecified boundaries."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).parent
H="(hello NOEMA-DISCOURSE/0.4 demo a b)";S="(scope s1 a project demo)";E="(source e1 a https://example.org/report)"
C="(claim c1 a Author reported s1 certain (fact ready build affirm) (evidence e1))"
D="(claim c2 b Reviewer observed s1 certain (fact ready build deny) (evidence e1))"
DEP="(depend d1 a s1 release affirm c1)";F="(conflict f1 a c1 c2)"
Q="(open q1 a s1 (fact ready build) unknown_evidence)";A="(answer a1 b q1 c1)"
RQ="(depend d2 a s1 release resolved q1)"
def w(*r):return "\n".join((H,S,E,*r))
def dec(raw,support,live=()):
    live=sorted(live);guard="blocked_live_conflict"if raw=="met"and live else raw
    return dict(raw_state=raw,supporting_claim=support,live_conflict_ids=live,guarded_state=guard,policy_satisfied=guard=="met")
def ok(name,wire,**decisions):return dict(name=name,transcript=wire,valid=True,expect=dict(raw_dependency_states={k:v["raw_state"]for k,v in decisions.items()},decisions=decisions,authorization_established=False))
def bad(name,wire):return dict(name=name,transcript=wire,valid=False)
def boundaries():
    return [
     ok("boundary_raw_met_no_conflict",w(C,DEP),d1=dec("met","c1")),
     ok("boundary_opposite_but_no_explicit_conflict",w(C,D,DEP),d1=dec("met","c1")),
     ok("boundary_stance_is_not_conflict",w(C,"(stance t1 b Reviewer reported s1 certain c1 reject (evidence e1))",DEP),d1=dec("met","c1")),
     ok("boundary_raw_met_live_conflict",w(C,D,F,DEP),d1=dec("met","c1",["f1"])),
     ok("boundary_multiple_conflicts_sorted",w(C,D,D.replace("claim c2","claim c3").replace("Reviewer","Other"),"(conflict z1 a c1 c2)","(conflict a1 b c3 c1)",DEP),d1=dec("met","c1",["a1","z1"])),
     ok("boundary_raw_unmet_diagnostic",w(C,D,F,DEP.replace("c1","c2")),d1=dec("unmet","c2",["f1"])),
     ok("boundary_raw_unknown_diagnostic",w(C.replace("certain","uncertain"),D,F,DEP),d1=dec("unknown","c1",["f1"])),
     ok("boundary_historical_conflict_off",w(C,D,F,"(withdraw w1 b Reviewer c2 (evidence e1))",DEP),d1=dec("met","c1")),
     ok("boundary_direct_old_no_successor",w(C,D,F,C.replace("claim c1","claim c3").replace("affirm","deny"),"(correct r1 a Author c1 c3 (evidence e1))",DEP),d1=dec("unknown","c1")),
     ok("boundary_resolved_question_live_conflict",w(C,D,F,Q,A,RQ),d2=dec("met","c1",["f1"])),
     ok("boundary_stale_answer_exact_history",w(C,Q,A,C.replace("claim c1","claim c3").replace("affirm","deny"),"(correct r1 a Author c1 c3 (evidence e1))",RQ),d2=dec("unknown","c1")),
     ok("boundary_no_answer_no_support",w(Q,RQ),d2=dec("unknown",None)),
     ok("boundary_no_dependencies",w(C,D,F)),
     bad("boundary_unknown_profile",w(C,DEP).replace("NOEMA-DISCOURSE/0.4","NOEMA-DISCOURSE/0.6")),
     bad("boundary_older_unsupported",w(C,DEP).replace("NOEMA-DISCOURSE/0.4","NOEMA-DISCOURSE/0.3")),
     bad("boundary_forward_claim",w(DEP,C)),
     bad("boundary_wrong_dependency_kind",w(C,DEP.replace("affirm","all-pass"))),
     bad("boundary_wrong_resolved_prerequisite",w(C,DEP.replace("affirm","resolved"))),
     bad("boundary_same_value_conflict",w(C,D.replace("deny","affirm"),F,DEP)),
     bad("boundary_duplicate_pair_conflict",w(C,D,F,"(conflict f2 b c2 c1)",DEP)),
     bad("boundary_wrong_reference_scope",w(C,"(scope s2 b project other)",DEP.replace("s1","s2"))),
     bad("boundary_invalid_source_url",w(C,DEP).replace("https://example.org/report","http://example.org/report")),
     bad("boundary_duplicate_participant",w(C,DEP).replace("demo a b","demo a a")),
     bad("boundary_raw_terminal_LF",w(C,DEP)+"\n")
    ]
def freeze():
    a=HERE/"grammar-author-cases.json";spec=HERE/"SPECIFICATION.md"
    authored=json.loads(a.read_text());authored=authored["cases"]if isinstance(authored,dict)else authored
    assert len(authored)==24
    cases=authored+boundaries();assert len(cases)==48 and len({c["name"]for c in cases})==48
    return dict(profile="NOEMA-DEPENDENCY-GUARD-VECTOR-FREEZE/0.1",spec_sha256=hashlib.sha256(spec.read_bytes()).hexdigest(),author_sha256=hashlib.sha256(a.read_bytes()).hexdigest(),method="Independent grammar-only fictional cases and boundary expectations frozen before implementation, no actual Real004 transcript.",cases=cases)
if __name__=="__main__":print(json.dumps(freeze(),ensure_ascii=False,indent=2))
