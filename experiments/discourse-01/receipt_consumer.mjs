/** Independent receipt integrity consumer. Does not parse SX or recompute evidence counts. */
import {createHash} from "node:crypto";
import {pathToFileURL} from "node:url";
const MAX_TRANSCRIPT=129*16385, MAX_EVIDENCE=2*1024*1024;
const MAX_INPUT=2*MAX_TRANSCRIPT+4*Math.ceil(MAX_EVIDENCE/3)+262144;
const fail=()=>{throw new Error("invalid receipt envelope");};
const require=(p)=>{if(!p)fail();};
const plain=(v)=>v!==null&&typeof v==="object"&&!Array.isArray(v)&&(Object.getPrototypeOf(v)===Object.prototype||Object.getPrototypeOf(v)===null);
function scalarString(s){
  require(typeof s==="string");
  for(let i=0;i<s.length;i++){
    const c=s.charCodeAt(i);
    if(c>=0xd800&&c<=0xdbff){require(i+1<s.length&&s.charCodeAt(i+1)>=0xdc00&&s.charCodeAt(i+1)<=0xdfff);i++;}
    else require(c<0xdc00||c>0xdfff);
  }
  return s;
}
export function parseStrict(raw){
  require(typeof raw==="string");let i=0;
  const ws=()=>{while(i<raw.length&&" \t\r\n".includes(raw[i]))i++;};
  function str(){
    require(raw[i]==='"');const start=i++;
    while(i<raw.length){const c=raw[i++];if(c==="\\"){require(i<raw.length);i++;continue;}if(c==='"'){return scalarString(JSON.parse(raw.slice(start,i)));}require(c.charCodeAt(0)>=32);}
    fail();
  }
  function value(depth=0){
    require(depth<=64);ws();const c=raw[i];
    if(c==='"')return str();
    if(c==="{"){i++;ws();let o=Object.create(null);if(raw[i]==="}"){i++;return o;}
      while(true){ws();let k=str();require(!Object.hasOwn(o,k));ws();require(raw[i++]===":");o[k]=value(depth+1);ws();let sep=raw[i++];if(sep==="}")return o;require(sep===",");}}
    if(c==="["){i++;ws();let a=[];if(raw[i]==="]"){i++;return a;}while(true){a.push(value(depth+1));ws();let sep=raw[i++];if(sep==="]")return a;require(sep===",");}}
    for(const [t,v] of [["true",true],["false",false],["null",null]]){if(raw.startsWith(t,i)){i+=t.length;return v;}}
    const m=/^-?(?:0|[1-9][0-9]*)/.exec(raw.slice(i));require(m);i+=m[0].length;
    // The receipt profile only uses integers; reject decimals/exponents and
    // values JS cannot represent exactly, never silently round.
    let n=Number(m[0]);require(Number.isSafeInteger(n));return n;
  }
  const v=value();ws();require(i===raw.length);return v;
}
function codepointCompare(a,b){
  const aa=Array.from(a,c=>c.codePointAt(0)),bb=Array.from(b,c=>c.codePointAt(0));
  for(let i=0;i<Math.min(aa.length,bb.length);i++)if(aa[i]!==bb[i])return aa[i]-bb[i];
  return aa.length-bb.length;
}
function asciiQuote(s){
  scalarString(s);
  // JSON.stringify escapes controls and quotes. Python ensure_ascii also
  // escapes DEL and all non-ASCII UTF-16 code units, including valid pairs.
  return JSON.stringify(s).replace(/[\x7f-\uffff]/g,c=>"\\u"+c.charCodeAt(0).toString(16).padStart(4,"0"));
}
export function canonical(value,depth=0){
  require(depth<=64);
  if(value===null)return "null";
  if(typeof value==="string")return asciiQuote(value);
  if(typeof value==="boolean")return value?"true":"false";
  if(typeof value==="number"){require(Number.isSafeInteger(value));return String(value);}
  if(Array.isArray(value)){require(Object.keys(value).length===value.length);const cells=[];for(let i=0;i<value.length;i++){require(Object.hasOwn(value,i));cells.push(canonical(value[i],depth+1));}return "["+cells.join(",")+"]";}
  require(plain(value));let keys=Object.keys(value);for(const k of keys)scalarString(k);
  return "{"+keys.sort(codepointCompare).map(k=>asciiQuote(k)+":"+canonical(value[k],depth+1)).join(",")+"}";
}
const hash=(v)=>createHash("sha256").update(v).digest("hex");
const chash=(v)=>hash(Buffer.from(canonical(v),"ascii"));
const equal=(a,b)=>canonical(a)===canonical(b);
const bool=v=>typeof v==="boolean";
const sha=v=>typeof v==="string"&&v.length===64&&/^[0-9a-f]{64}$/.test(v);
const ident=v=>typeof v==="string"&&/^[A-Za-z][A-Za-z0-9_-]{0,63}$/.exec(v)?.[0]===v;
function textField(v){scalarString(v);require(Array.from(v).length<=1024&&v.length>0&&!/[\u0000-\u001f\u007f]/.test(v)&&/[^\u0009-\u000d\u001c-\u0020\u0085\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]/.test(v));}
function exact(o,keys){require(plain(o)&&Object.keys(o).length===keys.length&&keys.every(k=>Object.hasOwn(o,k)));}
function noAuthority(o,truth){require(o[truth]===false&&o.authorization_established===false);}
function utf8(s){scalarString(s);const b=Buffer.from(s,"utf8");require(b.length<=MAX_TRANSCRIPT);return b;}
function bytes(s){
  require(typeof s==="string"&&s.length<=4*Math.ceil(MAX_EVIDENCE/3)&&/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s));
  let b=Buffer.from(s,"base64");require(b.length<=MAX_EVIDENCE&&b.toString("base64")===s);return b;
}
const count=(c)=>{exact(c,["passed","total"]);require(Number.isSafeInteger(c.passed)&&Number.isSafeInteger(c.total)&&0<=c.passed&&c.passed<=c.total&&c.total<=999999999);};
const kinds=["scope","source","claim","conflict","correct","withdraw","open","answer","depend"];
function taskState(t){
  exact(t,["structural_valid","contract_valid","errors","truth_verified","authorization_established"]);
  noAuthority(t,"truth_verified");require(bool(t.structural_valid)&&bool(t.contract_valid)&&Array.isArray(t.errors));
  require(t.contract_valid===(t.structural_valid&&t.errors.length===0));
  if(!t.structural_valid){require(equal(t.errors,[{code:"STRUCTURAL_INVALID"}]));return;}
  for(const e of t.errors){
    require(plain(e)&&kinds.includes(e.record_type));
    if(e.code==="UNEXPECTED_KIND"){exact(e,["code","record_type","observed"]);require(Number.isSafeInteger(e.observed)&&e.observed>0&&e.observed<=128);}
    else if(e.code==="CARDINALITY_MISMATCH"){exact(e,["code","record_type","expected","observed"]);require(e.expected===1&&Number.isSafeInteger(e.observed)&&e.observed>=0&&e.observed<=128&&e.observed!==1);}
    else if(e.code==="FIELD_MISMATCH"){exact(e,["code","record_type","field","expected","observed"]);require(typeof e.field==="string"&&!equal(e.expected,e.observed));}
    else if(e.code==="REFERENCE_MISMATCH"){exact(e,["code","record_type","field","expected_role","observed"]);require(typeof e.field==="string"&&kinds.includes(e.expected_role)&&(typeof e.observed==="string"||Array.isArray(e.observed)));}
    else fail();
  }
}
function evidenceState(e,m,dataHash){
  exact(e,["profile","binding","status","reason","structural_valid","source_binding_valid","digest_match","computed","reported","count_match","scientific_truth_verified","authorization_established"]);
  noAuthority(e,"scientific_truth_verified");
  require(e.profile==="NOEMA-LOCAL-COUNT/0.1"&&equal(e.binding,m)&&e.structural_valid===true);
  require(bool(e.source_binding_valid)&&bool(e.digest_match)&&bool(e.count_match));
  if(e.reported!==null)count(e.reported);
  if(e.computed!==null)count(e.computed);
  require(!e.digest_match||e.source_binding_valid);
  // Validate stage flags against exact supplied bytes; not source identity.
  if(e.source_binding_valid)require(e.digest_match===(dataHash===m.sha256));
  if(e.status==="MATCH"||e.status==="MISMATCH"){
    require(e.source_binding_valid&&e.digest_match&&e.computed!==null&&e.reported!==null);
    require(e.count_match===equal(e.computed,e.reported));
    require(e.status===(e.count_match?"MATCH":"MISMATCH")&&e.reason===(e.count_match?"PINNED_COUNT_MATCH":"PINNED_COUNT_MISMATCH"));
  }else{
    require(e.status==="INCONCLUSIVE"&&e.computed===null&&!e.count_match);
    const stages={
      CLAIM_NOT_APPLICABLE:[false,false,false],
      SOURCE_BINDING_MISMATCH:[false,false,true],
      DIGEST_MISMATCH:[true,false,true],
      INVALID_EVIDENCE:[true,true,true]
    };
    require(Object.hasOwn(stages,e.reason)&&equal(stages[e.reason],[e.source_binding_valid,e.digest_match,e.reported!==null]));
  }
}
export function inspectReceipt(input,r){
  exact(input,["prior","append","contract","manifest","evidence_base64"]);
  exact(input.contract,["profile","speaker","records"]);
  require(input.contract.profile==="NOEMA-TASK-CONTRACT/0.2"&&ident(input.contract.speaker)&&Array.isArray(input.contract.records)&&input.contract.records.length>=1&&input.contract.records.length<=kinds.length);
  const ruleKinds=new Set();for(const rule of input.contract.records){exact(rule,["type","equals","refs"]);require(kinds.includes(rule.type)&&!ruleKinds.has(rule.type)&&plain(rule.equals)&&plain(rule.refs));ruleKinds.add(rule.type);}
  exact(input.manifest,["profile","claim_id","source_url","sha256","scope","metric","unit","collection","id_field","filter_field","filter_value"]);
  require(input.manifest.profile==="NOEMA-LOCAL-COUNT/0.1"&&sha(input.manifest.sha256));
  exact(input.manifest.scope,["dimension","target"]);
  require(ident(input.manifest.claim_id));
  for(const k of ["source_url","metric","unit","collection","id_field","filter_field","filter_value"])textField(input.manifest[k]);
  textField(input.manifest.scope.dimension);textField(input.manifest.scope.target);
  require(input.manifest.source_url.startsWith("https://")&&!/[\u0009-\u000d\u001c-\u0020\u0085\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000\\?#]/u.test(input.manifest.source_url));
  const dataHash=hash(bytes(input.evidence_base64));
  const hashes={prior_utf8_sha256:hash(utf8(input.prior)),append_utf8_sha256:hash(utf8(input.append)),
    task_contract_canonical_json_sha256:chash(input.contract),evidence_manifest_canonical_json_sha256:chash(input.manifest),evidence_bytes_sha256:dataHash};
  exact(r,["profile","status","input_hashes","task_contract","claim_binding_valid","claim_binding_reason","evidence","issues","scientific_truth_verified","authorization_established","receipt_body_canonical_json_sha256"]);
  require(r.profile==="NOEMA-TASK-RECEIPT/0.1"&&equal(r.input_hashes,hashes));noAuthority(r,"scientific_truth_verified");
  const {receipt_body_canonical_json_sha256:bodyHash,...body}=r;
  require(sha(bodyHash)&&chash(body)===bodyHash);
  const t=r.task_contract;taskState(t);require(bool(r.claim_binding_valid));
  const issues=[];
  if(!t.structural_valid){issues.push("STRUCTURAL_INVALID");require(!r.claim_binding_valid);}
  else if(!t.contract_valid)issues.push("TASK_CONTRACT_MISMATCH");
  if(r.claim_binding_valid){
    require(t.structural_valid&&r.claim_binding_reason==="NEW_CLAIM_BOUND"&&r.evidence!==null);
    evidenceState(r.evidence,input.manifest,dataHash);
    if(r.evidence.status!=="MATCH")issues.push(r.evidence.reason);
  }else{
    require(r.evidence===null&&r.claim_binding_reason===(t.structural_valid?"MANIFEST_NOT_UNIQUE_NEW_CLAIM":"INVALID_TRANSCRIPT"));
    issues.push(r.claim_binding_reason);
  }
  require(equal(r.issues,issues));
  let status="INCONCLUSIVE";
  if(t.structural_valid){
    if(!t.contract_valid||r.evidence?.status==="MISMATCH")status="MISMATCH";
    else if(r.claim_binding_valid&&r.evidence?.status==="MATCH")status="MATCH";
  }
  require(r.status===status);
  return {integrity_consistent:true,receipt_status:r.status,input_hashes_match:true,receipt_body_hash_match:true,
    recorded_state_consistent:true,authenticated:false,sx_replayed:false,count_recomputed:false,scientific_truth_verified:false,authorization_established:false};
}
async function main(){
  try{
    let chunks=[],size=0;for await(const chunk of process.stdin){size+=chunk.length;require(size<=MAX_INPUT);chunks.push(chunk);}
    const text=new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(Buffer.concat(chunks));
    const d=parseStrict(text);exact(d,["input","receipt"]);const result=inspectReceipt(d.input,d.receipt);
    console.log(JSON.stringify(result));return 0;
  }catch{console.error("Invalid or inconsistent receipt envelope");return 2;}
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href)process.exitCode=await main();
