import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import {spawnSync} from 'node:child_process';
import * as p from './parallel_append.mjs';
const here=path.dirname(fileURLToPath(import.meta.url));
const read=n=>fs.readFileSync(path.join(here,n));
const sha=x=>createHash('sha256').update(x).digest('hex');
const cases=JSON.parse(read('branch-author-cases.json'));
const reference=JSON.parse(read('branch-js-reference.json'));
function materialize(x){
 if(Array.isArray(x))return x.map(materialize);
 if(x!==null&&typeof x==='object'){
  const keys=Object.keys(x);
  if(keys.length===2&&keys.includes('repeat')&&keys.includes('count'))return x.repeat.repeat(x.count);
  if(keys.length===1&&keys[0]==='canonical_json')return JSON.stringify(materialize(x.canonical_json));
  return Object.fromEntries(Object.entries(x).map(([k,v])=>[k,materialize(v)]));
 }return x;
}
function runCase(c){
 const a=materialize(c.args),old=structuredClone(a);let result;
 try{result={value:c.operation==='prepare'?p.prepare(a.prior,a.branch_id,a.speaker,a.append):p.merge(a.prior,a.packets)};}
 catch(e){assert.ok(e instanceof p.BranchError);assert.equal(e.message,e.code);result={error:e.code};}
 assert.deepEqual(a,old);return result;
}
test('72 original independent cases and 3 Python precedence controls exactly',()=>{
 for(const [name,digest]of [['branch-author-cases.json','7edd2e84e5cc212f92a669d7ae74ca8907e64b88719eab58c23718c4966e8734'],['branch-js-reference.json','5339ef5e607572b47d814c3c0e8e07b5a4431f42be23076be9967a65b9263ad4'],['parallel_append.py',reference.python_source_sha256],['parallel_cli.py',reference.python_cli_sha256]])assert.equal(sha(read(name)),digest);
 assert.equal(reference.author_cases_sha256,sha(read('branch-author-cases.json')));
 assert.equal(cases.length,72);assert.equal(reference.cases.length,72);let good=0,bad=0;
 for(let i=0;i<cases.length;i++){
  const c=cases[i],r=reference.cases[i];assert.equal(c.name,r.name);const result=runCase(c);assert.deepEqual(result,r.python_result,c.name);
  if(c.expected.error){assert.equal(result.error,c.expected.error,c.name);bad++;}else{assert.deepEqual(result.value,c.operation==='prepare'?c.expected.packet:c.expected,c.name);good++;if(c.operation==='prepare')assert.equal(sha(result.value),c.expected.packet_sha256);}
 }assert.deepEqual([good,bad],[14,58]);
 for(const c of reference.extra_cases)assert.deepEqual(runCase(c),c.python_result,c.name);
});
test('joint invalid packets independently valid, never reordered',()=>{
 for(const c of cases.filter(x=>x.expected.error==='COMBINED_INVALID')){
  const a=materialize(c.args);for(const w of a.packets){const x=JSON.parse(w);assert.equal(p.prepare(a.prior,x[2],x[3],x[4]),w);}
  assert.throws(()=>p.merge(a.prior,a.packets),e=>e.code==='COMBINED_INVALID');
 }
});
test('additional JS type/scalar boundaries and exact caller order',()=>{
 const a=cases[0].args,prior=a.prior,packet=p.prepare(prior,a.branch_id,a.speaker,a.append);
 for(const [fn,code]of [[()=>p.prepare(Buffer.from(prior),a.branch_id,a.speaker,a.append),'BAD_PRIOR'],[()=>p.prepare(prior,a.branch_id,a.speaker,new String(a.append)),'BAD_PACKET'],[()=>p.prepare(prior,'a\n',a.speaker,a.append),'BAD_PACKET'],[()=>p.merge(prior,[Buffer.from(packet)]),'BAD_PACKET'],[()=>p.merge(prior,new Array(1)),'BAD_PACKET'],[()=>p.merge(prior,[packet+'\n']),'BAD_PACKET'],[()=>p.prepare(prior,a.branch_id,a.speaker,'\ud800'),'BAD_PACKET']])assert.throws(fn,e=>e.code===code);
 // Distinct valid scopes supplied in different caller orders; no sort or inferred conflict.
 for(let k=1;k<=30;k++){
  const appends=[`(scope z${k} a group group-A${k})`,`(scope y${k} b group group-B${k})`];const packets=[p.prepare(prior,'A','a',appends[0]),p.prepare(prior,'B','b',appends[1])];if(k%2){packets.reverse();appends.reverse();}
  const result=p.merge(prior,packets);assert.equal(result.merged_wire,prior+'\n'+appends.join('\n'));assert.equal(result.merged_sha256,sha(result.merged_wire));assert.deepEqual(result.branches.map(x=>x.packet_sha256),packets.map(sha));assert.equal(result.authorization_established,false);
 }
});
test('CLI byte-exact, prior and packet order precedence, fixed refusals',()=>{
 const script=path.join(here,'parallel_append.mjs');const c=cases.find(x=>x.operation==='merge'&&!x.expected.error&&x.args.packets.length===2);const {prior,packets}=c.args;const root=fs.mkdtempSync(path.join(os.tmpdir(),'branch-node-'));
 function run(args,input=Buffer.alloc(0)){return spawnSync(process.execPath,[script,...args],{input,maxBuffer:16000000});}
 function reject(r,code){assert.equal(r.status,2);assert.equal(r.stdout.length,0);assert.equal(r.stderr.toString(),code+'\n');}
 try{
  const base=path.join(root,'prior.sx');fs.writeFileSync(base,prior+'\n');const paths=[];
  for(let i=0;i<packets.length;i++){
   const x=JSON.parse(packets[i]),r=run(['prepare','--prior-file',base,'--branch-id',x[2],'--speaker',x[3]],Buffer.from(x[4]+'\n'));assert.equal(r.status,0);assert.equal(r.stdout.toString(),packets[i]+'\n');assert.equal(r.stderr.length,0);const f=path.join(root,`b${i}.json`);fs.writeFileSync(f,r.stdout);paths.push('--packet-file',f);
  }
  const args=['merge','--prior-file',base,...paths],r=run(args);assert.equal(r.status,0);assert.deepEqual(JSON.parse(r.stdout),c.expected);assert.equal(r.stderr.length,0);
  const a=path.join(root,'b0.json'),b=path.join(root,'b1.json');for(const [data,code]of [[Buffer.from([255]),'BAD_PACKET'],[Buffer.alloc(p.MAX_PACKET_BYTES+2,120),'LIMIT'],[Buffer.from(packets[0]+'\n\n'),'BAD_PACKET'],[Buffer.from(packets[0]+' '),'BAD_PACKET']]){fs.writeFileSync(a,data);reject(run(args),code);}
  const x=JSON.parse(packets[0]);x[1]='0'.repeat(64);fs.writeFileSync(a,JSON.stringify(x));fs.unlinkSync(b);reject(run(args),'PRIOR_MISMATCH');
  fs.unlinkSync(a);fs.writeFileSync(base,prior+'\n\n');reject(run(args),'BAD_PRIOR');fs.writeFileSync(base,Buffer.from([0xff]));reject(run(args),'BAD_PACKET');
  fs.writeFileSync(base,Buffer.concat([Buffer.from([0xef,0xbb,0xbf]),Buffer.from(prior)]));reject(run(args),'BAD_PRIOR');
 }finally{fs.rmSync(root,{recursive:true,force:true});}
});
