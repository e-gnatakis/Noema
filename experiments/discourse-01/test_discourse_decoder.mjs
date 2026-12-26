import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {spawnSync} from "node:child_process";
import {fileURLToPath} from "node:url";
import {decodeAndInspect,decodeTranscript,inspectTranscript} from "./discourse_decoder.mjs";
const fixture=readFileSync(new URL("./discourse-vectors.json",import.meta.url));
const F=JSON.parse(fixture);
const dir=fileURLToPath(new URL(".",import.meta.url));
const cli=fileURLToPath(new URL("./discourse_decoder.mjs",import.meta.url));
const H="(hello NOEMA-DISCOURSE/0.1 demo a b)",S="(scope s1 b registry sample)",E="(source e1 b https://example.org/study)";
const C=(i,p,t,actor="Lab",mode="observed",certainty="certain")=>`(claim ${i} b ${actor} ${mode} s1 ${certainty} (count matches ${p} ${t} records) (evidence e1))`;
const raw=(...lines)=>[H,S,E,...lines].join("\n");
test("frozen grammar/reference fixture byte pin and 63 exact conformance outcomes",()=>{
  assert.equal(createHash("sha256").update(fixture).digest("hex"),"8336d3c3b1741fcdfffa499c0a3eb4848146fc7819859a33f48829504742a188");let accepted=0,rejected=0;
  for(const x of F.cases){
    assert.equal(x.expected_agrees_reference,true,x.name);
    if(x.reference_valid){assert.deepEqual(decodeAndInspect(x.transcript),{normalized:x.normalized,state:x.state},x.name);accepted++;}
    else{assert.throws(()=>decodeAndInspect(x.transcript),undefined,x.name);rejected++;}
  }
  assert.equal(accepted,19);assert.equal(rejected,44);
});
test("stale answer may be explicitly renewed; old prerequisite still unknown",()=>{
  const x=raw("(open q1 b s1 (count matches records) unknown_evidence)",C("c1",1,2),"(answer a1 b q1 c1)","(depend d1 b s1 coverage all-pass c1)","(depend d2 b s1 release resolved q1)",C("c2",2,2),"(correct r1 a Lab c1 c2 (evidence e1))","(answer a2 a q1 c2)","(depend d3 a s1 coverage all-pass c2)");
  const s=inspectTranscript(x);
  assert.deepEqual(s.claim_states,{c1:"superseded",c2:"active"});
  assert.deepEqual(s.open_states,{q1:"resolved"});assert.deepEqual(s.dependency_states,{d1:"unknown",d2:"met",d3:"met"});
  assert.equal(s.authorization_established,false);
});
test("mode-only correction preserves attributed actor distinct from speaker",()=>{
  const x=raw(C("c1",1,2,"ExternalLab","reported"),C("c2",1,2,"ExternalLab","observed"),"(correct r1 a ExternalLab c1 c2 (evidence e1))");
  assert.deepEqual(inspectTranscript(x).successors,{c1:"c2"});
  const d=decodeTranscript(x);assert.equal(d.records[4].actor,"ExternalLab");assert.equal(d.records[4].speaker,"a");
});
test("semantic negatives: redundant correction, duplicate reversed conflict, overlapping answer, invalid scope/kind",()=>{
  const fail=[
    raw(C("c1",1,2),C("c2",1,2),"(correct r1 a Lab c1 c2 (evidence e1))"),
    raw(C("c1",1,2),C("c2",2,2),"(conflict f1 a c1 c2)","(conflict f2 a c2 c1)"),
    raw(C("c1",1,2),C("c2",1,2),"(conflict f1 a c1 c2)"),
    raw("(open q1 b s1 (count matches records) unknown_evidence)",C("c1",1,2),C("c2",2,2),"(answer a1 b q1 c1)","(answer a2 b q1 c2)"),
    raw("(scope s2 b registry other)",C("c1",1,2),"(depend d1 b s2 coverage all-pass c1)"),
    raw(C("c1",1,2),"(depend d1 b s1 coverage affirm c1)"),
    raw("(scope s2 a registry sample)"),
    raw("(source e2 a https://example.org/study)"),
    raw(C("c1",1,2),"(withdraw w1 b Lab c1 (evidence e1))","(depend d1 b s1 coverage all-pass c1)","(withdraw w2 b Lab c1 (evidence e1))")
  ];
  for(const x of fail)assert.throws(()=>decodeTranscript(x),undefined,x);
});
test("withdrawn prerequisites unknown and recorded conflict becomes historical",()=>{
  const x=raw(C("c1",1,2),C("c2",2,2),"(conflict f1 a c1 c2)","(depend d1 b s1 coverage all-pass c2)","(withdraw w1 a Lab c2 (evidence e1))");
  const s=inspectTranscript(x);assert.deepEqual(s.conflict_states,{f1:"historical"});assert.deepEqual(s.dependency_states,{d1:"unknown"});
});
test("deterministic postfreeze 200 randomized reference comparisons",()=>{
  let seed=0x9e3779b9;const next=()=>{seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return seed>>>0;};
  const rows=[];
  for(let i=0;i<100;i++){
    const total=1+next()%50,p=next()%(total+1),q=(p+1)%(total+1),certainty=next()%2?"certain":"uncertain";
    const x=raw(C("c1",p,total,"Lab","reported",certainty),C("c2",q,total,"Lab","observed","certain"),"(conflict f1 a c1 c2)","(depend d1 a s1 coverage all-pass c1)","(correct r1 a Lab c1 c2 (evidence e1))","(depend d2 a s1 coverage all-pass c2)");
    rows.push(x,x.replace("(correct r1 a Lab","(correct r1 a OtherLab"));
  }
  const py=spawnSync("python",["-c",`import json,sys;from discourse import decode_transcript,inspect_transcript
out=[]
for x in json.load(sys.stdin):
 try:out.append({"normalized":decode_transcript(x),"state":inspect_transcript(x)})
 except ValueError:out.append(None)
print(json.dumps(out))`],{cwd:dir,input:JSON.stringify(rows),encoding:"utf8",maxBuffer:4*1024*1024});
  assert.equal(py.status,0,py.stderr);const expected=JSON.parse(py.stdout);assert.equal(expected.length,200);
  let accepts=0,rejects=0;
  rows.forEach((x,i)=>{if(expected[i]===null){assert.throws(()=>decodeAndInspect(x));rejects++;}else{assert.deepEqual(decodeAndInspect(x),expected[i]);accepts++;}});
  assert.equal(accepts,100);assert.equal(rejects,100);
});
test("CLI UTF8, resource limit, terminal LF convention and generic errors",()=>{
  const x=raw(C("c1",1,2));const run=input=>spawnSync(process.execPath,[cli,"both"],{input,maxBuffer:1024*1024});
  let r=run(x+"\n");assert.equal(r.status,0);assert.deepEqual(JSON.parse(r.stdout),decodeAndInspect(x));
  for(const bad of [x+"\n\n",Buffer.from([0xff]),"\ufeff"+x,Buffer.alloc(129*16385+2,65),x.replace("sample","sample\ud800")]){
    // JS string-to-stream cannot retain a lone surrogate; use direct API for
    // this case below, as UTF-8 would replace it with a valid scalar.
    if(typeof bad==="string"&&bad.includes("\ud800")){assert.throws(()=>decodeAndInspect(bad));continue;}
    r=run(bad);assert.equal(r.status,2);assert.equal(r.stdout.length,0);assert.equal(r.stderr.toString(),"Invalid NOEMA discourse\n");
  }
  assert.throws(()=>decodeTranscript(x+"\n"));assert.throws(()=>decodeTranscript(x.replace("sample",'"\\ud800"')));
});
