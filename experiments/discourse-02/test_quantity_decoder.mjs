import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {spawnSync} from "node:child_process";
import {fileURLToPath} from "node:url";
import {decodeAndInspect,decodeTranscript,inspectTranscript,encodeTranscript,projectLegacy,PROFILE} from "./quantity_decoder.mjs";
import {decodeAndInspect as oldDecode,PROFILE as OLD} from "../discourse-01/discourse_decoder.mjs";
const dir=fileURLToPath(new URL(".",import.meta.url));
const cli=fileURLToPath(new URL("./quantity_decoder.mjs",import.meta.url));
const rawFixture=readFileSync(new URL("./quantity-vectors.json",import.meta.url)),referenceFixture=readFileSync(new URL("./quantity-js-reference.json",import.meta.url));
const F=JSON.parse(rawFixture),R=JSON.parse(referenceFixture);
const hash=b=>createHash("sha256").update(b).digest("hex");
const H="(hello NOEMA-DISCOURSE/0.2 demo a b)",S="(scope s1 b sample test)",E="(source e1 b https://example.org/study)";
const C=(i,n,d,u="(uncertainty not-stated)",actor="Lab",mode="reported",cert="certain",unit="g")=>`(claim ${i} b ${actor} ${mode} s1 ${cert} (quantity metric subject (rational ${n} ${d}) ${unit} ${u}) (evidence e1))`;
const W=(...lines)=>[H,S,E,...lines].join("\n");
test("frozen 44 independent expected cases and complete Python reference outputs, exact JS encode/decode",()=>{
  assert.equal(hash(rawFixture),"f93f4fecaf89851968dba978679cd1b8d2172cb5d36c0aad239206e5f769e799");
  assert.equal(hash(referenceFixture),"e0406651862faaa215a1c7db7140004c650951a86ee9dbcae6b2b1c517cd679f");let accepted=0,rejected=0;
  F.cases.forEach((x,i)=>{
    const r=R.cases[i];assert.equal(x.name,r.name);assert.equal(x.valid,r.valid);
    if(!x.valid){assert.throws(()=>decodeAndInspect(x.transcript),undefined,x.name);rejected++;return;}
    const got=decodeAndInspect(x.transcript);assert.deepEqual(got,{normalized:r.normalized,state:r.state},x.name);
    const quantities=Object.fromEntries(got.normalized.records.filter(r=>r.type==="claim"&&r.statement.kind==="quantity").map(r=>[r.id,r.statement]));
    const actual={quantity_statements:quantities};for(const k of Object.keys(x.expect))if(k!=="quantity_statements")actual[k]=got.state[k];
    assert.deepEqual(actual,x.expect,x.name);assert.equal(encodeTranscript(got.normalized),x.transcript);
    assert.throws(()=>projectLegacy(x.transcript));assert.throws(()=>oldDecode(x.transcript.replace(PROFILE,OLD)));accepted++;
  });
  assert.equal(accepted,14);assert.equal(rejected,30);
});
test("all 63 frozen legacy cases: 19 exact original bytes, 44 reject; old version rejects new header",()=>{
  const f=JSON.parse(readFileSync(new URL("../discourse-01/discourse-vectors.json",import.meta.url)));let n=0,no=0;
  for(const x of f.cases){
    let raw=x.transcript.replace(OLD,PROFILE);
    if(!x.reference_valid){assert.throws(()=>decodeAndInspect(raw),undefined,x.name);no++;continue;}
    const got=decodeAndInspect(raw);assert.deepEqual(got.normalized,{...x.normalized,profile:PROFILE});assert.deepEqual(got.state,{...x.state,profile:PROFILE});
    assert.equal(encodeTranscript(got.normalized),raw);assert.equal(projectLegacy(raw),x.transcript);assert.throws(()=>oldDecode(raw));assert.throws(()=>decodeTranscript(x.transcript));n++;
  }
  assert.equal(n,19);assert.equal(no,44);
});
test("mixed legacy state, quantity stale reanswer and direct dependency refusal",()=>{
  const x=W("(claim a1 b Lab observed s1 certain (count checks 2 2 tests) (evidence e1))","(depend d1 b s1 checks all-pass a1)","(open q1 a s1 (quantity metric subject g) unknown_evidence)",C("c1",1,2),"(answer a2 b q1 c1)","(depend d2 b s1 report resolved q1)",C("c2",1,2,"(uncertainty unknown)"),"(correct r1 a Lab c1 c2 (evidence e1))");
  let s=inspectTranscript(x);assert.deepEqual(s.dependency_states,{d1:"met",d2:"unknown"});assert.deepEqual(s.open_states,{q1:"stale"});
  s=inspectTranscript(x+"\n(answer a3 b q1 c2)");assert.deepEqual(s.dependency_states,{d1:"met",d2:"met"});assert.deepEqual(s.open_states,{q1:"resolved"});assert.equal(s.authorization_established,false);
  for(const malformed of [W(C("c1",1,2),"(depend d1 b s1 target all-pass c1)"),W(C("c1",1,2),"(depend d1 b s1 target affirm c1)"),W(C("c1",1,2),"(open q1 a s1 (quantity metric subject kg) unknown_evidence)","(answer a1 b q1 c1)")])assert.throws(()=>decodeAndInspect(malformed));
});
test("quantity query alone and historical quantity cannot be erased by projection",()=>{
  let x=W("(open q1 b s1 (quantity metric subject g) unknown_evidence)");assert.equal(inspectTranscript(x).open_states.q1,"unresolved");assert.throws(()=>projectLegacy(x));
  x=W(C("c1",1,2),"(withdraw w1 a Lab c1 (evidence e1))");assert.equal(inspectTranscript(x).claim_states.c1,"withdrawn");assert.throws(()=>projectLegacy(x));
});
test("exact BigInt range order near binary64, central-only conflict and unit/actor boundary",()=>{
  const u="(uncertainty containing-range (rational 999999999999999997 999999999999999998) (rational 1 1))";
  let x=W(C("c1","999999999999999998","999999999999999999",u));assert.equal(encodeTranscript(decodeTranscript(x)),x);
  assert.throws(()=>decodeTranscript(x.replace("999999999999999997 999999999999999998","1 1")));
  x=W(C("c1","999999999999999998","999999999999999999"),C("c2","999999999999999997","999999999999999998"),"(conflict f1 a c1 c2)");
  assert.equal(inspectTranscript(x).conflict_states.f1,"live");
  for(const bad of [W(C("c1",1,2),C("c2",1,2,"(uncertainty unknown)"),"(conflict f1 a c1 c2)"),W(C("c1",1,2),C("c2",2,3,"(uncertainty unknown)","Other"),"(correct r1 a Lab c1 c2 (evidence e1))"),W(C("c1",1,2),C("c2",2,3,"(uncertainty unknown)","Lab","reported","certain","kg"),"(conflict f1 a c1 c2)")])assert.throws(()=>decodeAndInspect(bad));
});
test("encoder rejects numeric approximation, malformed rationals, extra/unknown fields",()=>{
  const good=decodeTranscript(W(C("c1",1,2)));
  for(const mutate of [s=>{s.value.numerator=1;},s=>{s.value.denominator="02";},s=>{s.value.numerator="-0";},s=>{s.uncertainty.sigma=0;},s=>{s.uncertainty={kind:"containing-range",lower:{numerator:"2",denominator:"1"},upper:{numerator:"3",denominator:"1"}};},s=>{s.unit="";},s=>{s.extra=true;}]){const d=JSON.parse(JSON.stringify(good));mutate(d.records.at(-1).statement);assert.throws(()=>encodeTranscript(d));}
  const bad={...good,profile:OLD};assert.throws(()=>encodeTranscript(bad));
});
test("200 deterministic postfreeze differential exact rational ranges against Python",()=>{
  let seed=0x9e3779b9;const next=()=>{seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return BigInt(seed>>>0);};
  // Consecutive large integers are coprime. For n positive, n/(n+1)
  // strictly increases with n; all these values are near one.
  const rows=[];for(let i=0;i<100;i++){
    const n=900000000000000000n+next()*1000n+BigInt(i);
    const lo=n-1n,hi=n+1n;
    const valid=W(C("c1",n,n+1n,`(uncertainty containing-range (rational ${lo} ${lo+1n}) (rational ${hi} ${hi+1n}))`));
    const invalid=W(C("c1",n,n+1n,`(uncertainty containing-range (rational ${hi} ${hi+1n}) (rational ${lo} ${lo+1n}))`));
    rows.push(valid,invalid);
  }
  const py=spawnSync("python",["-c",`import json,sys;import quantity_discourse as q
out=[]
for x in json.load(sys.stdin):
 try:out.append({"normalized":q.decode_transcript(x),"state":q.inspect_transcript(x)})
 except ValueError:out.append(None)
print(json.dumps(out))`],{cwd:dir,input:JSON.stringify(rows),encoding:"utf8",maxBuffer:4*1024*1024});
  assert.equal(py.status,0,py.stderr);const expected=JSON.parse(py.stdout);let n=0,bad=0;
  rows.forEach((x,i)=>{if(expected[i]===null){assert.throws(()=>decodeAndInspect(x));bad++;}else{assert.deepEqual(decodeAndInspect(x),expected[i]);assert.equal(encodeTranscript(expected[i].normalized),x);n++;}});
  assert.equal(n,100);assert.equal(bad,100);
});
test("CLI exact input/output, explicit project, invalid UTF8/duplicates/unsafe integers/envelope",()=>{
  const x=W(C("c1",1,2));const run=(cmd,input)=>spawnSync(process.execPath,[cli,cmd],{input,maxBuffer:1024*1024});let r=run("both",x+"\n");assert.equal(r.status,0);
  const d=JSON.parse(r.stdout);assert.deepEqual(d,decodeAndInspect(x));r=run("encode",JSON.stringify(d.normalized));assert.equal(r.status,0);assert.equal(r.stdout.toString(),x+"\n");
  const old=H+"\n"+S;r=run("project",old);assert.equal(r.status,0);assert.equal(r.stdout.toString(),old.replace(PROFILE,OLD)+"\n");
  for(const [cmd,b] of [["project",x],["decode",Buffer.from([0xff])],["decode",x+"\n\n"],["decode",Buffer.alloc(129*16385+2,65)],["encode",'{"profile":"x","profile":"y"}'],["encode",'{"profile":"\\ud800"}'],["encode",'{"x":9007199254740992}']]){
    r=run(cmd,b);assert.equal(r.status,2);assert.equal(r.stdout.length,0);assert.equal(r.stderr.toString(),"Invalid or incompatible quantity discourse\n");
  }
});
