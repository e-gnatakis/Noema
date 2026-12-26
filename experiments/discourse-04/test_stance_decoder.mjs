import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {spawnSync} from "node:child_process";
import {fileURLToPath} from "node:url";
import * as q from "./stance_decoder.mjs";
import * as p3 from "../discourse-03/event_decoder.mjs";
import * as p2 from "../discourse-02/quantity_decoder.mjs";
import * as p1 from "../discourse-01/discourse_decoder.mjs";
const dir=fileURLToPath(new URL(".",import.meta.url)),cli=fileURLToPath(new URL("./stance_decoder.mjs",import.meta.url));
const rawFixture=readFileSync(new URL("./stance-vectors.json",import.meta.url)),refFixture=readFileSync(new URL("./stance-js-reference.json",import.meta.url));
const F=JSON.parse(rawFixture),R=JSON.parse(refFixture),hash=b=>createHash("sha256").update(b).digest("hex");
const H="(hello NOEMA-DISCOURSE/0.4 demo a b)",S="(scope s1 b sample sample-A)",E="(source e1 b https://example.org/report)";
const C="(claim c1 b Author reported s1 certain (fact calibrated sensor affirm) (evidence e1))";
const W=(...r)=>[H,S,E,...r].join("\n");
const T=(i="t1",target="c1",s="withhold",mode="reported",cert="certain",actor="Reviewer")=>`(stance ${i} a ${actor} ${mode} s1 ${cert} ${target} ${s} (evidence e1))`;
const C2=C.replace("claim c1","claim c2").replace("affirm","deny"),B="(correct r1 b Author c1 c2 (evidence e1))";
test("48 frozen originals and full Python states, exact roundtrip and projections",()=>{
  assert.equal(hash(rawFixture),"dd526eca9cf657e9d750a08d0f63fd698f502a1fd828e2c58b72db871a8e383b");
  assert.equal(hash(refFixture),"b4fdc5e96f24e63846eefebb27538a5361ae6ae6f7e35fed40b24f8a173ea0fc");
  let n=0,bad=0;
  F.cases.forEach((c,i)=>{
    const r=R.cases[i];assert.equal(c.name,r.name);assert.equal(c.valid,r.valid);
    if(!c.valid){assert.throws(()=>q.decodeAndInspect(c.transcript),undefined,c.name);bad++;return;}
    const got=q.decodeAndInspect(c.transcript);assert.deepEqual(got,{normalized:r.normalized,state:r.state},c.name);
    const stances=Object.fromEntries(got.normalized.records.filter(r=>r.type==="stance").map(r=>[r.id,r]));
    const actual={stances};for(const k of Object.keys(c.expect))if(k!=="stances")actual[k]=got.state[k];assert.deepEqual(actual,c.expect);
    assert.equal(q.encodeTranscript(got.normalized),c.transcript);
    if(Object.keys(stances).length)for(const p of [q.projectPrevious,q.projectQuantity,q.projectLegacy])assert.throws(()=>p(c.transcript));
    else {assert.equal(q.projectPrevious(c.transcript),c.transcript.replace(q.PROFILE,p3.PROFILE));assert.ok(!Object.hasOwn(got.state,"stance_target_states"));}
    n++;
  });assert.deepEqual([n,bad],[14,34]);
});
test("47 ordinary previous event cases and one explicit historical version transition",()=>{
  const F=JSON.parse(readFileSync(new URL("../discourse-03/event-vectors.json",import.meta.url)));let n=0,bad=0,transition=0;
  for(const c of F.cases){const old=c.transcript;
    if(old.startsWith("(hello "+q.PROFILE+" ")){assert.equal(c.name,"unknown_header_version");assert.equal(c.valid,false);assert.throws(()=>p3.decodeAndInspect(old));const projected=old.replace(q.PROFILE,p3.PROFILE);assert.equal(q.projectPrevious(old),projected);const x=p3.decodeAndInspect(projected);assert.deepEqual(q.decodeAndInspect(old),{normalized:{...x.normalized,profile:q.PROFILE},state:{...x.state,profile:q.PROFILE}});transition++;continue;}
    const raw=old.replace(p3.PROFILE,q.PROFILE);
    if(!c.valid){assert.throws(()=>q.decodeAndInspect(raw));bad++;continue;}
    const expected=p3.decodeAndInspect(old),got=q.decodeAndInspect(raw);
    assert.deepEqual(got,{normalized:{...expected.normalized,profile:q.PROFILE},state:{...expected.state,profile:q.PROFILE}});assert.equal(q.encodeTranscript(got.normalized),raw);assert.equal(q.projectPrevious(raw),old);assert.throws(()=>q.projectQuantity(raw));assert.ok(!Object.hasOwn(got.state,"stance_target_states"));n++;
  }assert.deepEqual([n,bad,transition],[12,35,1]);
});
test("44 previous quantity and 63 legacy vectors exact chaining",()=>{
  for(const [name,p,project,expected] of [["discourse-02/quantity-vectors.json",p2,q.projectQuantity,[14,30]],["discourse-01/discourse-vectors.json",p1,q.projectLegacy,[19,44]]]){
    let n=0,bad=0;const f=JSON.parse(readFileSync(new URL("../"+name,import.meta.url)));
    for(const c of f.cases){const old=c.transcript,raw=old.replace(p.PROFILE,q.PROFILE);
      if(!(c.reference_valid??c.valid)){assert.throws(()=>q.decodeAndInspect(raw));bad++;continue;}
      const oldResult=p.decodeAndInspect(old),got=q.decodeAndInspect(raw);
      assert.deepEqual(got,{normalized:{...oldResult.normalized,profile:q.PROFILE},state:{...oldResult.state,profile:q.PROFILE}});
      assert.equal(q.encodeTranscript(got.normalized),raw);assert.equal(project(raw),old);n++;
    }assert.deepEqual([n,bad],expected);
  }
});
test("historical exact targets, stance does not infer a fact, polarity, conflict, authority or successor",()=>{
  const w=W(C,T("t1","c1","endorse"),C2,B,T("t2","c1","reject"),T("t3","c2"),"(withdraw w1 b Author c2 (evidence e1))");
  const {normalized,state}=q.decodeAndInspect(w);assert.deepEqual(state.stance_target_states,{t1:"superseded",t2:"superseded",t3:"withdrawn"});assert.deepEqual(state.claim_states,{c1:"superseded",c2:"withdrawn"});
  assert.deepEqual(state.successors,{c1:"c2"});assert.deepEqual(state.conflict_states,{});assert.equal(state.authorization_established,false);
  assert.deepEqual(normalized.records.filter(r=>r.type==="stance").map(r=>[r.id,r.target_claim,r.stance]),[["t1","c1","endorse"],["t2","c1","reject"],["t3","c2","withhold"]]);
});
test("inherited views unaffected including quantity exact rational, observation and explicit dependencies",()=>{
  const base=W(C,C2,"(conflict f1 a c1 c2)","(open q1 a s1 (fact calibrated sensor) unknown_evidence)","(answer a1 b q1 c1)","(depend d1 a s1 next affirm c1)","(claim c3 b Author reported s1 certain (quantity difference sample (rational 999999999999999998 999999999999999999) g (uncertainty containing-range (rational 999999999999999998 999999999999999999) (rational 1 1))) (evidence e1))","(claim c4 b Author reported s1 certain (observation Lab s1 (event calibrated sensor s1) deny) (evidence e1))");
  const old=q.inspectTranscript(base),{stance_target_states,...rest}=q.inspectTranscript(base+"\n"+T("t1","c1","reject")+"\n"+T("t2","c4","endorse")+"\n"+T("t3","c3","withhold"));
  assert.deepEqual(stance_target_states,{t1:"active",t2:"active",t3:"active"});assert.deepEqual(rest,{...old,record_count:old.record_count+3});assert.ok(!Object.hasOwn(old,"stance_target_states"));
});
test("typed prior scope, exact target/evidence references, malformed normalized records and no direct use as claim",()=>{
  const w=W(C,T());
  for(const extra of ["(source t1 b https://example.org/other)","(claim c2 b Author reported s1 certain (fact calibrated sensor affirm) (evidence t1))","(correct r1 b Author c1 t1 (evidence e1))","(withdraw w1 a Reviewer t1 (evidence e1))","(conflict f1 a c1 t1)","(depend d1 a s1 next affirm t1)","(open q1 a s1 (fact calibrated sensor) unknown_evidence)\n(answer a1 b q1 t1)",T("t2","t1"),T("t2","e1"),T("t2","missing")])assert.throws(()=>q.decodeAndInspect(w+"\n"+extra));
  for(const raw of [W(T(),C),W(C,T().replace("s1 certain","e1 certain")),W(C,"(scope s2 b sample B)",T().replace("s1 certain","s2 certain")),W(C,T().replace("(evidence e1)","(evidence e1 e1)")),W(C,T().replace("t1 a Reviewer","t1 outsider Reviewer"))])assert.throws(()=>q.decodeAndInspect(raw));
  for(const edit of [r=>r.target_claim="e1",r=>r.stance="deny",r=>r.actor=42,r=>r.authorized=true,r=>r.mode="approve",r=>r.evidence=["e1","e1"]]){
    const d=q.decodeTranscript(w);edit(d.records.at(-1));assert.throws(()=>q.encodeTranscript(d));
  }
});
test("200 deterministic postfreeze differential historical interleavings and invalid references",()=>{
  const rows=[];let seed=0x144;const next=()=>{seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return seed>>>0;};
  for(let i=0;i<100;i++){
    const stance=["endorse","reject","withhold"][next()%3],mode=["observed","reported","alleged"][next()%3],cert=["certain","uncertain"][next()%2],actor=["Inspector","Other","Reviewer"][next()%3];
    const t=T("t1","c1",stance,mode,cert,actor),last=T("t2",next()%2?"c2":"c1","withhold"),w=next()%2?W(C,t,C2,B,last):W(C,C2,B,t,last);
    rows.push(w,next()%2?w.replace("t1 a "+actor,"t1 outsider "+actor):w.replace("t1 a "+actor+" "+mode+" s1 "+cert+" c1","t1 a "+actor+" "+mode+" s1 "+cert+" e1"));
  }
  const py=spawnSync("python",["-c",`import json,sys;import stance_discourse as q
out=[]
for x in json.load(sys.stdin):
 try:out.append({"normalized":q.decode_transcript(x),"state":q.inspect_transcript(x)})
 except ValueError:out.append(None)
print(json.dumps(out))`],{cwd:dir,input:JSON.stringify(rows),encoding:"utf8",maxBuffer:6*1024*1024});
  assert.equal(py.status,0,py.stderr);const expected=JSON.parse(py.stdout);let n=0,bad=0;
  rows.forEach((x,i)=>{if(expected[i]===null){assert.throws(()=>q.decodeAndInspect(x));bad++;}else{assert.deepEqual(q.decodeAndInspect(x),expected[i]);assert.equal(q.encodeTranscript(expected[i].normalized),x);n++;}});assert.deepEqual([n,bad],[100,100]);
});
test("CLI exact bytes, strict UTF8 and duplicate/unsafe projection",()=>{
  const w=W(C,T()),run=(cmd,input)=>spawnSync(process.execPath,[cli,cmd],{input,maxBuffer:1024*1024});let r=run("both",w+"\n");assert.equal(r.status,0);const d=JSON.parse(r.stdout);assert.deepEqual(d,q.decodeAndInspect(w));r=run("encode",JSON.stringify(d.normalized));assert.equal(r.status,0);assert.equal(r.stdout.toString(),w+"\n");
  for(const [cmd,p] of [["project03",p3],["project02",p2],["project01",p1]]){r=run(cmd,W(C));assert.equal(r.status,0);assert.equal(r.stdout.toString(),W(C).replace(q.PROFILE,p.PROFILE)+"\n");}
  for(const [cmd,b] of [["project03",w],["project02",w],["project01",w],["decode",Buffer.from([0xff])],["decode",w+"\n\n"],["decode",Buffer.alloc(129*16385+2,65)],["encode",'{"profile":"x","profile":"y"}'],["encode",'{"profile":"\\ud800"}']]){
    r=run(cmd,b);assert.equal(r.status,2);assert.equal(r.stdout.length,0);assert.equal(r.stderr.toString(),"Invalid or incompatible stance discourse\n");
  }
});
