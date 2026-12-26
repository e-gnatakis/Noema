"""Inspect a source-reported rational value against exact local public source bytes."""
import argparse,hashlib,json,os,stat
from pathlib import Path
from quantity_discourse import decode_transcript,inspect_transcript,encode_transcript
PIN="1efe8a604721ebebbf52550a5b05a233077bb992"
SHA="561ad242c3a9ddca36c864307bea7f1a0fd03afea3a9ca9092f3a98243de45fb"
URL=f"https://raw.githubusercontent.com/e-gnatakis/LibraryOfAlexandriAI/{PIN}/data/palmer-penguins/result.json"
LIMIT=2*1024*1024
WIRE=f'(hello NOEMA-DISCOURSE/0.2 palmer a b)\n(scope s1 b sample palmer-adelie-complete-male-female)\n(source e1 b {URL})\n(claim c1 b Library reported s1 certain (quantity sample-mean-body-mass-difference "Adelie complete male minus female" (rational 49250 73) g (uncertainty not-stated)) (evidence e1))'
def read(path):
    fd=os.open(path,os.O_RDONLY|os.O_NONBLOCK)
    with os.fdopen(fd,"rb")as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):raise ValueError("regular file required")
        data=f.read(LIMIT+1)
        if len(data)>LIMIT:raise ValueError("source size")
        return data
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("file");a=p.parse_args()
    try:
        raw=read(a.file)
        if hashlib.sha256(raw).hexdigest()!=SHA:raise ValueError("source pin mismatch")
        src=json.loads(raw);rows=[r for r in src["species"]if r["species"]=="Adelie Penguin (Pygoscelis adeliae)"]
        if len(rows)!=1:raise ValueError("source scope")
        row=rows[0];d=decode_transcript(WIRE);s=d["records"][-1]["statement"]["value"]
        match=row["male_minus_female_mean_g"]==s["numerator"]+"/"+s["denominator"] and src["mass_unit"]==d["records"][-1]["statement"]["unit"]
        if not match or encode_transcript(d)!=WIRE:raise ValueError("reported field mismatch")
        print(json.dumps(dict(profile=d["profile"],source_digest_match=True,reported_field_match=True,normalized=d,state=inspect_transcript(WIRE),source_sample_counts={"female":row["female"]["n"],"male":row["male"]["n"]},independent_calculation_performed=False,scientific_truth_verified=False,authorization_established=False),indent=2))
        return 0
    except (OSError,ValueError,TypeError,KeyError):p.exit(2,"Could not match exact pinned reported quantity\n")
if __name__=="__main__":raise SystemExit(main())
