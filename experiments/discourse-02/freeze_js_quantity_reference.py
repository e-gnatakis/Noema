"""Freeze full merged Python outputs on existing independent quantity cases pre JS code."""
import hashlib,json
from pathlib import Path
import quantity_discourse as q
HERE=Path(__file__).parent
REFERENCE="fd58ae299d4b4b6663f381c36595d98ae73b83f0"
def freeze():
    f=HERE/"quantity-vectors.json";raw=f.read_bytes();sha=hashlib.sha256(raw).hexdigest()
    assert sha=="f93f4fecaf89851968dba978679cd1b8d2172cb5d36c0aad239206e5f769e799"
    vectors=json.loads(raw);rows=[]
    for x in vectors["cases"]:
        if not x["valid"]:
            try:q.decode_transcript(x["transcript"])
            except ValueError:rows.append(dict(name=x["name"],valid=False,normalized=None,state=None));continue
            raise ValueError("unexpected valid reference")
        d=q.decode_transcript(x["transcript"]);s=q.inspect_transcript(x["transcript"]);e=x["expect"]
        actual=dict(quantity_statements={r["id"]:r["statement"] for r in d["records"]if r["type"]=="claim"and r["statement"]["kind"]=="quantity"},**{k:s[k]for k in e if k!="quantity_statements"})
        assert actual==e and q.encode_transcript(d)==x["transcript"]
        rows.append(dict(name=x["name"],valid=True,normalized=d,state=s))
    return dict(profile="NOEMA-QUANTITY-JS-REFERENCE-FREEZE/0.1",python_reference_commit=REFERENCE,quantity_vectors_sha256=sha,method="Full normalized and state outputs of merged Python reference on unchanged independently expected cases; frozen before independent JS implementation. Reference comparison, not new independent semantic gold or scientific verification.",cases=rows)
if __name__=="__main__":print(json.dumps(freeze(),ensure_ascii=False,indent=2))
