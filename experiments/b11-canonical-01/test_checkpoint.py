import copy,hashlib,json,subprocess,sys,unittest
from pathlib import Path
from unittest.mock import patch
import checkpoint as q
import freeze_mutations as m
from checkpoint_shapes import OBJECTS
HERE=Path(__file__).parent
INVENTORY_SHA="a463a5b5f5d5986765409cf677e3b79710f46178a87626d7890ba403fe8c600e"
class CheckpointTests(unittest.TestCase):
 def setUp(self):
  self.raw=(HERE/"author-canonical-case.json").read_bytes()
  self.base=json.loads(self.raw)
  self.inventory=json.loads((HERE/"mutation-inventory.json").read_bytes())["cases"]
 def test_author_fixture_and_complete_precode_mutation_hashes(self):
  self.assertEqual(hashlib.sha256(self.raw).hexdigest(),q.GOLD_SHA)
  self.assertEqual(hashlib.sha256((HERE/"PROPOSED-CHECKPOINT.md").read_bytes()).hexdigest(),"e329b0ef8e1cb45bff8b86f0c685c37fc1d9f9cbe977ce8c9d9715b011cd6dc0")
  self.assertEqual(hashlib.sha256((HERE/"mutation-inventory.json").read_bytes()).hexdigest(),INVENTORY_SHA)
  self.assertEqual([len(self.base[k])for k in ("objects","facts","object_origins")],[37,38,37])
  self.assertEqual(sum(len(o.get("readings",[]))for o in self.base["objects"]),8)
  self.assertEqual(len(self.inventory),172)
  n=bad=0;observed={}
  for c in self.inventory:
   with self.subTest(case=c["name"]):
    raw=m.mutate(self.base,c["operation"]);self.assertEqual(len(raw),c["input_bytes"]);self.assertEqual(hashlib.sha256(raw).hexdigest(),c["input_sha256"])
    out=q.check(raw);self.assertEqual(out["accepted"],c["accepted"]);self.assertEqual(out["carrier_trace"],"NOT_EVALUATED");self.assertFalse(out["authorization_established"])
    if c["accepted"]:self.assertTrue(all(v=="PASS"for v in out["stages"].values()));n+=1
    else:
     stage=c["required_failed_stage"];self.assertEqual(out["stages"][stage],"FAIL");self.assertIsNone(out["current_use"]);bad+=1;observed[stage]=observed.get(stage,0)+1
  self.assertEqual((n,bad),(2,170))
  self.assertEqual(observed,dict(positive_completeness=114,structural=16,roles=13,references=10,identity=8,current_use=7,source_origins=2))
 def test_actual_author_raw_and_permuted_canonical_equal(self):
  report=q.check(self.raw);self.assertTrue(report["accepted"])
  perm=m.mutate(self.base,{"kind":"reverse_sets"});self.assertEqual(q.canonicalize(self.raw),q.canonicalize(perm))
  self.assertEqual(q.canonicalize(q.canonicalize(self.raw).encode()),q.canonicalize(self.raw))
  self.assertEqual(report["carrier_trace"],"NOT_EVALUATED")
 def test_single_shape_resolutions_and_annotation_ids(self):
  self.assertEqual(set(OBJECTS["Observation"]),{"id","type","run_ref"})
  for k in ("MeasurementTargetAlternatives","DisputedStatusAlternatives","ScopeAlternatives","CurrentReferentAlternatives"):
   self.assertEqual(set(OBJECTS[k]),{"id","type","owner_ref","selection_state","selected_reading","source_turn","readings"})
  self.assertTrue(q.ident("B11:plural-gold-v0.1"));self.assertTrue(q.ident("B11:evidence-boundary-v0.1"))
  refs=q.structural(self.base);index=q.identity(self.base);q.references(refs,index)
  self.assertEqual(index["B11:plural-gold-v0.1"],"SourceAnnotation")
 def test_positive_completeness_independent_from_no_forbidden_fact(self):
  c=next(c for c in self.inventory if c["name"]=="missing:facts:B11:fact:recorded-scope-limit")
  out=q.check(m.mutate(self.base,c["operation"]))
  self.assertEqual(out["stages"]["structural"],"PASS");self.assertEqual(out["stages"]["identity"],"PASS");self.assertEqual(out["stages"]["references"],"PASS")
  self.assertEqual(out["stages"]["positive_completeness"],"FAIL");self.assertEqual(out["explicit_forbidden_predicate_count"],0);self.assertFalse(out["accepted"])
  c=next(c for c in self.inventory if c["name"]=="nonendorsement_changes_to_denial")
  out=q.check(m.mutate(self.base,c["operation"]));self.assertEqual(out["explicit_forbidden_predicate_count"],1);self.assertEqual(out["stages"]["structural"],"FAIL")
 def test_typed_reference_vs_wrong_valid_role_vs_source(self):
  for name,st in [("recorded_in_literal_not_id","references"),("t7_target_pair_wrong","roles"),("source_wrong_valid_turn","source_origins")]:
   c=next(c for c in self.inventory if c["name"]==name);out=q.check(m.mutate(self.base,c["operation"]))
   self.assertEqual(out["stages"]["structural"],"PASS");self.assertEqual(out["stages"][st],"FAIL")
   if st!="references":self.assertEqual(out["stages"]["references"],"PASS")
 def test_current_use_history_and_no_truth_claim(self):
  view=q.check(self.raw)["current_use"];self.assertEqual(view["participant"],"A")
  self.assertEqual(view["current_by_turn"],{f"t{i}":"claim_1"if i<=3 else"claim_2"for i in range(1,9)})
  self.assertEqual(view["retained_history"],["claim_1"]);self.assertEqual(view["unresolved_alternatives"],["B11:current:8","B11:scope:3","D7","T7"])
  c=next(c for c in self.inventory if c["name"]=="adoption_premature");out=q.check(m.mutate(self.base,c["operation"]))
  self.assertEqual(out["stages"]["current_use"],"FAIL");self.assertIsNone(out["current_use"])
 def test_authored_fixture_pin_tampering_fails(self):
  with patch.object(q,"GOLD_SHA","0"*64):
   with self.assertRaises(RuntimeError):q.check(self.raw)
 def test_cli_and_malformed_input_fail_closed(self):
  cli=HERE/"checkpoint_cli.py"
  def run(cmd,raw):return subprocess.run([sys.executable,str(cli),cmd],input=raw,capture_output=True,check=False)
  r=run("check",self.raw);self.assertEqual(r.returncode,0);self.assertTrue(json.loads(r.stdout)["accepted"])
  r=run("canonicalize",self.raw);self.assertEqual(r.returncode,0);self.assertEqual(r.stdout.decode(),q.canonicalize(self.raw))
  for raw in (b"\xff",b'{"profile":"x","profile":"y"}',b'{"x":Infinity}',b" "*1000001,b"["*17+b"0"+b"]"*17,b'{"x":"\\ud800"}'):
   r=run("check",raw);self.assertEqual(r.returncode,2);self.assertEqual(json.loads(r.stdout)["stages"]["structural"],"FAIL");self.assertEqual(r.stderr,b"")
   r=run("canonicalize",raw);self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,b"");self.assertNotIn(b"Traceback",r.stderr)
  d=copy.deepcopy(self.base);d["candidate_carrier_ids"]=["ghost"]
  r=run("check",m.encode(d));self.assertEqual(r.returncode,2);self.assertEqual(json.loads(r.stdout)["carrier_trace"],"NOT_EVALUATED")
if __name__=="__main__":unittest.main()
