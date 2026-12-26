"""Freeze full merged Python outputs on unchanged independently expected causal cases."""
import hashlib,json
from pathlib import Path
import causal_discourse as q
HERE=Path(__file__).parent
REFERENCE="6fde5afc51aadb2b6d53db1d1a3475dc277d22cf"
def freeze():
    f=HERE/"causal-vectors.json";raw=f.read_bytes();sha=hashlib.sha256(raw).hexdigest()
    assert sha=="282616e13c8e5405e476f8dc491e0ec2606643d42651e0861187ad25520fdef8"
    rows=[]
    for c in json.loads(raw)["cases"]:
        if not c["valid"]:
            try:q.decode_transcript(c["transcript"])
            except ValueError:rows.append(dict(name=c["name"],valid=False,normalized=None,state=None));continue
            raise ValueError("unexpected valid reference")
        d=q.decode_transcript(c["transcript"]);s=q.inspect_transcript(c["transcript"]);e=c["expect"]
        actual=dict(causal={r["id"]:r.get("statement",r.get("query"))for r in d["records"]if q._is_causal(r)},**{k:s[k]for k in e if k!="causal"})
        assert actual==e and q.encode_transcript(d)==c["transcript"]
        rows.append(dict(name=c["name"],valid=True,normalized=d,state=s))
    return dict(profile="NOEMA-CAUSAL-JS-REFERENCE-FREEZE/0.1",python_reference_commit=REFERENCE,causal_vectors_sha256=sha,method="Exact full Python reference normalized and state outputs on unchanged independently expected precode cases; frozen before JS code. Reference comparison, not new independent semantic gold or scientific truth.",cases=rows)
if __name__=="__main__":print(json.dumps(freeze(),ensure_ascii=False,indent=2))
