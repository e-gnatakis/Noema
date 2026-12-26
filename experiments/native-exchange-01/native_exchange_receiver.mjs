/** Independent native profile dispatcher and recipient acceptance (no source replay). */
import fs from 'node:fs';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
import {parseStrict,canonical} from '../discourse-01/receipt_consumer.mjs';
import * as p1 from '../discourse-01/discourse_decoder.mjs';
import * as p2 from '../discourse-02/quantity_decoder.mjs';
import * as p3 from '../discourse-03/event_decoder.mjs';
import * as p4 from '../discourse-04/stance_decoder.mjs';
import * as p5 from '../discourse-05/causal_decoder.mjs';
const MAX_TRANSCRIPT=129*16385,MAX_CAPABILITIES=4096;
const codecs=new Map([p1,p2,p3,p4,p5].map(x=>[x.PROFILE,x]));
const CAPS='NOEMA-NATIVE-CAPABILITIES/0.1';
export class ExchangeError extends Error{constructor(code){super(code);this.code=code;}}
function require(ok,code){if(!ok)throw new ExchangeError(code);}
function scalar(s,code){
 require(typeof s==='string',code);
 for(let i=0;i<s.length;i++){
  const c=s.charCodeAt(i);
  if(c>=0xd800&&c<=0xdbff){require(i+1<s.length&&s.charCodeAt(i+1)>=0xdc00&&s.charCodeAt(i+1)<=0xdfff,code);i++;}
  else require(c<0xdc00||c>0xdfff,code);
 }
}
const digest=b=>createHash('sha256').update(b).digest('hex');
const chash=x=>digest(Buffer.from(canonical(x),'ascii'));
function nativeWire(raw){
 require(typeof raw==='string'&&raw.length>0&&raw.length<=MAX_TRANSCRIPT,'BAD_NATIVE');
 scalar(raw,'BAD_NATIVE');const data=Buffer.from(raw,'utf8');require(data.length<=MAX_TRANSCRIPT,'BAD_NATIVE');
 const m=/^\(hello ([A-Za-z0-9._\/-]+) /.exec(raw);require(m!==null,'BAD_NATIVE');require(codecs.has(m[1]),'UNKNOWN_PROFILE');return [data,m[1]];
}
export function inspectNative(raw){
 const [data,profile]=nativeWire(raw);
 try{
  const {normalized,state}=codecs.get(profile).decodeAndInspect(raw);
  require(normalized.profile===profile&&state.profile===profile&&state.authorization_established===false,'BAD_NATIVE');
  return {profile:'NOEMA-NATIVE-INSPECTION/0.1',native_profile:profile,wire_sha256:digest(data),normalized_sha256:chash(normalized),state_sha256:chash(state),normalized,state,authorization_established:false};
 }catch{throw new ExchangeError('BAD_NATIVE');}
}
function caps(raw){
 require(Buffer.isBuffer(raw)&&raw.length>0&&raw.length<=MAX_CAPABILITIES,'BAD_CAPABILITIES');
 try{
  const text=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(raw);
  require(!text.startsWith('\ufeff'),'BAD_CAPABILITIES');const x=parseStrict(text);
  require(x!==null&&typeof x==='object'&&!Array.isArray(x)&&Object.keys(x).length===3&&['profile','recipient_id','supported_profiles'].every(k=>Object.hasOwn(x,k)),'BAD_CAPABILITIES');
  require(x.profile===CAPS&&typeof x.recipient_id==='string'&&/^[A-Za-z][A-Za-z0-9_-]{0,63}$/.exec(x.recipient_id)?.[0]===x.recipient_id,'BAD_CAPABILITIES');
  const v=x.supported_profiles;require(Array.isArray(v)&&v.length>=1&&v.length<=5&&v.every(k=>typeof k==='string'&&codecs.has(k))&&new Set(v).size===v.length,'BAD_CAPABILITIES');
  return [x,digest(raw)];
 }catch{throw new ExchangeError('BAD_CAPABILITIES');}
}
export function acceptNative(raw,capabilitiesBytes){
 const checked=inspectNative(raw);const [c,pin]=caps(capabilitiesBytes);require(c.supported_profiles.includes(checked.native_profile),'TARGET_NOT_DECLARED');
 return {...checked,profile:'NOEMA-NATIVE-ACCEPT/0.1',recipient_id:c.recipient_id,capabilities_sha256:pin};
}
function readBounded(fd,max,code){
 const chunks=[];let total=0;const b=Buffer.alloc(8192);
 while(true){let n;try{n=fs.readSync(fd,b,0,b.length,null);}catch{throw new ExchangeError(code);}if(!n)break;total+=n;require(total<=max,code);chunks.push(Buffer.from(b.subarray(0,n)));}
 return Buffer.concat(chunks);
}
function nativeInput(){
 let bytes=readBounded(0,MAX_TRANSCRIPT+1,'BAD_NATIVE');
 if(bytes.at(-1)===10)bytes=bytes.subarray(0,-1);
 require(bytes.length<=MAX_TRANSCRIPT,'BAD_NATIVE');
 try{return new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(bytes);}catch{throw new ExchangeError('BAD_NATIVE');}
}
function capFile(path){
 let fd;
 try{fd=fs.openSync(path,'r');return readBounded(fd,MAX_CAPABILITIES,'BAD_CAPABILITIES');}
 catch{throw new ExchangeError('BAD_CAPABILITIES');}
 finally{if(fd!==undefined)fs.closeSync(fd);}
}
function main(){
 try{
  const args=process.argv.slice(2);require(args[0]==='inspect'||args[0]==='accept','BAD_NATIVE');
  const raw=nativeInput(),checked=inspectNative(raw);let result;
  if(args[0]==='inspect'){require(args.length===1,'BAD_CAPABILITIES');result=checked;}
  else{
   require(args.length===3&&args[1]==='--capabilities-file','BAD_CAPABILITIES');
   result=acceptNative(raw,capFile(args[2]));
  }
  process.stdout.write(canonical(result)+'\n');
 }catch(e){process.stderr.write((e instanceof ExchangeError?e.code:'BAD_NATIVE')+'\n');process.exitCode=2;}
}
if(process.argv[1]&&pathToFileURL(process.argv[1]).href===import.meta.url)main();
