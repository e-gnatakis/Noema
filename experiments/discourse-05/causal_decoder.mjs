/** Independent JS NOEMA-DISCOURSE/0.5 exact causal claims/query codec, extends prior direct parser/state reducer. */
import {pathToFileURL} from "node:url";
import {decodeAndInspect as previousDecode,projectPrevious as previousEventProject,projectQuantity as previousQuantityProject,projectLegacy as previousProject,PROFILE as PREVIOUS_PROFILE} from "../discourse-04/stance_decoder.mjs";
import {canonical,parseStrict} from "../discourse-01/receipt_consumer.mjs";
export const PROFILE="NOEMA-DISCOURSE/0.5";
const extended=["occurrence","observation"];
const FRAME_LIMIT=16384, TRANSCRIPT_LIMIT=129*16385, TOKEN_LIMIT=2048;
const invalid=()=>{throw new Error("invalid causal discourse");};
const check=v=>{if(!v)invalid();};
const whitespace=/[\u0009-\u000d\u001c-\u0020\u0085\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]/u;
function scalars(s){
  check(typeof s==="string");
  for(let i=0;i<s.length;i++){let c=s.charCodeAt(i);if(c>=0xd800&&c<=0xdbff){check(i+1<s.length&&s.charCodeAt(i+1)>=0xdc00&&s.charCodeAt(i+1)<=0xdfff);i++;}else check(c<0xdc00||c>0xdfff);}
  return s;
}
function exactRegex(s,r){return typeof s==="string"&&r.exec(s)?.[0]===s;}
function id(s){check(exactRegex(s,/^[A-Za-z][A-Za-z0-9_-]{0,63}$/));return s;}
function literal(s,values){check(typeof s==="string"&&values.includes(s));return s;}
function atom(v){
  scalars(v);check(v.length>0&&Array.from(v).length<=1024&&Array.from(v).some(c=>!whitespace.test(c))&&!/[\x00-\x1f\x7f]/.test(v));
  return Array.from(v).some(c=>whitespace.test(c)||'()"\\'.includes(c))?JSON.stringify(v):v;
}
function text(token){
  check(typeof token==="string");const v=scalars(token.startsWith('"')?JSON.parse(token):token);check(token===atom(v));return v;
}
function integer(s){check(exactRegex(s,/^(?:0|[1-9][0-9]{0,8})$/));return Number(s);}
function https(token){
  const u=text(token);check(u.startsWith("https://")&&!Array.from(u).some(c=>whitespace.test(c)||"\\?#".includes(c)));
  const rest=u.slice(8),cut=rest.indexOf("/"),authority=cut<0?rest:rest.slice(0,cut),path=cut<0?"":rest.slice(cut);
  const domain=/^(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?::443)?$/;
  check(authority.length<=257&&exactRegex(authority,domain));
  const host=authority.split(":")[0];
  if(exactRegex(host,/^[0-9.]+$/)){
    const octets=host.split(".");check(octets.length===4&&octets.every(o=>exactRegex(o,/^(?:0|[1-9][0-9]{0,2})$/)&&Number(o)<=255));
  }
  check(!/%(?![0-9A-Fa-f]{2})/.test(path));return u;
}
/** Parse the framed canonical grammar directly; no whitespace repair. */
function frame(raw){
  check(Buffer.byteLength(scalars(raw),"utf8")<=FRAME_LIMIT);let pos=0,tokens=0;
  const tick=()=>check(++tokens<=TOKEN_LIMIT);
  function node(depth){
    check(depth<=8&&pos<raw.length);
    if(raw[pos]==="("){
      pos++;tick();const children=[];
      if(raw[pos]===")"){pos++;tick();return children;}
      while(true){children.push(node(depth+1));const sep=raw[pos++];if(sep===")"){tick();return children;}check(sep===" ");}
    }
    const start=pos;tick();
    if(raw[pos]==='"'){
      pos++;
      while(pos<raw.length){const c=raw[pos++];if(c==="\\"){check(pos<raw.length);pos++;}else if(c==='"'){const tok=raw.slice(start,pos);check(typeof JSON.parse(tok)==="string");return tok;}}
      invalid();
    }
    while(pos<raw.length&&!"()\"\\".includes(raw[pos])&&!whitespace.test(raw[pos]))pos++;
    check(pos>start);return raw.slice(start,pos);
  }
  const ast=node(0);check(Array.isArray(ast)&&pos===raw.length);return ast;
}
function gcd(a,b){if(a<0n)a=-a;while(b!==0n){const r=a%b;a=b;b=r;}return a;}
function rational(t){
  check(Array.isArray(t)&&t.length===3&&t[0]==="rational");
  const [_,n,d]=t;check(exactRegex(n,/^(?:0|-?[1-9][0-9]{0,17})$/)&&exactRegex(d,/^[1-9][0-9]{0,17}$/));
  check(gcd(BigInt(n),BigInt(d))===1n);
  return {numerator:n,denominator:d};
}
function leq(a,b){return BigInt(a.numerator)*BigInt(b.denominator)<=BigInt(b.numerator)*BigInt(a.denominator);}
function uncertainty(t,center){
  check(Array.isArray(t)&&t[0]==="uncertainty");
  if(t.length===2&&["not-stated","unknown"].includes(t[1]))return {kind:t[1]};
  check(t.length===4&&t[1]==="containing-range");
  const lower=rational(t[2]),upper=rational(t[3]);check(leq(lower,center)&&leq(center,upper));
  return {kind:"containing-range",lower,upper};
}
function eventDescription(t){
  check(Array.isArray(t)&&t.length===4&&t[0]==="event");
  return {kind:"event_description",predicate:text(t[1]),subject:text(t[2]),scope:id(t[3])};
}
function proposition(t,query=false){
  check(Array.isArray(t));
  if(t[0]==="causal"){
    check(t.length===(query?3:4));const out={kind:"causal",cause_claim:id(t[1]),effect_claim:id(t[2])};
    if(!query)out.polarity=literal(t[3],["affirm","deny"]);return out;
  }
  if(extended.includes(t[0])){
    const kind=t[0];let out;
    if(kind==="occurrence"){check(t.length===(query?2:3));out={kind,event:eventDescription(t[1])};}
    else{check(t.length===(query?4:5));out={kind,observer:id(t[1]),observation_scope:id(t[2]),event:eventDescription(t[3])};}
    if(!query)out.polarity=literal(t[t.length-1],["affirm","deny"]);return out;
  }
  if(t[0]==="quantity"){
    check(t.length===(query?4:6));const out={kind:"quantity",metric:text(t[1]),subject:text(t[2]),unit:text(t[query?3:4])};
    if(!query){out.value=rational(t[3]);out.uncertainty=uncertainty(t[5],out.value);}return out;
  }
  if(t[0]==="count"){
    check(t.length===(query?3:5));
    const out={kind:"count",metric:text(t[1]),unit:text(t[t.length-1])};
    if(!query){out.passed=integer(t[2]);out.total=integer(t[3]);check(out.passed<=out.total);}
    return out;
  }
  check(t[0]==="fact"&&t.length===(query?3:4));
  const out={kind:"fact",predicate:text(t[1]),subject:text(t[2])};
  if(!query)out.polarity=literal(t[3],["affirm","deny"]);return out;
}
function evidence(t){
  check(Array.isArray(t)&&t[0]==="evidence"&&t.length>=2&&t.length<=17);
  let sources=t.slice(1).map(id);check(new Set(sources).size===sources.length);return sources;
}
function parseRecord(t,participants){
  check(Array.isArray(t)&&t.length>=3);let [type,rawId,rawSpeaker,...f]=t;
  let common={type,id:id(rawId),speaker:id(rawSpeaker)};check(participants.has(common.speaker));
  switch(type){
    case "scope":check(f.length===2);return {...common,dimension:text(f[0]),target:text(f[1])};
    case "source":check(f.length===1);return {...common,url:https(f[0])};
    case "claim":check(f.length===6);return {...common,actor:id(f[0]),mode:literal(f[1],["alleged","observed","reported"]),scope:id(f[2]),certainty:literal(f[3],["certain","uncertain"]),statement:proposition(f[4]),evidence:evidence(f[5])};
    case "stance":check(f.length===7);return {...common,actor:id(f[0]),mode:literal(f[1],["alleged","observed","reported"]),scope:id(f[2]),certainty:literal(f[3],["certain","uncertain"]),target_claim:id(f[4]),stance:literal(f[5],["endorse","reject","withhold"]),evidence:evidence(f[6])};
    case "conflict":check(f.length===2);return {...common,left:id(f[0]),right:id(f[1])};
    case "correct":check(f.length===4);return {...common,actor:id(f[0]),old:id(f[1]),new:id(f[2]),evidence:evidence(f[3])};
    case "withdraw":check(f.length===3);return {...common,actor:id(f[0]),old:id(f[1]),evidence:evidence(f[2])};
    case "open":check(f.length===3);return {...common,scope:id(f[0]),query:proposition(f[1],true),reason:literal(f[2],["clarify_scope","unknown_evidence"])};
    case "answer":check(f.length===2);return {...common,question:id(f[0]),claim:id(f[1])};
    case "depend":check(f.length===4);return {...common,scope:id(f[0]),target:text(f[1]),condition:literal(f[2],["all-pass","affirm","resolved"]),prerequisite:id(f[3])};
    default:invalid();
  }
}
const key=(x)=>JSON.stringify(x);
const eventSignature=e=>[e.predicate,e.subject,e.scope];
function signature(s){
  if(s.kind==="causal")return key([s.kind,s.cause_claim,s.effect_claim]);
  if(s.kind==="occurrence")return key([s.kind,...eventSignature(s.event)]);
  if(s.kind==="observation")return key([s.kind,s.observer,s.observation_scope,...eventSignature(s.event)]);
  return s.kind==="quantity"?key(["quantity",s.metric,s.subject,s.unit]):s.kind==="count"?key(["count",s.metric,s.unit]):key(["fact",s.predicate,s.subject]);
}
const value=(s)=>s.kind==="quantity"?key([s.value.numerator,s.value.denominator]):s.kind==="count"?key([s.passed,s.total]):s.polarity;
function reduce(records){
  // Event reducer holds previous facts separately from live indexes; final
  // views are derived from exact immutable IDs, never substituted claims.
  const history=new Map(),scopes=new Set(),urls=new Set(),claims=new Map(),successors=new Map(),questions=new Map(),conflicts=new Map(),pairs=new Set(),dependencies=new Map(),stanceTargets=new Map(),causalTargets=new Map();
  function prior(ref,kind){const item=history.get(ref);check(item&&(!kind||item.record.type===kind));return item;}
  function active(ref){const item=prior(ref,"claim");check(claims.get(ref)==="active");return item;}
  function sources(refs){refs.forEach(ref=>prior(ref,"source"));}
  function embeddedScopes(s){if(extended.includes(s.kind))prior(s.event.scope,"scope");if(s.kind==="observation")prior(s.observation_scope,"scope");}
  function exactCausalRefs(r,s){
    if(s.kind!=="causal")return;
    check(s.cause_claim!==s.effect_claim);
    for(const ref of [s.cause_claim,s.effect_claim]){
      const target=prior(ref,"claim").record;
      check(target.scope===r.scope&&target.statement.kind==="occurrence"&&target.statement.polarity==="affirm");
    }
    causalTargets.set(r.id,[s.cause_claim,s.effect_claim]);
  }
  function questionState(ref){let answer=questions.get(ref);return answer===null?"unresolved":claims.get(answer)==="active"?"resolved":"stale";}
  function compatible(a,b){return a.scope===b.scope&&signature(a.statement)===signature(b.statement);}
  for(const [index,r] of records.entries()){
    check(!history.has(r.id));
    switch(r.type){
      case "scope":{const k=key([r.dimension,r.target]);check(!scopes.has(k));scopes.add(k);break;}
      case "source":check(!urls.has(r.url));urls.add(r.url);break;
      case "claim":prior(r.scope,"scope");embeddedScopes(r.statement);exactCausalRefs(r,r.statement);sources(r.evidence);claims.set(r.id,"active");break;
      case "stance":{
        prior(r.scope,"scope");const target=prior(r.target_claim,"claim").record;
        check(target.scope===r.scope);sources(r.evidence);stanceTargets.set(r.id,target.id);break;
      }
      case "conflict":{
        const a=active(r.left).record,b=active(r.right).record,k=key([r.left,r.right].sort());
        check(r.left!==r.right&&!pairs.has(k)&&compatible(a,b)&&value(a.statement)!==value(b.statement));
        pairs.add(k);conflicts.set(r.id,[r.left,r.right]);break;
      }
      case "correct":{
        const a=active(r.old),b=active(r.new);
        check(a.index<b.index&&a.record.actor===r.actor&&b.record.actor===r.actor&&compatible(a.record,b.record));
        check(value(a.record.statement)!==value(b.record.statement)||a.record.mode!==b.record.mode||a.record.certainty!==b.record.certainty||key(a.record.statement.uncertainty)!==key(b.record.statement.uncertainty));
        sources(r.evidence);claims.set(r.old,"superseded");successors.set(r.old,r.new);break;
      }
      case "withdraw":check(active(r.old).record.actor===r.actor);sources(r.evidence);claims.set(r.old,"withdrawn");break;
      case "open":prior(r.scope,"scope");embeddedScopes(r.query);exactCausalRefs(r,r.query);questions.set(r.id,null);break;
      case "answer":{
        const q=prior(r.question,"open").record,c=active(r.claim).record;
        check(questionState(q.id)!=="resolved"&&q.scope===c.scope&&signature(q.query)===signature(c.statement)&&c.certainty==="certain");
        questions.set(q.id,c.id);break;
      }
      case "depend":{
        prior(r.scope,"scope");const p=prior(r.prerequisite,r.condition==="resolved"?"open":"claim").record;
        check(p.scope===r.scope);
        if(r.condition!=="resolved")check(p.statement.kind===(r.condition==="all-pass"?"count":"fact"));
        dependencies.set(r.id,r);break;
      }
      default:invalid();
    }
    history.set(r.id,{record:r,index});
  }
  const dependencyState=r=>{
    const p=history.get(r.prerequisite).record;
    if(r.condition==="resolved")return questionState(p.id)==="resolved"?"met":"unknown";
    if(claims.get(p.id)!=="active"||p.certainty!=="certain")return "unknown";
    const s=p.statement;
    if(r.condition==="all-pass")return s.total===0?"unknown":s.passed===s.total?"met":"unmet";
    return s.polarity==="affirm"?"met":"unmet";
  };
  return {claim_states:Object.fromEntries(claims),successors:Object.fromEntries(successors),
    conflict_states:Object.fromEntries([...conflicts].map(([i,refs])=>[i,refs.every(ref=>claims.get(ref)==="active")?"live":"historical"])),
    open_states:Object.fromEntries([...questions].map(([i])=>[i,questionState(i)])),
    dependency_states:Object.fromEntries([...dependencies].map(([i,r])=>[i,dependencyState(r)])),authorization_established:false,
    ...(stanceTargets.size?{stance_target_states:Object.fromEntries([...stanceTargets].map(([i,target])=>[i,claims.get(target)]))}:{}),
    ...(causalTargets.size?{causal_endpoint_states:Object.fromEntries([...causalTargets].map(([i,[a,b]])=>[i,{cause:claims.get(a),effect:claims.get(b)}]))}:{})};
}
export function decodeAndInspect(raw){
  check(Buffer.byteLength(scalars(raw),"utf8")<=TRANSCRIPT_LIMIT);
  const lines=raw.split("\n");check(lines.length>=2&&lines.length<=129&&lines.every(Boolean));
  const header=frame(lines.shift());check(header.length>=5&&header.length<=19&&header[0]==="hello"&&header[1]===PROFILE);
  const context=id(header[2]),participants=header.slice(3).map(id),members=new Set(participants);
  check(members.size===participants.length);
  const records=lines.map(line=>parseRecord(frame(line),members));const views=reduce(records);
  return {normalized:{profile:PROFILE,context,participants,records},
    state:{profile:PROFILE,context,participants,record_count:records.length,...views}};
}
export const decodeTranscript=raw=>decodeAndInspect(raw).normalized;
export const inspectTranscript=raw=>decodeAndInspect(raw).state;
const eq=(a,b)=>canonical(a)===canonical(b);
function exact(o,keys){check(o!==null&&typeof o==="object"&&!Array.isArray(o)&&Object.keys(o).length===keys.length&&keys.every(k=>Object.hasOwn(o,k)));}
function rationalTree(r){exact(r,["numerator","denominator"]);const t=["rational",r.numerator,r.denominator];check(eq(rational(t),r));return t;}
function uncertaintyTree(u,center){
  let t;
  if(u!==null&&typeof u==="object"&&["unknown","not-stated"].includes(u.kind)){exact(u,["kind"]);t=["uncertainty",u.kind];}
  else{exact(u,["kind","lower","upper"]);check(u.kind==="containing-range");t=["uncertainty",u.kind,rationalTree(u.lower),rationalTree(u.upper)];}
  check(eq(uncertainty(t,center),u));return t;
}
function uintTree(v){check(Number.isSafeInteger(v)&&v>=0&&v<=999999999);return String(v);}
function eventTree(e){exact(e,["kind","predicate","subject","scope"]);check(e.kind==="event_description");const t=["event",atom(e.predicate),atom(e.subject),id(e.scope)];check(eq(eventDescription(t),e));return t;}
function propositionTree(s,q=false){
  check(s!==null&&typeof s==="object"&&!Array.isArray(s));let t;
  if(s.kind==="causal"){
    exact(s,q?["kind","cause_claim","effect_claim"]:["kind","cause_claim","effect_claim","polarity"]);
    t=["causal",id(s.cause_claim),id(s.effect_claim)];if(!q)t.push(literal(s.polarity,["affirm","deny"]));
  }else if(extended.includes(s.kind)){
    const fields=s.kind==="observation"?["kind","observer","observation_scope","event"]:["kind","event"];
    if(!q)fields.push("polarity");exact(s,fields);
    t=[s.kind];if(s.kind==="observation")t.push(id(s.observer),id(s.observation_scope));t.push(eventTree(s.event));if(!q)t.push(literal(s.polarity,["affirm","deny"]));
  }else if(s.kind==="quantity"){
    exact(s,q?["kind","metric","subject","unit"]:["kind","metric","subject","value","unit","uncertainty"]);
    t=["quantity",atom(s.metric),atom(s.subject)];if(!q)t.push(rationalTree(s.value));t.push(atom(s.unit));if(!q)t.push(uncertaintyTree(s.uncertainty,s.value));
  }else if(s.kind==="count"){
    exact(s,q?["kind","metric","unit"]:["kind","metric","unit","passed","total"]);
    t=["count",atom(s.metric)];if(!q)t.push(uintTree(s.passed),uintTree(s.total));t.push(atom(s.unit));
  }else{
    check(s.kind==="fact");exact(s,q?["kind","predicate","subject"]:["kind","predicate","subject","polarity"]);
    t=["fact",atom(s.predicate),atom(s.subject)];if(!q)t.push(literal(s.polarity,["affirm","deny"]));
  }
  check(eq(proposition(t,q),s));return t;
}
const fields={scope:["dimension","target"],source:["url"],claim:["actor","mode","scope","certainty","statement","evidence"],stance:["actor","mode","scope","certainty","target_claim","stance","evidence"],conflict:["left","right"],correct:["actor","old","new","evidence"],withdraw:["actor","old","evidence"],open:["scope","query","reason"],answer:["question","claim"],depend:["scope","target","condition","prerequisite"]};
const idFields=["actor","scope","left","right","old","new","question","claim","prerequisite","target_claim"];
const sexp=t=>"("+t.map(x=>Array.isArray(x)?sexp(x):x).join(" ")+")";
export function encodeTranscript(d){
  exact(d,["profile","context","participants","records"]);check(d.profile===PROFILE&&Array.isArray(d.participants)&&d.participants.length>=2&&d.participants.length<=16&&Array.isArray(d.records)&&d.records.length>=1&&d.records.length<=128);
  const lines=[sexp(["hello",PROFILE,id(d.context),...d.participants.map(id)])];
  for(const r of d.records){
    check(r!==null&&typeof r==="object"&&Object.hasOwn(fields,r.type));const f=fields[r.type];
    exact(r,["type","id","speaker",...f]);
    const args=f.map(k=>{
      const v=r[k];if(idFields.includes(k))return id(v);
      if(k==="statement"||k==="query")return propositionTree(v,k==="query");
      if(k==="evidence"){check(Array.isArray(v));return ["evidence",...v.map(id)];}
      return atom(v);
    });
    lines.push(sexp([r.type,id(r.id),id(r.speaker),...args]));
  }
  const wire=lines.join("\n");check(eq(decodeTranscript(wire),d));return wire;
}
export function projectPrevious(raw){
  const {normalized,state}=decodeAndInspect(raw);
  check(!normalized.records.some(r=>r.statement?.kind==="causal"||r.query?.kind==="causal"));
  const projected=raw.replace("(hello "+PROFILE+" ","(hello "+PREVIOUS_PROFILE+" ");
  const old=previousDecode(projected);
  check(eq(old.normalized,{...normalized,profile:PREVIOUS_PROFILE})&&eq(old.state,{...state,profile:PREVIOUS_PROFILE}));
  return projected;
}
export function projectEvent(raw){return previousEventProject(projectPrevious(raw));}
export function projectQuantity(raw){return previousQuantityProject(projectPrevious(raw));}
export function projectLegacy(raw){return previousProject(projectPrevious(raw));}
async function main(){
  try{
    check(process.argv.length===3&&["decode","check","both","encode","project04","project03","project02","project01"].includes(process.argv[2]));const command=process.argv[2],limit=command==="encode"?TRANSCRIPT_LIMIT*6+65536:TRANSCRIPT_LIMIT+1;let chunks=[],size=0;
    for await(const b of process.stdin){size+=b.length;check(size<=limit);chunks.push(b);}
    let raw=new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(Buffer.concat(chunks));
    if(command==="encode"){console.log(encodeTranscript(parseStrict(raw)));return 0;}
    // Match reference CLI transport convention: one terminal LF is allowed;
    // the library decoder itself never accepts it.
    if(raw.endsWith("\n"))raw=raw.slice(0,-1);
    if(command==="project04"){console.log(projectPrevious(raw));return 0;}
    if(command==="project03"){console.log(projectEvent(raw));return 0;}
    if(command==="project02"){console.log(projectQuantity(raw));return 0;}
    if(command==="project01"){console.log(projectLegacy(raw));return 0;}
    const result=decodeAndInspect(raw);
    console.log(JSON.stringify(command==="decode"?result.normalized:command==="check"?result.state:result));return 0;
  }catch{console.error("Invalid or incompatible causal discourse");return 2;}
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href)process.exitCode=await main();
