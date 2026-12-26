"""Read stdin only; never open source references."""
import argparse,json,sys
from discourse import inspect_transcript,decode_transcript,MAX_TRANSCRIPT
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("command",choices=("check","decode","render"));a=p.parse_args()
 try:
  raw=sys.stdin.buffer.read(MAX_TRANSCRIPT+2)
  if len(raw)>MAX_TRANSCRIPT+1:raise ValueError("input too large")
  s=raw.decode()
  if s.endswith("\n"):s=s[:-1]
  d=decode_transcript(s);r=inspect_transcript(s)
  if a.command=="check":out=json.dumps(r,indent=2,ensure_ascii=False)
  elif a.command=="decode":out=json.dumps(d,indent=2,ensure_ascii=False)
  else:
   lines=[]
   for x in d["records"]:
    k=x["type"]
    if k=="claim":lines.append(f'{x["id"]}: {x["speaker"]} attributes to {x["actor"]} a {x["mode"]} {x["certainty"]} claim in scope {x["scope"]}: {x["statement"]}; state={r["claim_states"][x["id"]]}.')
    elif k=="conflict":lines.append(f'{x["id"]}: reported values differ ({x["left"]}, {x["right"]}); not a dispute event.')
    else:lines.append(f'{x["id"]}: {k} '+json.dumps({k:v for k,v in x.items()if k not in("id","type")},ensure_ascii=False))
   lines.append("No authority established; sources, identity and scientific truth not verified.")
   out="\n".join(lines)
 except (ValueError,UnicodeError)as e:print(f"Invalid discourse: {e}",file=sys.stderr);return 2
 print(out);return 0
if __name__=="__main__":raise SystemExit(main())
