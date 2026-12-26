"""Reproduce the combined task receipt with caller-supplied pinned Library bytes."""
import argparse,json
from demo_library_count import read_local,URL,MANIFEST
from task_receipt import build_receipt,replay_receipt
P="(hello NOEMA-DISCOURSE/0.1 library-receipt a b)\n(scope s1 b registry library-pinned-candidate-metadata)"
A=f"(source e1 b {URL})\n(claim c1 b b observed s1 certain (count candidate-registry-records 9 9 registry-records) (evidence e1))\n(depend d1 b s1 candidate-coverage all-pass c1)"
C={"profile":"NOEMA-TASK-CONTRACT/0.2","speaker":"b","records":[{"type":"source","equals":{"url":URL},"refs":{}},{"type":"claim","equals":{"actor":"b","mode":"observed","scope":"s1","certainty":"certain","statement":{"kind":"count","metric":"candidate-registry-records","unit":"registry-records"}},"refs":{"evidence":"source"}},{"type":"depend","equals":{"scope":"s1","target":"candidate-coverage","condition":"all-pass"},"refs":{"prerequisite":"claim"}}]}
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("file");a=parser.parse_args()
    try:
        data=read_local(a.file)
        match=build_receipt(P,A,C,MANIFEST,data)
        wrong=build_receipt(P,A.replace("9 9 registry-records","8 9 registry-records"),C,MANIFEST,data)
        tamper=build_receipt(P,A,C,MANIFEST,data+b" ")
        # A true prior observation with the same pin cannot satisfy the new
        # appended false claim. The source remains in history, so its reuse
        # is task-contract-valid for this alternate explicit task.
        prior=P+"\n"+"\n".join(A.split("\n")[:2]).replace("claim c1","claim old")
        new="\n".join(A.split("\n")[1:]).replace("9 9 registry-records","8 9 registry-records")
        contract={"profile":C["profile"],"speaker":"b","records":[{**C["records"][1],"refs":{}},C["records"][2]]}
        unrelated=build_receipt(prior,new,contract,{**MANIFEST,"claim_id":"old"},data)
        both=build_receipt(P,A.replace("9 9 registry-records","8 9 registry-records").replace("candidate-coverage","other-target"),C,MANIFEST,data)
        replay=replay_receipt(match,P,A,C,MANIFEST,data)
        result={"match":match,"false_count":wrong,"tampered":tamper,"unrelated_prior":unrelated,"both_fail":both,"replay_consistent":replay["replay_consistent"]}
    except (OSError,ValueError):parser.exit(2,"Could not verify bounded evidence file\n")
    print(json.dumps(result,indent=2))
    expected=["MATCH","MISMATCH","INCONCLUSIVE","INCONCLUSIVE","MISMATCH"]
    return 0 if [result[k]["status"] for k in ("match","false_count","tampered","unrelated_prior","both_fail")]==expected and result["replay_consistent"] else 2
if __name__=="__main__":raise SystemExit(main())
