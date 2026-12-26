import copy,hashlib,json,random,subprocess,sys,unittest
from pathlib import Path
import stance_discourse as q
HERE=Path(__file__).parent
F=json.loads((HERE/"stance-vectors.json").read_text())
H="(hello NOEMA-DISCOURSE/0.4 demo a b)";S="(scope s1 b sample sample-A)";E="(source e1 b https://example.org/report)";C="(claim c1 b Author reported s1 certain (fact calibrated sensor affirm) (evidence e1))"
def stance(i="t1",target="c1",s="withhold",mode="reported",cert="certain",actor="Reviewer"):
 return f"(stance {i} a {actor} {mode} s1 {cert} {target} {s} (evidence e1))"
def wire(*r):return "\n".join((H,S,E,*r))
class StanceTests(unittest.TestCase):
 def test_frozen_labels_normalized_stance_exact_state_and_roundtrip(self):
  self.assertEqual(hashlib.sha256((HERE/"stance-vectors.json").read_bytes()).hexdigest(),"dd526eca9cf657e9d750a08d0f63fd698f502a1fd828e2c58b72db871a8e383b")
  self.assertEqual(hashlib.sha256((HERE/"SPECIFICATION.md").read_bytes()).hexdigest(),F["spec_sha256"])
  n=bad=0
  for c in F["cases"]:
   with self.subTest(case=c["name"]):
    if not c["valid"]:
     with self.assertRaises(ValueError):q.decode_transcript(c["transcript"])
     bad+=1;continue
    d=q.decode_transcript(c["transcript"]);s=q.inspect_transcript(c["transcript"]);e=c["expect"]
    actual=dict(stances={r["id"]:r for r in d["records"]if r["type"]=="stance"},**{k:s[k]for k in e if k!="stances"})
    self.assertEqual(actual,e);self.assertEqual(q.encode_transcript(d),c["transcript"])
    if e["stances"]:
     for projector in (q.project_previous,q.project_quantity,q.project_legacy):
      with self.assertRaises(ValueError):projector(c["transcript"])
     for p in (q.previous,q.previous.previous,q.legacy):
      with self.assertRaises(ValueError):p.decode_transcript(c["transcript"].replace(q.PROFILE,p.PROFILE,1))
    else:
     self.assertNotIn("stance_target_states",s)
     self.assertEqual(q.project_previous(c["transcript"]),c["transcript"].replace(q.PROFILE,q.previous.PROFILE,1))
    n+=1
  self.assertEqual((n,bad),(14,34))
 def test_previous_event_48_exact_projection(self):
  f=json.loads((HERE.parent/"discourse-03/event-vectors.json").read_text());n=bad=transition=0
  for c in f["cases"]:
   old=c["transcript"]
   # The earlier corpus has a wrong-version negative with header /0.4,
   # formerly unknown and now intentionally defined. It is not a /0.3
   # header substitution; preserve both version-specific outcomes.
   if old.startswith("(hello "+q.PROFILE+" "):
    self.assertEqual(c["name"],"unknown_header_version");self.assertFalse(c["valid"])
    with self.assertRaises(ValueError):q.previous.decode_transcript(old)
    projected=old.replace(q.PROFILE,q.previous.PROFILE,1)
    self.assertEqual(q.project_previous(old),projected)
    self.assertEqual(q.decode_transcript(old),dict(q.previous.decode_transcript(projected),profile=q.PROFILE))
    transition+=1;continue
   new=old.replace(q.previous.PROFILE,q.PROFILE,1)
   if not c["valid"]:
    with self.assertRaises(ValueError):q.decode_transcript(new)
    bad+=1;continue
   self.assertEqual(q.decode_transcript(new),dict(q.previous.decode_transcript(old),profile=q.PROFILE))
   s=q.inspect_transcript(new);self.assertEqual(s,dict(q.previous.inspect_transcript(old),profile=q.PROFILE));self.assertNotIn("stance_target_states",s)
   self.assertEqual(q.encode_transcript(q.decode_transcript(new)),new);self.assertEqual(q.project_previous(new),old)
   with self.assertRaises(ValueError):q.project_quantity(new)
   n+=1
  self.assertEqual((n,bad,transition),(12,35,1))
 def test_quantity_44_and_legacy_63_exact_chained_projection(self):
  for profile,filename,expected in [(q.previous.previous,"discourse-02/quantity-vectors.json",(14,30)),(q.legacy,"discourse-01/discourse-vectors.json",(19,44))]:
   f=json.loads((HERE.parent/filename).read_text());n=bad=0
   for c in f["cases"]:
    old=c["transcript"];new=old.replace(profile.PROFILE,q.PROFILE,1);valid=c.get("reference_valid",c.get("valid"))
    if not valid:
     with self.assertRaises(ValueError):q.decode_transcript(new)
     bad+=1;continue
    self.assertEqual(q.decode_transcript(new),dict(profile.decode_transcript(old),profile=q.PROFILE))
    self.assertEqual(q.inspect_transcript(new),dict(profile.inspect_transcript(old),profile=q.PROFILE))
    self.assertEqual(q.encode_transcript(q.decode_transcript(new)),new)
    if profile is q.legacy:self.assertEqual(q.project_legacy(new),old)
    else:self.assertEqual(q.project_quantity(new),old)
    n+=1
   self.assertEqual((n,bad),expected)
 def test_legacy_state_absence_and_no_inferred_claim(self):
  w=wire(C);self.assertNotIn("stance_target_states",q.inspect_transcript(w))
  s=q.inspect_transcript(w+"\n"+stance());self.assertEqual(s["claim_states"],{"c1":"active"});self.assertEqual(s["stance_target_states"],{"t1":"active"});self.assertEqual(s["conflict_states"],{})
  self.assertFalse(s["authorization_established"])
 def test_stances_preserve_exact_historical_targets_not_latest(self):
  w=wire(C,stance("t1",s="endorse"),C.replace("claim c1","claim c2").replace("affirm","deny"),"(correct r1 b Author c1 c2 (evidence e1))",stance("t2","c1","reject"),stance("t3","c2","withhold"),"(withdraw w1 b Author c2 (evidence e1))")
  d=q.decode_transcript(w);s=q.inspect_transcript(w)
  self.assertEqual([(r["id"],r["target_claim"],r["stance"])for r in d["records"]if r["type"]=="stance"],[("t1","c1","endorse"),("t2","c1","reject"),("t3","c2","withhold")])
  self.assertEqual(s["stance_target_states"],{"t1":"superseded","t2":"superseded","t3":"withdrawn"})
  self.assertEqual(s["successors"],{"c1":"c2"});self.assertFalse(s["authorization_established"])
  for p in (q.project_previous,q.project_quantity,q.project_legacy):
   with self.assertRaises(ValueError):p(w)
 def test_stance_does_not_change_live_conflict_answer_dependency(self):
  base=wire(C,C.replace("claim c1","claim c2").replace("Author","Critic").replace("affirm","deny"),"(conflict f1 a c1 c2)","(open q1 a s1 (fact calibrated sensor) unknown_evidence)","(answer a1 b q1 c1)","(depend d1 a s1 next affirm c1)")
  old=q.inspect_transcript(base);w=base+"\n"+stance("t1","c1","reject")+"\n"+stance("t2","c2","endorse");new=q.inspect_transcript(w)
  self.assertEqual(new["stance_target_states"],{"t1":"active","t2":"active"})
  for k in ("claim_states","conflict_states","open_states","dependency_states","successors","authorization_established"):self.assertEqual(old[k],new[k])
 def test_existing_record_types_cannot_reference_stance(self):
  for extra in ["(source t1 b https://example.org/other)","(claim c2 b Author reported s1 certain (fact calibrated sensor affirm) (evidence t1))","(correct r1 b Author c1 t1 (evidence e1))","(withdraw w1 a Reviewer t1 (evidence e1))","(conflict f1 a c1 t1)","(depend d1 a s1 next affirm t1)","(open q1 a s1 (fact calibrated sensor) unknown_evidence)\n(answer a1 b q1 t1)"]:
   with self.assertRaises(ValueError):q.decode_transcript(wire(C,stance(),extra))
 def test_union_history_and_mode_certainty_exact(self):
  w=wire(C,stance(mode="alleged",cert="uncertain",actor="ExternalReviewer"))
  r=q.decode_transcript(w)["records"][-1]
  self.assertEqual((r["speaker"],r["actor"],r["mode"],r["certainty"],r["stance"]),("a","ExternalReviewer","alleged","uncertain","withhold"))
  for mutate in [lambda r:r.update(target_claim="e1"),lambda r:r.update(stance="deny"),lambda r:r.update(mode="approve"),lambda r:r.update(evidence=["e1","e1"]),lambda r:r.update(authorized=True),lambda r:r.update(actor=3)]:
   d=q.decode_transcript(w);mutate(d["records"][-1])
   with self.assertRaises(ValueError):q.encode_transcript(d)
 def test_deterministic_interleaved_stance_insertion_preserves_earlier_views(self):
  # Legacy acts can be interleaved freely without changing their relative
  # order; stance history never substitutes or aggregates. Check exact target
  # IDs and all inherited views against the untouched prior profile.
  rng=random.Random(144)
  for _ in range(60):
   n=1+rng.randrange(5);replacement=C.replace("claim c1","claim c2").replace("affirm","deny");correction="(correct r1 b Author c1 c2 (evidence e1))";base=wire(C,replacement,correction)
   old=q.inspect_transcript(base);before=[];after=[]
   for i in range(n):
    target=rng.choice(("c1","c2"));act=stance(f"t{i+1}",target,rng.choice(("endorse","reject","withhold")),cert=rng.choice(("certain","uncertain")))
    (before if target=="c1"and rng.randrange(2)==0 else after).append(act)
   w=wire(C,*before,replacement,correction,*after);d=q.decode_transcript(w);s=q.inspect_transcript(w)
   expect={r["id"]:old["claim_states"][r["target_claim"]]for r in d["records"]if r["type"]=="stance"}
   self.assertEqual(s["stance_target_states"],expect)
   for k in ("claim_states","conflict_states","open_states","dependency_states","successors","authorization_established"):self.assertEqual(old[k],s[k])
 def test_cli_malformed_and_explicit_legacy_chain(self):
  cli=HERE/"stance_cli.py";w=wire(C,stance())
  def run(cmd,b):return subprocess.run([sys.executable,str(cli),cmd],input=b,capture_output=True,check=False)
  r=run("both",(w+"\n").encode());self.assertEqual(r.returncode,0);d=json.loads(r.stdout);self.assertEqual(d["normalized"],q.decode_transcript(w))
  r=run("encode",json.dumps(d["normalized"]).encode());self.assertEqual(r.returncode,0);self.assertEqual(r.stdout.decode(),w+"\n")
  base=wire(C);r=run("project01",base.encode());self.assertEqual(r.returncode,0);self.assertEqual(r.stdout.decode(),base.replace(q.PROFILE,q.legacy.PROFILE)+"\n")
  for cmd,b in [("project03",w.encode()),("project02",w.encode()),("project01",w.encode()),("decode",b"\xff"),("decode",b"x"*(q.MAX_TRANSCRIPT+2)),("decode",(w+"\n\n").encode()),("encode",b'{"profile":"x","profile":"y"}'),("encode",b'{"profile":"\\ud800"}')]:
   r=run(cmd,b);self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,b"");self.assertEqual(r.stderr,b"Invalid or incompatible stance discourse\n")
if __name__=="__main__":unittest.main()
