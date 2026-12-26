/** Independent Node branch composition over existing native discourse decoders. */
import {createHash} from 'node:crypto';
import {isDeepStrictEqual} from 'node:util';
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
import * as p4 from '../discourse-04/stance_decoder.mjs';
import * as p5 from '../discourse-05/causal_decoder.mjs';

export const PROFILE='NOEMA-PARALLEL-APPEND/0.1';
export const MAX_TRANSCRIPT=129*16385,MAX_BRANCHES=16;
export const MAX_PACKET_BYTES=2*MAX_TRANSCRIPT+1024;
export const MAX_BUNDLE_BYTES=2*MAX_TRANSCRIPT+MAX_BRANCHES*1024;
const supported=[p4,p5];
export class BranchError extends Error{
  constructor(code){super(code);this.code=code;this.name='BranchError';}
}
const reject=code=>{throw new BranchError(code);};
const assert=(ok,code)=>{if(!ok)reject(code);};
const fits=(value,re)=>typeof value==='string'&&re.exec(value)?.[0]===value;
const id=value=>fits(value,/^[A-Za-z][A-Za-z0-9_-]{0,63}$/u);
const digest=value=>fits(value,/^[0-9a-f]{64}$/u);
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');

// Buffer.from replaces lone surrogates, so reject them before measuring or hashing.
function utf8(value,limit,invalid,oversize){
  assert(typeof value==='string',invalid);assert(value.length<=limit,oversize);
  for(let i=0;i<value.length;i++){
    const c=value.charCodeAt(i);
    if(c>=0xd800&&c<=0xdbff){assert(i+1<value.length,invalid);const next=value.charCodeAt(++i);assert(next>=0xdc00&&next<=0xdfff,invalid);}
    else assert(c<0xdc00||c>0xdfff,invalid);
  }
  const bytes=Buffer.from(value,'utf8');assert(bytes.length<=limit,oversize);return bytes;
}
function native(codec,wire,code){
  try{return codec.decodeAndInspect(wire);}catch{reject(code);}
}
function priorContext(prior){
  const bytes=utf8(prior,MAX_TRANSCRIPT,'BAD_PRIOR','BAD_PRIOR');
  const line=prior.split('\n',1)[0];
  // Header is only used to select evaluator; full native decoder validates exact syntax.
  const codec=supported.find(x=>line.startsWith(`(hello ${x.PROFILE} `));
  assert(codec,'BAD_PRIOR');const {normalized}=native(codec,prior,'BAD_PRIOR');
  return {prior,bytes,codec,base:normalized,sha:hash(bytes)};
}
function appendTo(ctx,speaker,append){
  const bytes=utf8(append,MAX_TRANSCRIPT,'BAD_PACKET','LIMIT');assert(bytes.length>0,'BAD_PACKET');
  assert(ctx.bytes.length+1+bytes.length<=MAX_TRANSCRIPT,'LIMIT');
  const {normalized}=native(ctx.codec,ctx.prior+'\n'+append,'BRANCH_INVALID');
  const start=ctx.base.records.length,records=normalized.records.slice(start);
  assert(records.length>0&&isDeepStrictEqual(normalized.records.slice(0,start),ctx.base.records)&&records.every(r=>r.speaker===speaker),'BRANCH_INVALID');
  return {bytes,ids:records.map(r=>r.id)};
}
export function prepare(prior,branchId,speaker,append){
  const ctx=priorContext(prior);
  assert(id(branchId)&&id(speaker)&&ctx.base.participants.includes(speaker),'BAD_PACKET');
  appendTo(ctx,speaker,append);
  const wire=JSON.stringify([PROFILE,ctx.sha,branchId,speaker,append]);
  utf8(wire,MAX_PACKET_BYTES,'BAD_PACKET','LIMIT');return wire;
}
function unpack(raw){
  const bytes=utf8(raw,MAX_PACKET_BYTES,'BAD_PACKET','LIMIT');let x;
  try{x=JSON.parse(raw);}catch{reject('BAD_PACKET');}
  assert(Array.isArray(x)&&x.length===5&&x.every(y=>typeof y==='string'),'BAD_PACKET');
  const [profile,priorSha,branch,speaker,append]=x;
  assert(profile===PROFILE&&digest(priorSha)&&id(branch)&&id(speaker)&&append.length>0&&JSON.stringify(x)===raw,'BAD_PACKET');
  return {bytes,priorSha,branch,speaker,append};
}
function consume(ctx,ordered){
  const seenBranches=new Set(),seenIds=new Set(),receipts=[],appends=[];
  let envelopeBytes=0,combinedBytes=ctx.bytes.length;
  for(const raw of ordered){
    const packet=unpack(raw);
    assert(packet.priorSha===ctx.sha,'PRIOR_MISMATCH');
    assert(ctx.base.participants.includes(packet.speaker),'BAD_PACKET');
    assert(!seenBranches.has(packet.branch),'BRANCH_DUPLICATE');
    const branch=appendTo(ctx,packet.speaker,packet.append);
    assert(branch.ids.every(x=>!seenIds.has(x)),'BRANCH_DUPLICATE');
    envelopeBytes+=packet.bytes.length;combinedBytes+=branch.bytes.length+1;
    assert(envelopeBytes<=MAX_BUNDLE_BYTES&&combinedBytes<=MAX_TRANSCRIPT,'LIMIT');
    seenBranches.add(packet.branch);for(const x of branch.ids)seenIds.add(x);
    appends.push(packet.append);
    receipts.push({branch_id:packet.branch,speaker:packet.speaker,packet_sha256:hash(packet.bytes),append_sha256:hash(branch.bytes),record_ids:branch.ids});
  }
  const merged=ctx.prior+'\n'+appends.join('\n');
  const {normalized,state}=native(ctx.codec,merged,'COMBINED_INVALID');
  return {profile:PROFILE,prior_sha256:ctx.sha,branches:receipts,merged_wire:merged,merged_sha256:hash(Buffer.from(merged,'utf8')),normalized,state,authorization_established:false};
}
export function merge(prior,packets){
  const ctx=priorContext(prior);
  assert(Array.isArray(packets)&&packets.length>0,'BAD_PACKET');
  assert(packets.length<=MAX_BRANCHES,'LIMIT');
  return consume(ctx,packets);
}

// Local CLI only. Validate the prior before opening branch packet files, then consume lazily.
function readBounded(fd,limit,over){
  const buf=Buffer.alloc(limit+2);let n=0;
  while(n<buf.length){const got=fs.readSync(fd,buf,n,buf.length-n,null);if(got===0)break;n+=got;}
  if(n>0&&buf[n-1]===10)n--;
  assert(n<=limit,over);
  try{return new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(buf.subarray(0,n));}catch{reject('BAD_PACKET');}
}
function readFile(name,limit,over){
  let fd;try{fd=fs.openSync(name,'r');return readBounded(fd,limit,over);}catch(e){if(e instanceof BranchError)throw e;reject('BAD_PACKET');}finally{if(fd!==undefined)fs.closeSync(fd);}
}
function argumentsFor(argv){
  const [command,...args]=argv;assert(command==='prepare'||command==='merge','BAD_PACKET');
  const allowed=command==='prepare'?['--prior-file','--branch-id','--speaker']:['--prior-file','--packet-file'];
  const opts={};assert(args.length%2===0,'BAD_PACKET');
  for(let i=0;i<args.length;i+=2){const option=args[i],value=args[i+1];assert(allowed.includes(option)&&value.length>0,'BAD_PACKET');if(option==='--packet-file'){(opts[option]??=[]).push(value);}else{assert(!(option in opts),'BAD_PACKET');opts[option]=value;}}
  assert(allowed.every(k=>k in opts),'BAD_PACKET');return {command,opts};
}
function cli(argv){
  try{
    const {command,opts}=argumentsFor(argv),prior=readFile(opts['--prior-file'],MAX_TRANSCRIPT,'BAD_PRIOR'),ctx=priorContext(prior);let out;
    if(command==='prepare')out=prepare(prior,opts['--branch-id'],opts['--speaker'],readBounded(0,MAX_TRANSCRIPT,'LIMIT'));
    else{
      const files=opts['--packet-file'];assert(files.length<=MAX_BRANCHES,'LIMIT');
      function* ordered(){for(const f of files)yield readFile(f,MAX_PACKET_BYTES,'LIMIT');}
      out=JSON.stringify(consume(ctx,ordered()));
    }
    process.stdout.write(out+'\n');return 0;
  }catch(e){process.stderr.write((e instanceof BranchError?e.code:'BAD_PACKET')+'\n');return 2;}
}
if(process.argv[1]&&pathToFileURL(process.argv[1]).href===import.meta.url)process.exitCode=cli(process.argv.slice(2));
