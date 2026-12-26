import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {spawnSync} from "node:child_process";
import {fileURLToPath} from "node:url";
import {decodeAndInspect,decodeTranscript,inspectTranscript,encodeTranscript,projectPrevious,projectLegacy,PROFILE} from "./event_decoder.mjs";
import {decodeAndInspect as previousDecode,PROFILE as PREV} from "../discourse-02/quantity_decoder.mjs";
import {decodeAndInspect as legacyDecode,PROFILE as OLD} from "../discourse-01/discourse_decoder.mjs";
const dir=fileURLToPath(new URL(".",import.meta.url)),cli=fileURLToPath(new URL("./event_decoder.mjs",import.meta.url));
const rawFixture=readFileSync(new URL("./event-vectors.json",import.meta.url)),refFixture=readFileSync(new URL("./event-js-reference.json",import.meta.url));
const F=JSON.parse(rawFixture),R=JSON.parse(refFixture),hash=b=>createHash("sha256").update(b).digest("hex");
const H="(hello NOEMA-DISCOURSE/0.3 demo a b)",S="(scope s1 b report statement-context)",T="(scope s2 b event occurrence-scope)",O="(scope s3 b observation observation-scope)",E="(source e1 b https://example.org/report)";
const W=(...r)=>[H,S,T,O,E,...r].join("\n");
const occ=(i="c1",pol="affirm",actor="Team",scope="s2",cert="certain")=>`(claim ${i} b ${actor} reported s1 ${cert} (occurrence (event changed sample ${scope}) ${pol}) (evidence e1))`;
const obs=(i="c2",pol="deny",actor="Team",observer="Lab",scope="s3",eventScope="s2",cert="certain")=>`(claim ${i} b ${actor} reported s1 ${cert} (observation ${observer} ${scope} (event changed sample ${eventScope}) ${pol}) (evidence e1))`;
test("48 frozen author/clarified/boundary labels and full Python outputs, exact JS codec",()=>{
  assert.equal(hash(rawFixture),"e10d9f632340000f86ce4372a8f28e540e2bba39a6a0fe7ef9918d66af186128");assert.equal(hash(refFixture),"9ba36de5a07799b9c6cce2f7287c0ac451e875e8c33d5f4a5b7010c24886e6b3");
  let n=0,bad=0;F.cases.forEach((c,i)=>{
    const r=R.cases[i];assert.equal(c.name,r.name);assert.equal(c.valid,r.valid);
    if(!c.valid){assert.throws(()=>decodeAndInspect(c.transcript),undefined,c.name);bad++;return;}
    const got=decodeAndInspect(c.transcript);assert.deepEqual(got,{normalized:r.normalized,state:r.state},c.name);
    const statements=Object.fromEntries(got.normalized.records.filter(r=>r.type==="claim"&&["occurrence","observation"].includes(r.statement.kind)).map(r=>[r.id,r.statement]));
    const queries=Object.fromEntries(got.normalized.records.filter(r=>r.type==="open"&&["occurrence","observation"].includes(r.query.kind)).map(r=>[r.id,r.query]));
    const actual={statements,queries};for(const k of Object.keys(c.expect))if(!["statements","queries"].includes(k))actual[k]=got.state[k];assert.deepEqual(actual,c.expect);
    assert.equal(encodeTranscript(got.normalized),c.transcript);assert.throws(()=>projectPrevious(c.transcript));assert.throws(()=>projectLegacy(c.transcript));n++;
  });assert.equal(n,12);assert.equal(bad,36);
});
test("44 previous quantity vectors exact projection and 63 legacy vectors chain exact bytes",()=>{
  let n=0,bad=0;const quantity=JSON.parse(readFileSync(new URL("../discourse-02/quantity-vectors.json",import.meta.url)));
  for(const c of quantity.cases){const old=c.transcript,raw=old.replace(PREV,PROFILE);
    if(!c.valid){assert.throws(()=>decodeAndInspect(raw));bad++;continue;}
    const expected=previousDecode(old),got=decodeAndInspect(raw);
    assert.deepEqual(got.normalized,{...expected.normalized,profile:PROFILE});assert.deepEqual(got.state,{...expected.state,profile:PROFILE});
    assert.equal(encodeTranscript(got.normalized),raw);assert.equal(projectPrevious(raw),old);assert.throws(()=>projectLegacy(raw));assert.throws(()=>previousDecode(raw));n++;
  }assert.equal(n,14);assert.equal(bad,30);
  n=0;bad=0;const legacy=JSON.parse(readFileSync(new URL("../discourse-01/discourse-vectors.json",import.meta.url)));
  for(const c of legacy.cases){const old=c.transcript,raw=old.replace(OLD,PROFILE);
    if(!c.reference_valid){assert.throws(()=>decodeAndInspect(raw));bad++;continue;}
    const got=decodeAndInspect(raw);assert.deepEqual(got.normalized,{...c.normalized,profile:PROFILE});assert.deepEqual(got.state,{...c.state,profile:PROFILE});
    assert.equal(projectPrevious(raw),old.replace(OLD,PREV));assert.equal(projectLegacy(raw),old);assert.equal(encodeTranscript(got.normalized),raw);assert.throws(()=>legacyDecode(raw));n++;
  }assert.equal(n,19);assert.equal(bad,44);
});
test("observation denial never implies occurrence denial, explicit scopes and roles",()=>{
  const w=W(occ(),obs());const d=decodeTranscript(w),s=inspectTranscript(w);
  assert.deepEqual(s.conflict_states,{});assert.equal(d.records.at(-1).statement.polarity,"deny");assert.equal(d.records.at(-2).statement.polarity,"affirm");
  assert.deepEqual([d.records.at(-1).speaker,d.records.at(-1).actor,d.records.at(-1).statement.observer],["b","Team","Lab"]);
  assert.deepEqual([d.records.at(-1).scope,d.records.at(-1).statement.observation_scope,d.records.at(-1).statement.event.scope],["s1","s3","s2"]);
  assert.throws(()=>decodeTranscript(w+"\n(conflict f1 a c1 c2)"));assert.equal(s.authorization_established,false);
});
test("wrong observation/event scope and actor/signature boundary; no direct deps",()=>{
  for(const w of [W(obs("c2","deny","Team","Lab","e1")),W(occ("c1","affirm","Team","missing")),W(obs(),obs("c3","affirm","Team","Other"),"(correct r1 a Team c2 c3 (evidence e1))"),W(obs(),obs("c3","affirm","Team","Lab","s1"),"(conflict f1 a c2 c3)"),W(obs(),obs("c3","affirm","Team","Lab","s3","s1"),"(conflict f1 a c2 c3)"),W(obs(),obs("c3","affirm"),"(correct r1 a Other c2 c3 (evidence e1))"),W(occ(),"(depend d1 a s1 target all-pass c1)"),W(obs(),"(depend d1 a s1 target affirm c2)"),W(occ(),"(open q1 a s1 (observation Lab s3 (event changed sample s2)) unknown_evidence)","(answer a1 b q1 c1)")])assert.throws(()=>decodeAndInspect(w));
});
test("observer-act stale answer can be explicitly renewed; historical projection rejects",()=>{
  const w=W(obs("c2","affirm"),"(open q1 a s1 (observation Lab s3 (event changed sample s2)) unknown_evidence)","(answer a1 b q1 c2)","(depend d1 a s1 report resolved q1)",obs("c3","deny"),"(correct r1 a Team c2 c3 (evidence e1))");
  assert.deepEqual(inspectTranscript(w).dependency_states,{d1:"unknown"});
  const renewed=w+"\n(answer a2 b q1 c3)";assert.deepEqual(inspectTranscript(renewed).dependency_states,{d1:"met"});
  const withdrawn=renewed+"\n(withdraw w1 a Team c3 (evidence e1))";assert.deepEqual(inspectTranscript(withdrawn).open_states,{q1:"stale"});assert.throws(()=>projectPrevious(withdrawn));assert.throws(()=>projectLegacy(withdrawn));
  assert.throws(()=>projectPrevious(W("(open q1 a s1 (occurrence (event changed sample s2)) unknown_evidence)")));
});
test("mixed legacy quantity state and observation scope unchanged",()=>{
  const w=W("(claim a1 b Lab reported s1 certain (quantity metric subject (rational 1 3) g (uncertainty not-stated)) (evidence e1))","(open q1 a s1 (quantity metric subject g) unknown_evidence)","(answer r1 b q1 a1)","(depend d1 a s1 report resolved q1)",obs(),"(claim a2 b Lab reported s1 certain (quantity metric subject (rational 1 3) g (uncertainty unknown)) (evidence e1))","(correct r2 a Lab a1 a2 (evidence e1))","(claim a3 b Lab observed s1 certain (count checks 2 2 tests) (evidence e1))","(depend d2 a s1 checks all-pass a3)");
  const s=inspectTranscript(w);assert.deepEqual(s.claim_states,{a1:"superseded",c2:"active",a2:"active",a3:"active"});assert.deepEqual(s.dependency_states,{d1:"unknown",d2:"met"});assert.equal(encodeTranscript(decodeTranscript(w)),w);
});
test("normalized wrong fields and unsafe input reject, no synthetic event identity",()=>{
  const good=decodeTranscript(W(obs()));
  for(const edit of [s=>{s.event.id="Ev1";},s=>{s.observer="not valid";},s=>{s.event.scope="e1";},s=>{s.observation_scope="missing";},s=>{s.polarity=true;},s=>{s.cause="fake";}]){
    const d=JSON.parse(JSON.stringify(good));edit(d.records.at(-1).statement);assert.throws(()=>encodeTranscript(d));}
});
test("200 deterministic postfreeze differential valid/invalid observation correction/answer states",()=>{
  let seed=0xa11ce;const next=()=>{seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return seed>>>0;};const rows=[];
  for(let i=0;i<100;i++){
    const pol=next()%2?"affirm":"deny",other=pol==="affirm"?"deny":"affirm",ob=next()%2?"Lab":"OtherLab",os=next()%2?"s3":"s1",es=next()%2?"s2":"s1";
    const q=`(open q1 a s1 (observation ${ob} ${os} (event changed sample ${es})) unknown_evidence)`;
    const w=W(occ("c1",pol,"Source",es),obs("c2",pol,"Team",ob,os,es),q,"(answer a1 b q1 c2)","(depend d1 a s1 target resolved q1)",obs("c3",other,"Team",ob,os,es),"(correct r1 a Team c2 c3 (evidence e1))","(answer a2 b q1 c3)");
    rows.push(w,next()%2?w.replace("(correct r1 a Team","(correct r1 a Other"):w.replace(`observation ${ob} ${os} (event changed sample ${es}) ${other}`,"observation WrongObserver "+os+" (event changed sample "+es+") "+other));
  }
  const py=spawnSync("python",["-c",`import json,sys;import event_discourse as q
out=[]
for x in json.load(sys.stdin):
 try:out.append({"normalized":q.decode_transcript(x),"state":q.inspect_transcript(x)})
 except ValueError:out.append(None)
print(json.dumps(out))`],{cwd:dir,input:JSON.stringify(rows),encoding:"utf8",maxBuffer:6*1024*1024});
  assert.equal(py.status,0,py.stderr);const expected=JSON.parse(py.stdout);let n=0,bad=0;
  rows.forEach((x,i)=>{if(expected[i]===null){assert.throws(()=>decodeAndInspect(x));bad++;}else{assert.deepEqual(decodeAndInspect(x),expected[i]);assert.equal(encodeTranscript(expected[i].normalized),x);n++;}});
  assert.equal(n,100);assert.equal(bad,100);
});
test("CLI exact bytes and legacy chain, invalid UTF8/duplicates/unsupported projection",()=>{
  const w=W(occ(),obs()),run=(cmd,input)=>spawnSync(process.execPath,[cli,cmd],{input,maxBuffer:1024*1024});let r=run("both",w+"\n");assert.equal(r.status,0);
  const d=JSON.parse(r.stdout);assert.deepEqual(d,decodeAndInspect(w));r=run("encode",JSON.stringify(d.normalized));assert.equal(r.status,0);assert.equal(r.stdout.toString(),w+"\n");
  const legacy=[H,S,E].join("\n");r=run("project01",legacy);assert.equal(r.status,0);assert.equal(r.stdout.toString(),legacy.replace(PROFILE,OLD)+"\n");
  for(const [cmd,b] of [["project02",w],["project01",w],["decode",Buffer.from([0xff])],["decode",w+"\n\n"],["decode",Buffer.alloc(129*16385+2,65)],["encode",'{"profile":"x","profile":"y"}'],["encode",'{"profile":"\\ud800"}']]){
    r=run(cmd,b);assert.equal(r.status,2);assert.equal(r.stdout.length,0);assert.equal(r.stderr.toString(),"Invalid or incompatible event discourse\n");
  }
});
