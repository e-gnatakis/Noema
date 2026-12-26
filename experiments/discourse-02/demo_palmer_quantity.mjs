/** Independently inspect exact public source-reported quantity, no scientific calculation. */
import {openSync,closeSync,fstatSync,readSync,constants}from "node:fs";
import {createHash}from "node:crypto";
import {parseStrict}from "../discourse-01/receipt_consumer.mjs";
import {decodeAndInspect,encodeTranscript}from "./quantity_decoder.mjs";
const PIN="1efe8a604721ebebbf52550a5b05a233077bb992";
const SHA="561ad242c3a9ddca36c864307bea7f1a0fd03afea3a9ca9092f3a98243de45fb";
const URL=`https://raw.githubusercontent.com/e-gnatakis/LibraryOfAlexandriAI/${PIN}/data/palmer-penguins/result.json`;
const WIRE=`(hello NOEMA-DISCOURSE/0.2 palmer a b)\n(scope s1 b sample palmer-adelie-complete-male-female)\n(source e1 b ${URL})\n(claim c1 b Library reported s1 certain (quantity sample-mean-body-mass-difference "Adelie complete male minus female" (rational 49250 73) g (uncertainty not-stated)) (evidence e1))`;
function readLocal(path){
  const limit=2*1024*1024,fd=openSync(path,constants.O_RDONLY|constants.O_NONBLOCK);
  try{
    if(!fstatSync(fd).isFile())throw Error("regular file required");
    const buffer=Buffer.alloc(limit+1);let n=0;
    while(n<buffer.length){const got=readSync(fd,buffer,n,buffer.length-n,null);if(!got)break;n+=got;}
    if(n>limit)throw Error("file size");return buffer.subarray(0,n);
  }finally{closeSync(fd);}
}
try{
  if(process.argv.length!==3)throw Error("file argument");
  const raw=readLocal(process.argv[2]);
  if(createHash("sha256").update(raw).digest("hex")!==SHA)throw Error("digest");
  const src=parseStrict(new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(raw));
  const rows=src.species.filter(x=>x.species==="Adelie Penguin (Pygoscelis adeliae)");
  if(rows.length!==1)throw Error("source scope");
  const row=rows[0],{normalized,state}=decodeAndInspect(WIRE),s=normalized.records.at(-1).statement;
  if(row.male_minus_female_mean_g!==s.value.numerator+"/"+s.value.denominator||src.mass_unit!==s.unit||encodeTranscript(normalized)!==WIRE)throw Error("reported field mismatch");
  console.log(JSON.stringify({profile:normalized.profile,source_digest_match:true,reported_field_match:true,normalized,state,source_sample_counts:{female:row.female.n,male:row.male.n},independent_calculation_performed:false,scientific_truth_verified:false,authorization_established:false},null,2));
}catch{console.error("Could not match exact pinned reported quantity");process.exitCode=2;}
