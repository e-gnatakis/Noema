/** Independently inspect exact public source-reported recomputation status, not perform a calculation. */
import {openSync,closeSync,fstatSync,readSync,constants}from "node:fs";
import {createHash}from "node:crypto";
import {parseStrict}from "../discourse-01/receipt_consumer.mjs";
import {decodeAndInspect,encodeTranscript}from "./event_decoder.mjs";
const PIN="1efe8a604721ebebbf52550a5b05a233077bb992",SHA="3c69208b6bccae510ce8b732b79f50104259196b9c156a8156db28b5455dfeaa";
const URL=`https://raw.githubusercontent.com/e-gnatakis/LibraryOfAlexandriAI/${PIN}/examples/research_packets/palmer.json`;
const WIRE=`(hello NOEMA-DISCOURSE/0.3 palmer a b)\n(scope s1 b packet claim-palmer-penguin-sample-body-mass)\n(scope s2 b sample palmer-local-descriptive-calculation)\n(source e1 b ${URL})\n(claim c1 b Library reported s1 certain (occurrence (event local-descriptive-calculation-matched-pinned-result palmer-sample-calculation s2) affirm) (evidence e1))`;
function readLocal(path){
  const limit=2*1024*1024,fd=openSync(path,constants.O_RDONLY|constants.O_NONBLOCK);
  try{
    if(!fstatSync(fd).isFile())throw Error("regular file required");
    const buffer=Buffer.alloc(limit+1);let n=0;while(n<buffer.length){const got=readSync(fd,buffer,n,buffer.length-n,null);if(!got)break;n+=got;}
    if(n>limit)throw Error("file size");return buffer.subarray(0,n);
  }finally{closeSync(fd);}
}
try{
  if(process.argv.length!==3)throw Error("file argument");
  const raw=readLocal(process.argv[2]);if(createHash("sha256").update(raw).digest("hex")!==SHA)throw Error("digest");
  const src=parseStrict(new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(raw));
  if(src.local_descriptive_calculation.status!=="MATCHES_PINNED_RESULT"||src.claim_id!=="claim-palmer-penguin-sample-body-mass")throw Error("source report field");
  const flags=Object.fromEntries(["raw_measurement_replication","axiom_replay_performed","scientific_truth_established","canonical_promotion_authorized"].map(k=>[k,src[k]]));
  if(Object.values(flags).some(v=>v!==false))throw Error("source limitations");
  const {normalized,state}=decodeAndInspect(WIRE);
  if(encodeTranscript(normalized)!==WIRE)throw Error("roundtrip");
  console.log(JSON.stringify({profile:normalized.profile,source_digest_match:true,source_status_match:true,normalized,state,source_reported_flags:flags,independent_calculation_performed:false,observation_authenticated:false,scientific_truth_verified:false,authorization_established:false},null,2));
}catch{console.error("Could not match exact pinned reported occurrence");process.exitCode=2;}
