"""Freeze full merged Python outputs on unchanged independently expected stance cases."""
import hashlib,json
from pathlib import Path
import stance_discourse as q
HERE=Path(__file__).parent
REFERENCE="8f03e34c699b9013f377a61644b3cbfcbab47ff4"
def freeze():
    f=HERE/"stance-vectors.json";raw=f.read_bytes();sha=hashlib.sha256(raw).hexdigest()
    assert sha=="dd526eca9cf657e9d750a08d0f63fd698f502a1fd828e2c58b72db871a8e383b"
    rows=[]
    for c in json.loads(raw)["cases"]:
        if not c["valid"]:
            try:q.decode_transcript(c["transcript"])
            except ValueError:rows.append(dict(name=c["name"],valid=False,normalized=None,state=None));continue
            raise ValueError("unexpected valid reference")
        d=q.decode_transcript(c["transcript"]);s=q.inspect_transcript(c["transcript"]);e=c["expect"]
        actual=dict(stances={r["id"]:r for r in d["records"]if r["type"]=="stance"},**{k:s[k]for k in e if k!="stances"})
        assert actual==e and q.encode_transcript(d)==c["transcript"]
        rows.append(dict(name=c["name"],valid=True,normalized=d,state=s))
    return dict(profile="NOEMA-STANCE-JS-REFERENCE-FREEZE/0.1",python_reference_commit=REFERENCE,stance_vectors_sha256=sha,method="Exact full Python reference normalized and state outputs on unchanged independently expected precode cases; frozen before JS code. Reference comparison, not new independent semantic gold or scientific truth.",cases=rows)
if __name__=="__main__":print(json.dumps(freeze(),ensure_ascii=False,indent=2))
