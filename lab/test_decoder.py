"""Run the actual browser bundle's decoder section against each frozen profile."""
import json
import subprocess
from build import build, ROOT

script = build().split("<script>")[1].split("const el=id=>")[0]
script += """
const cases=JSON.parse(require("node:fs").readFileSync(0,"utf8"));
console.log(JSON.stringify(cases.map(([p,s])=>{
 try{return registry.get(p)(s)}catch{return null}
})));
"""
cases, expected = [], []
for p in json.loads((ROOT/"tools/local-acceptance-plan.json").read_bytes())["native_profiles"]:
    rows = json.loads((ROOT/p["vectors"]).read_bytes())["cases"]
    refs = {r["name"]:r for r in json.loads((ROOT/p.get("reference",p["vectors"])).read_bytes())["cases"]}
    for row in rows:
        cases.append([p["profile"], row["transcript"]])
        ref = refs[row["name"]]
        expected.append({k:ref[k] for k in ("normalized","state")} if ref["valid"] else None)
actual = json.loads(subprocess.check_output(["node","-e",script],input=json.dumps(cases).encode(),timeout=30))
if len(actual)!=251 or actual!=expected:
    raise ValueError("Decoder mismatch")
print("PASS",len(cases))
