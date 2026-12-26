import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {spawnSync} from "node:child_process";
import {fileURLToPath} from "node:url";
import * as q from "./causal_decoder.mjs";
import * as p4 from "../discourse-04/stance_decoder.mjs";
import * as p3 from "../discourse-03/event_decoder.mjs";
import * as p2 from "../discourse-02/quantity_decoder.mjs";
import * as p1 from "../discourse-01/discourse_decoder.mjs";
const dir=fileURLToPath(new URL(".",import.meta.url)),cli=fileURLToPath(new URL("./causal_decoder.mjs",import.meta.url));
const rawFixture=readFileSync(new URL("./causal-vectors.json",import.meta.url)),refFixture=readFileSync(new URL("./causal-js-reference.json",import.meta.url));
const F=JSON.parse(rawFixture),R=JSON.parse(refFixture),hash=b=>createHash("sha256").update(b).digest("hex");
const H="(hello NOEMA-DISCOURSE/0.5 demo a b)",S="(scope s1 b sample sample-A)",S2="(scope s2 b occurrence run-A)",S3="(scope s3 b occurrence run-B)",E="(source e1 b https://example.org/report)";
const A="(claim c1 b Author reported s1 certain (occurrence (event raised input s2) affirm) (evidence e1))";
const B="(claim c2 b Author reported s1 uncertain (occurrence (event changed output s3) affirm) (evidence e1))";
const D="(claim c3 a Reporter alleged s1 certain (causal c1 c2 deny) (evidence e1))";
const Q="(open q1 a s1 (causal c1 c2) unknown_evidence)";
const W=(...r)=>[H,S,S2,S3,E,...r].join("\n");
test("48 frozen originals and full Python states and roundtrips",()=>{
  assert.equal(hash(rawFixture),"282616e13c8e5405e476f8dc491e0ec2606643d42651e0861187ad25520fdef8");
  assert.equal(hash(refFixture),"5b1b2ef8c67890dae8b6e51c763f74d3aa16338fbaf5834dfc431fa0a5fd41c8");
  let n=0,bad=0;
  F.cases.forEach((c,i)=>{
    const r=R.cases[i];assert.equal(c.name,r.name);assert.equal(c.valid,r.valid);
    if(!c.valid){assert.throws(()=>q.decodeAndInspect(c.transcript),undefined,c.name);bad++;return;}
    const got=q.decodeAndInspect(c.transcript);assert.deepEqual(got,{normalized:r.normalized,state:r.state},c.name);
    const causal=Object.fromEntries(got.normalized.records.filter(r=>r.statement?.kind==="causal"||r.query?.kind==="causal").map(r=>[r.id,r.statement??r.query]));
    const actual={causal};for(const k of Object.keys(c.expect))if(k!=="causal")actual[k]=got.state[k];assert.deepEqual(actual,c.expect);
    assert.equal(q.encodeTranscript(got.normalized),c.transcript);
    for(const p of [q.projectPrevious,q.projectEvent,q.projectQuantity,q.projectLegacy])assert.throws(()=>p(c.transcript));
    n++;
  });assert.deepEqual([n,bad],[14,34]);
});
test("48 prior stance cases exact normalized, state and projection",()=>{
  const F=JSON.parse(readFileSync(new URL("../discourse-04/stance-vectors.json",import.meta.url)));let n=0,bad=0;
  for(const c of F.cases){const old=c.transcript,raw=old.replace(p4.PROFILE,q.PROFILE);
    if(!c.valid){assert.throws(()=>q.decodeAndInspect(raw));bad++;continue;}
    const expected=p4.decodeAndInspect(old),got=q.decodeAndInspect(raw);
    assert.deepEqual(got,{normalized:{...expected.normalized,profile:q.PROFILE},state:{...expected.state,profile:q.PROFILE}});assert.equal(q.encodeTranscript(got.normalized),raw);assert.equal(q.projectPrevious(raw),old);assert.ok(!Object.hasOwn(got.state,"causal_endpoint_states"));n++;
  }assert.deepEqual([n,bad],[14,34]);
});
test("47 ordinary previous event cases and explicit historical version transition",()=>{
  const F=JSON.parse(readFileSync(new URL("../discourse-03/event-vectors.json",import.meta.url)));let n=0,bad=0,transition=0;
  for(const c of F.cases){const old=c.transcript;
    if(old.startsWith("(hello "+p4.PROFILE+" ")){assert.equal(c.name,"unknown_header_version");assert.equal(c.valid,false);assert.throws(()=>p3.decodeAndInspect(old));assert.throws(()=>q.decodeAndInspect(old));const raw=old.replace(p4.PROFILE,q.PROFILE);assert.equal(q.projectPrevious(raw),old);assert.equal(q.projectEvent(raw),old.replace(p4.PROFILE,p3.PROFILE));transition++;continue;}
    const raw=old.replace(p3.PROFILE,q.PROFILE);
    if(!c.valid){assert.throws(()=>q.decodeAndInspect(raw));bad++;continue;}
    const expected=p3.decodeAndInspect(old),got=q.decodeAndInspect(raw);
    assert.deepEqual(got,{normalized:{...expected.normalized,profile:q.PROFILE},state:{...expected.state,profile:q.PROFILE}});assert.equal(q.encodeTranscript(got.normalized),raw);assert.equal(q.projectEvent(raw),old);assert.ok(!Object.hasOwn(got.state,"causal_endpoint_states"));n++;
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
test("historical exact endpoints and relation lifecycle versus explicit query/dependency",()=>{
  const replacement=A.replace("claim c1","claim c4").replace("affirm","deny"),newClaim=D.replace("claim c3","claim c5").replace("deny","affirm");
  const w=W(A,B,D,Q,"(answer a1 b q1 c3)","(depend d1 a s1 report resolved q1)",replacement,"(correct r1 a Author c1 c4 (evidence e1))","(withdraw w1 b Author c2 (evidence e1))");
  let s=q.inspectTranscript(w);assert.deepEqual(s.causal_endpoint_states,{c3:{cause:"superseded",effect:"withdrawn"},q1:{cause:"superseded",effect:"withdrawn"}});assert.deepEqual(s.open_states,{q1:"resolved"});assert.deepEqual(s.dependency_states,{d1:"met"});
  const stale=w+"\n"+newClaim+"\n(correct r2 a Reporter c3 c5 (evidence e1))";
  s=q.inspectTranscript(stale);assert.deepEqual(s.open_states,{q1:"stale"});assert.deepEqual(s.dependency_states,{d1:"unknown"});
  s=q.inspectTranscript(stale+"\n(answer a2 b q1 c5)\n(stance t1 a Reviewer reported s1 certain c3 withhold (evidence e1))");assert.deepEqual(s.open_states,{q1:"resolved"});assert.deepEqual(s.stance_target_states,{t1:"superseded"});assert.equal(s.authorization_established,false);
});
test("no inferred closure or event denial; mixed exact rational and observation semantics",()=>{
  const third=B.replace("claim c2","claim c4").replace("changed output","cooled sample"),second=D.replace("claim c3","claim c5").replace("causal c1 c2","causal c2 c4").replace("deny","affirm");
  const w=W(A,B,third,D.replace("deny","affirm"),second,"(open q1 a s1 (causal c1 c4) unknown_evidence)","(claim c6 a Author reported s1 certain (quantity difference sample (rational 999999999999999998 999999999999999999) g (uncertainty containing-range (rational 999999999999999998 999999999999999999) (rational 1 1))) (evidence e1))","(claim c7 a Author reported s1 certain (observation Lab s1 (event changed output s3) deny) (evidence e1))");
  const {normalized,state}=q.decodeAndInspect(w);assert.deepEqual(state.open_states,{q1:"unresolved"});assert.deepEqual(state.conflict_states,{});assert.equal(state.authorization_established,false);assert.equal(normalized.records.find(r=>r.id==="c2").statement.polarity,"affirm");assert.equal(q.encodeTranscript(normalized),w);
});
test("wrong exact typed endpoints, refs, normalized fields and direct dependency",()=>{
  for(const w of [W(A,D,B),W(A,B,D.replace("causal c1 c2","causal c1 c1")),W(A,B,D.replace("causal c1 c2","causal e1 c2")),W(A,B,D.replace("alleged s1","alleged s2")),W(A,B.replace("affirm","deny"),D),W(A,B.replace("(occurrence (event changed output s3) affirm)","(observation Lab s1 (event changed output s3) affirm)"),D),W(A,B,D,D.replace("claim c3","claim c4").replace("causal c1 c2","causal c3 c2")),W(A,B,D,Q.replace("causal c1 c2","causal c2 c1"),"(answer a1 b q1 c3)"),W(A,B,D,"(depend d1 a s1 report affirm c3)")])assert.throws(()=>q.decodeAndInspect(w));
  for(const edit of [s=>s.cause_claim="c2",s=>s.cause_claim="e1",s=>s.effect_claim="missing",s=>s.polarity=true,s=>s.probability=.5,s=>s.kind="cause"]){const d=q.decodeTranscript(W(A,B,D));edit(d.records.at(-1).statement);assert.throws(()=>q.encodeTranscript(d));}
});
test("200 deterministic postfreeze differential historical and invalid causal refs",()=>{
  const rows=[];let seed=0x505;const next=()=>{seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return seed>>>0;};
  for(let i=0;i<100;i++){
    const mode=["observed","reported","alleged"][next()%3],cert=["certain","uncertain"][next()%2],pol=["affirm","deny"][next()%2];
    const d=D.replace("alleged",mode).replace("certain",cert).replace("deny",pol),replacement=A.replace("claim c1","claim c4").replace("affirm","deny"),correct="(correct r1 a Author c1 c4 (evidence e1))";
    const w=next()%2?W(A,B,d,replacement,correct,Q):W(A,B,replacement,correct,d,Q);
    rows.push(w,next()%2?w.replace(/\(causal c1 c2 (affirm|deny)\)/,"(causal e1 c2 $1)"):w.replace(/\(causal c1 c2 (affirm|deny)\)/,"(causal c4 c2 $1)"));
  }
  const py=spawnSync("python",["-c",`import json,sys;import causal_discourse as q
out=[]
for x in json.load(sys.stdin):
 try:out.append({"normalized":q.decode_transcript(x),"state":q.inspect_transcript(x)})
 except ValueError:out.append(None)
print(json.dumps(out))`],{cwd:dir,input:JSON.stringify(rows),encoding:"utf8",maxBuffer:6*1024*1024});
  assert.equal(py.status,0,py.stderr);const expected=JSON.parse(py.stdout);let n=0,bad=0;
  rows.forEach((x,i)=>{if(expected[i]===null){assert.throws(()=>q.decodeAndInspect(x));bad++;}else{assert.deepEqual(q.decodeAndInspect(x),expected[i]);assert.equal(q.encodeTranscript(expected[i].normalized),x);n++;}});assert.deepEqual([n,bad],[100,100]);
});
test("CLI strict UTF8, exact bytes and legacy projections",()=>{
  const w=W(A,B,D),run=(cmd,input)=>spawnSync(process.execPath,[cli,cmd],{input,maxBuffer:1024*1024});let r=run("both",w+"\n");assert.equal(r.status,0);const d=JSON.parse(r.stdout);assert.deepEqual(d,q.decodeAndInspect(w));r=run("encode",JSON.stringify(d.normalized));assert.equal(r.status,0);assert.equal(r.stdout.toString(),w+"\n");
  for(const [cmd,p] of [["project04",p4],["project03",p3],["project02",p2],["project01",p1]]){r=run(cmd,W());assert.equal(r.status,0);assert.equal(r.stdout.toString(),W().replace(q.PROFILE,p.PROFILE)+"\n");}
  for(const [cmd,b] of [["project04",w],["project03",w],["project02",w],["project01",w],["decode",Buffer.from([0xff])],["decode",w+"\n\n"],["decode",Buffer.alloc(129*16385+2,65)],["encode",'{"profile":"x","profile":"y"}'],["encode",'{"profile":"\\ud800"}']]){
    r=run(cmd,b);assert.equal(r.status,2);assert.equal(r.stdout.length,0);assert.equal(r.stderr.toString(),"Invalid or incompatible causal discourse\n");
  }
});
