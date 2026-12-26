// Internal local-acceptance fixture peer, not a general external message endpoint.
import fs from 'node:fs';
import * as p1 from '../experiments/discourse-01/discourse_decoder.mjs';
import * as p2 from '../experiments/discourse-02/quantity_decoder.mjs';
import * as p3 from '../experiments/discourse-03/event_decoder.mjs';
import * as p4 from '../experiments/discourse-04/stance_decoder.mjs';
import * as p5 from '../experiments/discourse-05/causal_decoder.mjs';
import * as parallel from '../experiments/parallel-append-01/parallel_append.mjs';
const versions=[p1,p2,p3,p4,p5];
function requireLocal(ok){if(!ok)throw new Error('incompatible local fixture request');}
function boundedInput(){
  const chunks=[];let total=0;const b=Buffer.alloc(8192);
  while(true){const count=fs.readSync(0,b,0,b.length,null);if(!count)break;total+=count;requireLocal(total<=2*1024*1024);chunks.push(Buffer.from(b.subarray(0,count)));}
  return JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(Buffer.concat(chunks)));
}
function rejected(fn){try{fn();return false;}catch{return true;}}
function branchFlow(s){
  const packets=s.branches.map(x=>parallel.prepare(s.prior,x.id,x.speaker,x.append));
  const merged=parallel.merge(s.prior,packets);
  const reverse=parallel.merge(s.prior,[...packets].reverse());
  let duplicateCode=null;
  try{parallel.merge(s.prior,[packets[0],packets[0]]);}catch(e){duplicateCode=e.code??null;}
  return {packets,merged,reverse,duplicateCode};
}
try{
  const req=boundedInput();requireLocal(req.profiles.length===5);
  const native=req.profiles.map((x,i)=>{
    const codec=versions[i];requireLocal(x.profile===codec.PROFILE);
    const {normalized,state}=codec.decodeAndInspect(x.wire);
    if(i===0)return {normalized,state,encoded:null,legacy:null,richLegacyRejected:null};
    return {normalized,state,encoded:codec.encodeTranscript(normalized),legacy:codec.projectLegacy(x.legacyUpgraded),richLegacyRejected:rejected(()=>codec.projectLegacy(x.wire))};
  });
  const result={native,futureRejected:rejected(()=>p1.decodeTranscript(req.profiles[1].legacyUpgraded)),report:branchFlow(req.report),guard:branchFlow(req.guard)};
  process.stdout.write(JSON.stringify(result)+'\n');
}catch{process.stderr.write('Local acceptance Node peer failed\n');process.exitCode=2;}
