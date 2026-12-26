import copy,hashlib,json,subprocess,sys,unittest
from pathlib import Path
from unittest.mock import patch
import ast_carrier as q
import freeze_ast_mutations as m
HERE=Path(__file__).parent;GOLD=HERE.parent/"b11-canonical-01/author-canonical-case.json"
class ASTTests(unittest.TestCase):
 def setUp(self):
  self.raw=(HERE/"author-ast.json").read_bytes();self.g=json.loads(self.raw)
  self.expected=q.cp.normalized(json.loads(GOLD.read_bytes()));self.inventory=json.loads((HERE/"ast-mutation-inventory.json").read_bytes())["cases"]
 def test_author_pins_regeneration_and_full_projection(self):
  self.assertEqual(hashlib.sha256(self.raw).hexdigest(),m.AUTHOR_SHA)
  self.assertEqual(hashlib.sha256(GOLD.read_bytes()).hexdigest(),"c24063662c41afb66a1fa7af45058c1d5499ffb04578aa63f99f10d83bc60043")
  self.assertEqual(hashlib.sha256((HERE/"AST-SPECIFICATION.md").read_bytes()).hexdigest(),"eebd96f2c5a247f0fa4d290a5af56c1ffe414be3da0936594091ea2ea0356466")
  self.assertEqual(hashlib.sha256((HERE/"author-trace-targets.json").read_bytes()).hexdigest(),"25e8871b20563693b32d91d69677a800c9af44171f68e566e7857bbe068f500b")
  self.assertEqual(hashlib.sha256((HERE/"ast-mutation-inventory.json").read_bytes()).hexdigest(),"b85a69b4011dd660f5f7e4ba942d76e905f2f6b84ecb1dd4a0012037379083dd")
  regen=subprocess.run([sys.executable,str(HERE/"author_ast.py"),str(GOLD)],capture_output=True,check=True)
  self.assertEqual(regen.stdout,self.raw)
  doc,t=q.project_ast(self.raw);self.assertEqual(doc,self.expected);self.assertEqual(len(t["records"]),75);self.assertEqual(t["carrier_sha256"],m.AUTHOR_SHA)
  self.assertTrue(q.check_ast(self.raw)["accepted"])
 def test_frozen_mutations_exact_bytes_and_stages(self):
  n=bad=0;counts={}
  for c in self.inventory:
   with self.subTest(case=c["name"]):
    raw=m.mutate(self.g,c["operation"]);self.assertEqual(hashlib.sha256(raw).hexdigest(),c["input_sha256"]);self.assertEqual(len(raw),c["input_bytes"])
    out=q.check_ast(raw);self.assertEqual(out["accepted"],c["accepted"]);self.assertFalse(out["authorization_established"]);stage=c["required_failed_stage"]
    if c["accepted"]:self.assertEqual(out["carrier_trace"],"LOCAL_RESOLVED");self.assertTrue(all(v=="PASS"for v in out["canonical"]["stages"].values()));n+=1
    else:
     counts[stage]=counts.get(stage,0)+1;bad+=1
     if stage.startswith("canonical_"):self.assertEqual(out["carrier_trace"],"LOCAL_RESOLVED");self.assertEqual(out["canonical"]["stages"][stage[len("canonical_"):]],"FAIL")
     else:self.assertEqual(out["carrier_stages"][stage],"FAIL");self.assertEqual(out["carrier_trace"],"NOT_EVALUATED");self.assertIsNone(out["canonical"])
  self.assertEqual((n,bad),(2,77));self.assertEqual(counts,dict(canonical_positive_completeness=39,mapping=15,structural=7,identity=5,canonical_roles=5,chain=4,canonical_source_origins=2))
 def test_actual_trace_all_nodes_paths_and_independent_targets(self):
  _,t=q.project_ast(self.raw);records=t["records"]
  expected=json.loads((HERE/"author-trace-targets.json").read_bytes());self.assertEqual(len(expected),9)
  for k,v in expected.items():self.assertEqual(records[k],v)
  def pointer(s):
   x=self.g
   for k in s.split("/")[1:]:x=x[int(k)]if isinstance(x,list)else x[k]
   return x
  allnodes=[]
  for key,tr in records.items():
   r=pointer(tr["record_path"]);self.assertEqual(r["canonical_key"],key);self.assertEqual(r["id"],tr["record_node"])
   subtree=list(m.walk(r));self.assertEqual(tr["node_ids"],sorted(n["id"]for n in subtree))
   self.assertEqual(tr["ref_target_ids"],sorted({n["target"]for n in subtree if n["ctor"]=="Ref"}))
   self.assertEqual(tr["source_target_ids"],sorted({n["value"]["target"]for n in subtree if n["ctor"]=="Origin"}))
   allnodes+=tr["node_ids"]
  self.assertEqual(len(allnodes),706);self.assertEqual(len(set(allnodes)),706)
  self.assertEqual(len(t["structure_node_ids"]),27);self.assertFalse(set(allnodes)&set(t["structure_node_ids"]))
  self.assertEqual(set(allnodes)|set(t["structure_node_ids"]),{n["id"]for n in m.walk(self.g)})
  self.assertEqual(t["root_id"],self.g["id"]);self.assertEqual(t["header_id"],self.g["children"][0]["id"]);self.assertEqual(t["discourse_id"],self.g["children"][1]["id"])
  self.assertEqual(t["blocks"],[dict(block_id=b["id"],turn_ref_node=b["turn"]["id"],speaker_ref_node=b["speaker"]["id"],turn_target=b["turn"]["target"],speaker_target=b["speaker"]["target"])for b in self.g["children"][1]["children"]])
 def test_local_rename_unordered_siblings_and_exact_trace_replay(self):
  d,t=q.project_ast(self.raw);raw=m.mutate(self.g,{"kind":"rename_permute"});d2,t2=q.project_ast(raw)
  self.assertEqual(d,d2);self.assertNotEqual(t,t2);self.assertTrue(q.replay_trace(raw,d2,t2));self.assertTrue(q.replay_trace(self.raw,d,t))
  with self.assertRaises(q.Invalid):q.replay_trace(raw,d,t)
  bad=copy.deepcopy(t);bad["records"]["T7"]["record_path"]="/children/0"
  with self.assertRaises(q.Invalid):q.replay_trace(self.raw,d,bad)
  with self.assertRaises(q.Invalid):q.project_ast(m.mutate(self.g,{"kind":"swap_blocks","indices":[1,2]}))
 def test_no_gold_lookup_while_projecting_wrong_valid_roles_actual(self):
  with patch.object(q.cp,"load_gold",side_effect=RuntimeError("gold not accessible")):
   d,t=q.project_ast(self.raw);self.assertEqual(d,self.expected)
   with self.assertRaises(RuntimeError):q.check_ast(self.raw)
  c=next(c for c in self.inventory if c["name"]=="wrong_d16_proposition")
  raw=m.mutate(self.g,c["operation"]);d,t=q.project_ast(raw)
  f=next(f for f in d["facts"]if f["fact_id"]=="B11:fact:recorded-scope-limit")
  self.assertEqual(f["arguments"]["proposition"],"P1");self.assertEqual(q.check_ast(raw)["canonical"]["stages"]["roles"],"FAIL")
 def test_fact_omission_no_fill_and_source_distinction(self):
  c=next(c for c in self.inventory if c["name"]=="missing_fact:B11:fact:recorded-scope-limit")
  raw=m.mutate(self.g,c["operation"]);b=q.projection_bundle(raw)
  self.assertNotIn("B11:fact:recorded-scope-limit",{f["fact_id"]for f in b["projection"]["facts"]});self.assertEqual(q.check_ast(raw)["carrier_trace"],"LOCAL_RESOLVED");self.assertFalse(b["canonical"]["accepted"])
  c=next(c for c in self.inventory if c["name"]=="wrong_valid_annotation")
  raw=m.mutate(self.g,c["operation"]);d,t=q.project_ast(raw)
  f=next(f for f in d["facts"]if f["fact_id"]=="B11:fact:independent-check-absent")
  self.assertEqual(f["source"],{"kind":"annotation","annotation_id":"B11:plural-gold-v0.1"});self.assertEqual(q.check_ast(raw)["canonical"]["stages"]["source_origins"],"FAIL")
 def test_cli_malformed_and_actual_bundle(self):
  cli=HERE/"ast_cli.py"
  def run(cmd,raw):return subprocess.run([sys.executable,str(cli),cmd],input=raw,capture_output=True,check=False)
  r=run("check",self.raw);self.assertEqual(r.returncode,0);self.assertEqual(json.loads(r.stdout)["trace_summary"]["covered_ast_nodes"],733)
  r=run("project",self.raw);self.assertEqual(r.returncode,0);self.assertEqual(json.loads(r.stdout),q.projection_bundle(self.raw))
  for raw in(b"\xff",b'{"profile":"x","profile":"y"}',b'{"x":Infinity}',b" "*1000001,b"["*25+b"0"+b"]"*25):
   r=run("check",raw);self.assertEqual(r.returncode,2);self.assertEqual(json.loads(r.stdout)["carrier_stages"]["structural"],"FAIL")
   r=run("project",raw);self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,b"");self.assertNotIn(b"Traceback",r.stderr)
if __name__=="__main__":unittest.main()
