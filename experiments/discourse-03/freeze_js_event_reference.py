"""Freeze full merged Python outputs on existing independently expected event/act cases."""
import hashlib,json
from pathlib import Path
import event_discourse as q
HERE=Path(__file__).parent
REFERENCE="5ea85faa7f9871a28dd31ad1bb77f45bcce05fc0"
def freeze():
    f=HERE/"event-vectors.json";raw=f.read_bytes();sha=hashlib.sha256(raw).hexdigest()
    assert sha=="e10d9f632340000f86ce4372a8f28e540e2bba39a6a0fe7ef9918d66af186128"
    rows=[]
    for c in json.loads(raw)["cases"]:
        if not c["valid"]:
            try:q.decode_transcript(c["transcript"])
            except ValueError:rows.append(dict(name=c["name"],valid=False,normalized=None,state=None));continue
            raise ValueError("unexpected valid reference")
        d=q.decode_transcript(c["transcript"]);s=q.inspect_transcript(c["transcript"]);e=c["expect"]
        actual=dict(statements={r["id"]:r["statement"]for r in d["records"]if r["type"]=="claim"and r["statement"]["kind"]in q.EXTENDED},queries={r["id"]:r["query"]for r in d["records"]if r["type"]=="open"and r["query"]["kind"]in q.EXTENDED},**{k:s[k]for k in e if k not in("statements","queries")})
        assert actual==e and q.encode_transcript(d)==c["transcript"]
        rows.append(dict(name=c["name"],valid=True,normalized=d,state=s))
    return dict(profile="NOEMA-EVENT-JS-REFERENCE-FREEZE/0.1",python_reference_commit=REFERENCE,event_vectors_sha256=sha,method="Exact full Python reference normalized and state outputs on unchanged independently expected and precode clarified cases; frozen before JS code. Reference comparison, not new independent semantic gold or event truth.",cases=rows)
if __name__=="__main__":print(json.dumps(freeze(),ensure_ascii=False,indent=2))
