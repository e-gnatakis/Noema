import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {spawnSync} from 'node:child_process';
import {canonical} from '../discourse-01/receipt_consumer.mjs';
import {inspectNative,acceptNative} from './native_exchange_receiver.mjs';
const F=JSON.parse(fs.readFileSync(new URL('./author-cases.json',import.meta.url),'utf8'));
function materialize(c){
 const b=F.base;let v={wire:b.wires[c.wire],capability:b.capabilities[c.capability],target:c.target};for(const e of c.edits){
  const n=e.input,x=v[n];
  if(e.op==='set'||e.op==='delete'){
    const obj=JSON.parse(x);let a=obj;for(const k of e.path.slice(0,-1))a=a[k];const k=e.path.at(-1);if(e.op==='set')a[k]=structuredClone(e.value);else delete a[k];v[n]=canonical(obj);
  }else if(e.op==='replace'){
    let result='',start=0;for(let i=0;i<e.count;i++){const j=x.indexOf(e.old,start);assert.ok(j>=0);result+=x.slice(start,j)+e.new;start=j+e.old.length;}v[n]=result+x.slice(start);
  }else if(e.op==='prepend')v[n]=e.text+x;
  else if(e.op==='append')v[n]=x+e.text;
  else if(e.op==='repeat')v[n]=e.text.repeat(e.count);
  else if(e.op==='hex')v[n]=Buffer.from(e.hex,'hex');
  else if(e.op==='exact')v[n]=structuredClone(e.value);
  else throw new Error('unsupported Node fixture edit');
 }
 if(typeof v.capability==='string')v.capability=Buffer.from(v.capability,'utf8');
 return v;
}
function expected(c){return c.expected.ref?F.base[c.expected.ref][c.expected.key]:c.expected;}
test('independent Node receiver exact frozen controls',()=>{
 let n=0;
 for(const c of F.cases.filter(c=>c.node)){
  const v=materialize(c);n++;
  if(c.cli_only){
   const q=spawnSync(process.execPath,[new URL('./native_exchange_receiver.mjs',import.meta.url).pathname,'inspect'],{input:v.wire,encoding:'utf8'});assert.equal(q.status,2,c.name);assert.equal(q.stdout,'');assert.equal(q.stderr.trim(),c.error);
  }else{
   const f=()=>c.operation==='inspect'?inspectNative(v.wire):acceptNative(v.wire,v.capability);
   if(c.error)assert.throws(f,e=>e.code===c.error,c.name);
   else assert.equal(canonical(f()),canonical(expected(c)),c.name);
  }
 }
 assert.equal(n,91);
});
