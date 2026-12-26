import copy,hashlib,json,random,subprocess,sys,unittest
from pathlib import Path
import event_discourse as x
HERE=Path(__file__).parent
F=json.loads((HERE/"event-vectors.json").read_text())
H="(hello NOEMA-DISCOURSE/0.3 demo a b)"
S="(scope s1 b report statement-context)"
T="(scope s2 b event occurrence-scope)"
O="(scope s3 b observation observation-scope)"
E="(source e1 b https://example.org/report)"
def wire(*r):return "\n".join((H,S,T,O,E,*r))
def occurrence(i="c1",pol="affirm",actor="Team",scope="s2",mode="reported",cert="certain"):
 return f"(claim {i} b {actor} {mode} s1 {cert} (occurrence (event changed sample {scope}) {pol}) (evidence e1))"
def observation(i="c2",pol="deny",actor="Team",observer="Lab",scope="s3",event_scope="s2",mode="reported",cert="certain"):
 return f"(claim {i} b {actor} {mode} s1 {cert} (observation {observer} {scope} (event changed sample {event_scope}) {pol}) (evidence e1))"
class EventTests(unittest.TestCase):
 def test_original_author_and_preimplementation_clarification_retained(self):
  original=json.loads((HERE/"grammar-author-original.json").read_text());correction=json.loads((HERE/"grammar-author-clarification.json").read_text())
  self.assertEqual(hashlib.sha256((HERE/"grammar-author-original.json").read_bytes()).hexdigest(),F["author_original_sha256"])
  self.assertEqual(hashlib.sha256((HERE/"grammar-author-clarification.json").read_bytes()).hexdigest(),F["author_clarification_sha256"])
  self.assertEqual(correction,{"two_exact_signature_conflicts_and_denied_answer":{"conflict_states":{"f1":"live","f2":"live"}},"open_observation_question_without_matching_answer":{"open_states":{"q1":"unresolved"}}})
  for orig,frozen in zip(original,F["cases"]):
   copy_=copy.deepcopy(orig)
   if orig["name"]in correction:copy_["expect"].update(correction[orig["name"]])
   self.assertEqual(dict(copy_,author="grammar-only-independent"),frozen)
 def test_frozen_labels_statements_queries_state_exact_roundtrip(self):
  self.assertEqual(hashlib.sha256((HERE/"event-vectors.json").read_bytes()).hexdigest(),"e10d9f632340000f86ce4372a8f28e540e2bba39a6a0fe7ef9918d66af186128")
  self.assertEqual(hashlib.sha256((HERE/"SPECIFICATION.md").read_bytes()).hexdigest(),F["spec_sha256"])
  n=bad=0
  for c in F["cases"]:
   with self.subTest(case=c["name"]):
    if not c["valid"]:
     with self.assertRaises(ValueError):x.decode_transcript(c["transcript"])
     bad+=1;continue
    d=x.decode_transcript(c["transcript"]);s=x.inspect_transcript(c["transcript"]);e=c["expect"]
    actual=dict(statements={r["id"]:r["statement"]for r in d["records"]if r["type"]=="claim"and r["statement"]["kind"]in x.EXTENDED},queries={r["id"]:r["query"]for r in d["records"]if r["type"]=="open"and r["query"]["kind"]in x.EXTENDED},**{k:s[k]for k in e if k not in("statements","queries")})
    self.assertEqual(actual,e);self.assertEqual(x.encode_transcript(d),c["transcript"])
    for f in (x.project_previous,x.project_legacy):
     with self.assertRaises(ValueError):f(c["transcript"])
    for old in (x.previous,x.legacy):
     with self.assertRaises(ValueError):old.decode_transcript(c["transcript"].replace(x.PROFILE,old.PROFILE,1))
    n+=1
  self.assertEqual((n,bad),(12,36))
 def test_previous_quantity_cases_exact_projection_and_legacy_refusal(self):
  f=json.loads((HERE.parent/"discourse-02/quantity-vectors.json").read_text());n=bad=0
  for c in f["cases"]:
   old=c["transcript"];new=old.replace(x.previous.PROFILE,x.PROFILE,1)
   if not c["valid"]:
    with self.assertRaises(ValueError):x.decode_transcript(new)
    bad+=1;continue
   self.assertEqual(x.decode_transcript(new),dict(x.previous.decode_transcript(old),profile=x.PROFILE))
   self.assertEqual(x.inspect_transcript(new),dict(x.previous.inspect_transcript(old),profile=x.PROFILE))
   self.assertEqual(x.encode_transcript(x.decode_transcript(new)),new);self.assertEqual(x.project_previous(new),old)
   with self.assertRaises(ValueError):x.project_legacy(new)
   n+=1
  self.assertEqual((n,bad),(14,30))
 def test_legacy_63_cases_chain_projection_exact_original_bytes(self):
  f=json.loads((HERE.parent/"discourse-01/discourse-vectors.json").read_text());n=bad=0
  for c in f["cases"]:
   old=c["transcript"];new=old.replace(x.legacy.PROFILE,x.PROFILE,1)
   if not c["reference_valid"]:
    with self.assertRaises(ValueError):x.decode_transcript(new)
    bad+=1;continue
   self.assertEqual(x.decode_transcript(new),dict(c["normalized"],profile=x.PROFILE))
   self.assertEqual(x.inspect_transcript(new),dict(c["state"],profile=x.PROFILE))
   self.assertEqual(x.project_previous(new),old.replace(x.legacy.PROFILE,x.previous.PROFILE,1));self.assertEqual(x.project_legacy(new),old)
   self.assertEqual(x.encode_transcript(x.decode_transcript(new)),new);n+=1
  self.assertEqual((n,bad),(19,44))
 def test_denial_of_observation_does_not_deny_occurrence_or_create_conflict(self):
  w=wire(occurrence(),observation());s=x.inspect_transcript(w);self.assertEqual(s["conflict_states"],{});self.assertEqual(s["claim_states"],{"c1":"active","c2":"active"})
  d=x.decode_transcript(w);self.assertEqual([r["statement"]["polarity"]for r in d["records"]if r["type"]=="claim"],["affirm","deny"])
  with self.assertRaises(ValueError):x.decode_transcript(w+"\n(conflict f1 a c1 c2)")
 def test_observer_actor_scope_exact_and_correction_boundary(self):
  for w in [
   wire(observation(),observation("c3","affirm",observer="OtherLab"),"(correct r1 a Team c2 c3 (evidence e1))"),
   wire(observation(),observation("c3","affirm",scope="s1"),"(conflict f1 a c2 c3)"),
   wire(observation(),observation("c3","affirm",event_scope="s1"),"(conflict f1 a c2 c3)"),
   wire(observation(),observation("c3","affirm"),"(correct r1 a Other c2 c3 (evidence e1))"),
   wire(occurrence(),"(open q1 a s1 (observation Lab s3 (event changed sample s2)) unknown_evidence)","(answer a1 b q1 c1)"),
   wire(observation(cert="uncertain"),"(open q1 a s1 (observation Lab s3 (event changed sample s2)) unknown_evidence)","(answer a1 b q1 c2)")]:
   with self.assertRaises(ValueError):x.decode_transcript(w)
 def test_stale_observation_answer_can_renew_but_not_implicitly(self):
  w=wire(observation(pol="affirm"),"(open q1 a s1 (observation Lab s3 (event changed sample s2)) unknown_evidence)","(answer a1 b q1 c2)","(depend d1 a s1 next resolved q1)",observation("c3","deny"),"(correct r1 a Team c2 c3 (evidence e1))")
  self.assertEqual(x.inspect_transcript(w)["dependency_states"],{"d1":"unknown"})
  new=w+"\n(answer a2 b q1 c3)";self.assertEqual(x.inspect_transcript(new)["dependency_states"],{"d1":"met"})
  d=x.decode_transcript(new);self.assertEqual(d["records"][-2]["actor"],"Team");self.assertFalse(x.inspect_transcript(new)["authorization_established"])
  stale=new+"\n(withdraw w1 a Team c3 (evidence e1))";self.assertEqual(x.inspect_transcript(stale)["open_states"],{"q1":"stale"})
  for projector in (x.project_previous,x.project_legacy):
   with self.assertRaises(ValueError):projector(stale)
 def test_mixed_quantity_and_legacy_state_with_occurrence(self):
  w=wire("(claim a1 b Lab reported s1 certain (quantity metric subject (rational 1 3) g (uncertainty not-stated)) (evidence e1))","(open q1 a s1 (quantity metric subject g) unknown_evidence)","(answer r1 b q1 a1)","(depend d1 a s1 next resolved q1)",occurrence(),"(claim a2 b Lab reported s1 certain (quantity metric subject (rational 1 3) g (uncertainty unknown)) (evidence e1))","(correct r2 a Lab a1 a2 (evidence e1))","(claim a3 b Lab observed s1 certain (count checks 2 2 tests) (evidence e1))","(depend d2 a s1 checks all-pass a3)")
  s=x.inspect_transcript(w);self.assertEqual(s["claim_states"],{"a1":"superseded","c1":"active","a2":"active","a3":"active"});self.assertEqual(s["dependency_states"],{"d1":"unknown","d2":"met"})
 def test_false_normalized_extra_fields_and_invalid_refs_reject(self):
  good=x.decode_transcript(wire(observation()))
  for edit in [
   lambda s:s["event"].update(id="Ev1"),lambda s:s.update(observer="not valid"),lambda s:s["event"].update(scope="e1"),
   lambda s:s.update(observation_scope="missing"),lambda s:s.update(polarity=True),lambda s:s.update(cause="fake")
  ]:
   d=copy.deepcopy(good);edit(d["records"][-1]["statement"])
   with self.assertRaises(ValueError):x.encode_transcript(d)
 def test_actual_sourced_occurrence_preserves_report_not_observation(self):
  c=next(r for r in F["cases"]if r["name"]=="palmer_pinned_reported_occurrence");d=x.decode_transcript(c["transcript"]);r=d["records"][-1]
  self.assertEqual((r["speaker"],r["actor"],r["mode"],r["statement"]["kind"],r["statement"]["event"]["scope"]),("b","Library","reported","occurrence","s2"))
  self.assertNotIn("observer",r["statement"]);self.assertEqual(r["statement"]["event"]["predicate"],"local-descriptive-calculation-matched-pinned-result")
 def test_cli_malformed_and_explicit_legacy_chain(self):
  cli=HERE/"event_cli.py";w=wire(occurrence())
  def run(cmd,b):return subprocess.run([sys.executable,str(cli),cmd],input=b,capture_output=True,check=False)
  r=run("both",(w+"\n").encode());self.assertEqual(r.returncode,0);d=json.loads(r.stdout);self.assertEqual(d["normalized"],x.decode_transcript(w))
  r=run("encode",json.dumps(d["normalized"]).encode());self.assertEqual(r.returncode,0);self.assertEqual(r.stdout.decode(),w+"\n")
  legacy="\n".join((H,S,E));r=run("project01",legacy.encode());self.assertEqual(r.returncode,0);self.assertEqual(r.stdout.decode(),legacy.replace(x.PROFILE,x.legacy.PROFILE)+"\n")
  for cmd,b in [("project02",w.encode()),("project01",w.encode()),("decode",b"\xff"),("decode",b"x"*(x.MAX_TRANSCRIPT+2)),("decode",(w+"\n\n").encode()),("encode",b'{"profile":"x","profile":"y"}'),("encode",b'{"profile":"\\ud800"}')]:
   r=run(cmd,b);self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,b"");self.assertEqual(r.stderr,b"Invalid or incompatible event discourse\n")
if __name__=="__main__":unittest.main()
