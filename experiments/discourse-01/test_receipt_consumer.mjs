import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {spawnSync} from "node:child_process";
import {createHash} from "node:crypto";
import {fileURLToPath} from "node:url";
import {canonical,parseStrict,inspectReceipt} from "./receipt_consumer.mjs";
const fixture=readFileSync(new URL("./receipt-vectors.json",import.meta.url));
const F=parseStrict(fixture.toString("utf8"));
const sha=b=>createHash("sha256").update(b).digest("hex");
const clone=o=>JSON.parse(JSON.stringify(o));
const pick=i=>clone(F.cases[i]);
function rehash(r){const {receipt_body_canonical_json_sha256,...body}=r;r.receipt_body_canonical_json_sha256=sha(Buffer.from(canonical(body),"ascii"));}
const CLI=fileURLToPath(new URL("./receipt_consumer.mjs",import.meta.url));
const PY=fileURLToPath(new URL("./task_receipt.py",import.meta.url));
const run=(input)=>spawnSync(process.execPath,[CLI],{input,maxBuffer:1024*1024});
test("frozen fixture and Python canonical Unicode vectors",()=>{
  assert.equal(sha(fixture),"48bf2edceb5277bbffa4be2254e62994a5fca9caafc87ccf61cd44f4ce17f45a");
  for(const x of F.canonical_vectors){assert.equal(canonical(x.value),x.ascii_json);assert.equal(sha(Buffer.from(canonical(x.value),"ascii")),x.sha256);}
  assert.notEqual(canonical("café"),canonical("café"));
});
test("all seven exact Python receipts; status preserved and never authenticated",()=>{
  for(const x of F.cases){const got=inspectReceipt(x.input,x.receipt);assert.equal(got.receipt_status,x.receipt.status);assert.equal(got.integrity_consistent,true);
    for(const k of ["authenticated","sx_replayed","count_recomputed","scientific_truth_verified","authorization_established"])assert.equal(got[k],false);}
});
test("raw UTF8 transcript and evidence bytes changed",()=>{
  let x=pick(0);x.input.prior=x.input.prior.replace("café","café");assert.throws(()=>inspectReceipt(x.input,x.receipt));
  x=pick(0);x.input.append+=" ";assert.throws(()=>inspectReceipt(x.input,x.receipt));
  x=pick(0);x.input.evidence_base64=Buffer.from("different").toString("base64");assert.throws(()=>inspectReceipt(x.input,x.receipt));
});
test("canonical object order irrelevant; semantic edit changes binding",()=>{
  const x=pick(0);x.input.manifest=Object.fromEntries(Object.entries(x.input.manifest).reverse());assert.equal(inspectReceipt(x.input,x.receipt).integrity_consistent,true);
  x.input.manifest.filter_value="café";assert.throws(()=>inspectReceipt(x.input,x.receipt));
  const y=pick(0);y.input.contract.records.reverse();assert.throws(()=>inspectReceipt(y.input,y.receipt));
});
test("wrong receipt body hash and tampered raw status rejected",()=>{
  let x=pick(0);x.receipt.receipt_body_canonical_json_sha256="0".repeat(64);assert.throws(()=>inspectReceipt(x.input,x.receipt));
  x=pick(1);x.receipt.status="MATCH";assert.throws(()=>inspectReceipt(x.input,x.receipt));
});
test("rehashed inconsistency, authority, manifest or issue mismatch rejected",()=>{
  const mutators=[
    r=>{r.status="MATCH";},
    r=>{r.authorization_established=true;},
    r=>{r.task_contract.truth_verified=true;},
    r=>{r.evidence.count_match=true;},
    r=>{r.evidence.binding.metric="wrong";},
    r=>{r.evidence.digest_match=false;},
    r=>{r.issues=[];},
    r=>{r.evidence.reported.total=9007199254740991;},
    r=>{r.claim_binding_valid=false;}
  ];
  for(const mutate of mutators){const x=pick(1);mutate(x.receipt);rehash(x.receipt);assert.throws(()=>inspectReceipt(x.input,x.receipt));}
});
test("prior diversion and structural invalid cannot claim evidence stage",()=>{
  const x=pick(3);x.receipt.evidence=clone(F.cases[0].receipt.evidence);rehash(x.receipt);assert.throws(()=>inspectReceipt(x.input,x.receipt));
  const y=pick(5);y.receipt.claim_binding_valid=true;rehash(y.receipt);assert.throws(()=>inspectReceipt(y.input,y.receipt));
});
test("coherently fabricated self-hash is integrity only; Python replay rejects",()=>{
  const x=pick(1),r=x.receipt;r.evidence.computed=clone(r.evidence.reported);r.evidence.count_match=true;r.evidence.status="MATCH";r.evidence.reason="PINNED_COUNT_MATCH";r.status="MATCH";r.issues=[];rehash(r);
  const got=inspectReceipt(x.input,r);
  assert.equal(got.integrity_consistent,true);assert.equal(got.authenticated,false);assert.equal(got.count_recomputed,false);
  const replay=spawnSync("python",[PY,"replay"],{input:JSON.stringify({...x.input,expected_receipt:r}),encoding:"utf8"});
  assert.equal(replay.status,1);const actual=JSON.parse(replay.stdout);assert.equal(actual.replay_consistent,false);assert.equal(actual.receipt.status,"MISMATCH");
});
test("strict JSON parser: duplicate, Unicode, numeric and nesting limits",()=>{
  for(const bad of ['{"a":1,"a":2}','{"a":1,"\\u0061":2}','"\\ud800"','"\\udc00"','9007199254740992','-9007199254740992','1e0','1.0','NaN','[1,]','{"a":1,}','[01]','\ufeff{}','['.repeat(66)+'0'+']'.repeat(66)])assert.throws(()=>parseStrict(bad));
  assert.equal(parseStrict("9007199254740991"),9007199254740991);
  assert.equal(canonical(parseStrict('"\\ud83d\\ude00"')),'"\\ud83d\\ude00"');
  assert.equal(canonical(parseStrict('{"__proto__":1}')),'{"__proto__":1}');
  assert.throws(()=>canonical(Number.MAX_SAFE_INTEGER+1));assert.throws(()=>canonical(Array(2)));
});
test("strict base64 canonicality and input object shape",()=>{
  const x=pick(0);x.input.evidence_base64+="\n";assert.throws(()=>inspectReceipt(x.input,x.receipt));
  x.input.evidence_base64="Zh==";assert.throws(()=>inspectReceipt(x.input,x.receipt));
  x.input.evidence_base64="";x.input.extra=true;assert.throws(()=>inspectReceipt(x.input,x.receipt));
});
test("actual 2MiB bound and oversized bytes",()=>{
  const x=pick(2);let bytes=Buffer.alloc(2*1024*1024);x.input.evidence_base64=bytes.toString("base64");x.receipt.input_hashes.evidence_bytes_sha256=sha(bytes);rehash(x.receipt);
  assert.equal(inspectReceipt(x.input,x.receipt).receipt_status,"INCONCLUSIVE");
  bytes=Buffer.alloc(2*1024*1024+1);x.input.evidence_base64=bytes.toString("base64");x.receipt.input_hashes.evidence_bytes_sha256=sha(bytes);rehash(x.receipt);
  assert.throws(()=>inspectReceipt(x.input,x.receipt));
});
test("CLI success on recorded failure and generic malformed/oversize stderr",()=>{
  const x=pick(1);let r=run(JSON.stringify({input:x.input,receipt:x.receipt}));assert.equal(r.status,0);assert.equal(JSON.parse(r.stdout).receipt_status,"MISMATCH");
  for(const bad of [Buffer.from([0xff]),"\ufeff{}",'{"input":{},"input":{},"receipt":{}}','{"x":"\\ud800"}','{"x":9007199254740992}',Buffer.alloc(8*1024*1024,65)]){
    r=run(bad);assert.equal(r.status,2);assert.equal(r.stdout.length,0);assert.equal(r.stderr.toString(),"Invalid or inconsistent receipt envelope\n");
  }
});
