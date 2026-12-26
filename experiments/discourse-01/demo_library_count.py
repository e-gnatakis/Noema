"""Reproduce the bounded metadata count demo using caller-supplied pinned Library bytes."""
import argparse,json,os,stat
from evidence_count import verify_count,MAX_EVIDENCE
URL="https://raw.githubusercontent.com/e-gnatakis/LibraryOfAlexandriAI/bb725b3310dbd913357a23c5457ac4d1336a59c4/registry/discoveries.json"
MANIFEST={"profile":"NOEMA-LOCAL-COUNT/0.1","claim_id":"c1","source_url":URL,"sha256":"8399191dc00a37973a6f5f3ee955a091ac87d72d3fbc9f1cd3a85279283fe8e6","scope":{"dimension":"registry","target":"library-pinned-candidate-metadata"},"metric":"candidate-registry-records","unit":"registry-records","collection":"discoveries","id_field":"id","filter_field":"record_status","filter_value":"candidate"}
LEDGER=f"(hello NOEMA-DISCOURSE/0.1 library-demo a b)\n(scope s1 b registry library-pinned-candidate-metadata)\n(source e1 b {URL})\n(claim c1 b b observed s1 certain (count candidate-registry-records 9 9 registry-records) (evidence e1))"
def read_local(path):
    # This path is an explicit command-line argument, never a ledger URL.
    fd=os.open(path,os.O_RDONLY|os.O_NONBLOCK)
    with os.fdopen(fd,"rb")as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):raise ValueError("regular evidence file required")
        data=f.read(MAX_EVIDENCE+1)
        if len(data)>MAX_EVIDENCE:raise ValueError("evidence too large")
        return data
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("file");a=p.parse_args()
    try:
        data=read_local(a.file)
        result={"match":verify_count(LEDGER,MANIFEST,data),"false_count":verify_count(LEDGER.replace("9 9 registry-records","8 9 registry-records"),MANIFEST,data),"tampered":verify_count(LEDGER,MANIFEST,data+b" ")}
    except (OSError,ValueError):p.exit(2,"Could not read bounded evidence file\n")
    print(json.dumps(result,indent=2))
    return 0 if [r["status"]for r in result.values()]==["MATCH","MISMATCH","INCONCLUSIVE"] else 2
if __name__=="__main__":raise SystemExit(main())
