"""Generate one actual pinned Library receipt + exact inputs for the JS consumer."""
import argparse,base64,json
from demo_library_count import read_local
from demo_library_receipt import P,A,C,MANIFEST
from task_receipt import build_receipt
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("file");p.add_argument("case",choices=("match","wrong-count","tampered"));a=p.parse_args()
    try:
        data=read_local(a.file);append=A
        if a.case=="wrong-count":append=A.replace("9 9 registry-records","8 9 registry-records")
        elif a.case=="tampered":data+=b" "
        input_=dict(prior=P,append=append,contract=C,manifest=MANIFEST,evidence_base64=base64.b64encode(data).decode())
        print(json.dumps({"input":input_,"receipt":build_receipt(P,append,C,MANIFEST,data)},ensure_ascii=False))
        return 0
    except (OSError,ValueError):p.exit(2,"Could not verify local evidence\n")
if __name__=="__main__":raise SystemExit(main())
