"""Inspect a source-reported local recomputation status, not a fresh calculation."""
import argparse,hashlib,json,os,stat
from event_discourse import decode_transcript,inspect_transcript,encode_transcript
PIN="1efe8a604721ebebbf52550a5b05a233077bb992"
SHA="3c69208b6bccae510ce8b732b79f50104259196b9c156a8156db28b5455dfeaa"
URL=f"https://raw.githubusercontent.com/e-gnatakis/LibraryOfAlexandriAI/{PIN}/examples/research_packets/palmer.json"
WIRE=f"(hello NOEMA-DISCOURSE/0.3 palmer a b)\n(scope s1 b packet claim-palmer-penguin-sample-body-mass)\n(scope s2 b sample palmer-local-descriptive-calculation)\n(source e1 b {URL})\n(claim c1 b Library reported s1 certain (occurrence (event local-descriptive-calculation-matched-pinned-result palmer-sample-calculation s2) affirm) (evidence e1))"
LIMIT=2*1024*1024
def read(path):
    fd=os.open(path,os.O_RDONLY|os.O_NONBLOCK)
    with os.fdopen(fd,"rb")as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):raise ValueError("regular evidence file required")
        d=f.read(LIMIT+1)
        if len(d)>LIMIT:raise ValueError("evidence size")
        return d
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("file");a=p.parse_args()
    try:
        raw=read(a.file)
        if hashlib.sha256(raw).hexdigest()!=SHA:raise ValueError("source pin")
        src=json.loads(raw)
        if src["local_descriptive_calculation"]["status"]!="MATCHES_PINNED_RESULT"or src["claim_id"]!="claim-palmer-penguin-sample-body-mass":raise ValueError("source report field")
        # Confirm reported bounds of the pinned packet; do not infer them from
        # absence of evidence or recompute any of its scientific claims.
        flags={k:src[k] for k in ("raw_measurement_replication","axiom_replay_performed","scientific_truth_established","canonical_promotion_authorized")}
        if any(v is not False for v in flags.values()):raise ValueError("source limitations")
        d=decode_transcript(WIRE)
        if encode_transcript(d)!=WIRE:raise ValueError("roundtrip")
        print(json.dumps(dict(profile=d["profile"],source_digest_match=True,source_status_match=True,normalized=d,state=inspect_transcript(WIRE),source_reported_flags=flags,independent_calculation_performed=False,observation_authenticated=False,scientific_truth_verified=False,authorization_established=False),indent=2))
        return 0
    except (OSError,ValueError,KeyError,TypeError):p.exit(2,"Could not match exact pinned reported occurrence\n")
if __name__=="__main__":raise SystemExit(main())
