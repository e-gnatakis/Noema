#!/usr/bin/env python3
"""Public-data-only, pin-bound caller of Library #122 and NOEMA #105.
No fetching, report execution, scientific inference or canonical promotion.
"""
from pathlib import Path
import argparse
import base64
import hashlib
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LIBRARY_COMMIT = "8c8acb570310a9d86fb3813ef269057c6243e9b7"
LIBRARY_TREE = "5925d85dd5aaeb96aadcf8e499cd6595b0083bea"
NOEMA_COMMIT = "53e89e029a1f7adc386d9f1c78e26d5d59a6b694"
NOEMA_TREE = "c1f5d0447b9e1ba91dd0b819b98a156a91e63dc3"
MANIFEST_PIN = "5f113e057a12fa700b38ed4f350703c8e95f03f9b30fe908b031a4a082b672cf"
REFERENCE_SHA = "80c6c43d19e32520c9af82c727d4ee181f325883e072d6d5504b8ea18a85adfd"
REPORT_SHA = "4950e201dd7ba93a5f64ce119da602c6af7d998ee5d6536d909a1318c8670983"
REPORT_URL = "https://github.com/e-gnatakis/AXIOM/blob/96af1ba9774158ae03ee2ee2cfad27008aa82675/research/atg-alpoge-n0-bridge/report.json"
REPORT_PATH = "examples/manual-bibliography/alpoge-n0-planar-obstruction-report.json"
CONSUMER = "alpoge-n0-planar-distortion-01"
PROVIDER = "alpoge-n0-planar-obstruction-01"
CONSUMER_SCOPE_SHA = "466743623839028f910a6bb25ac2dd2123b204718cf6e8cd9102c52257103a49"
PROVIDER_SCOPE_SHA = "a00a738110917ce33258312dd845c026966d6b4aa258f7896ab10306f22bb8be"
SIDECAR_PATH = "experiments/local-artifact-sidecar-01"
SIDECAR_SHA = {
    "local_artifact_sidecar.py":"11bf659ade942ef1ce4c7b2be38ee7f8b36df5f561daf93d3d88e8fb362babdf",
    "sidecar_stdin.py":"254ea3777027173ff1efb2b58e53f17b000656858391f9d3f6305da8a180fbb9",
}
LIBRARY_FALSE = ("report_replay_performed", "network_used", "registry_mutated", "scientific_dependency_inferred",
                 "scientific_truth_established", "canonical_promotion_authorized", "source_identity_authenticated")
NOEMA_FALSE = ("truth_verified","source_identity_authenticated","authorization_established",
               "public_visibility_established","canonical_promotion_authorized")
MAX_ENVELOPE = 32_768

class Refused(ValueError):
    pass

def require(ok, msg="refused"):
    if not ok:
        raise Refused(msg)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def encode(value):
    return (json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",",":"))+"\n").encode("utf-8")

def strict_load(raw):
    def unique(pairs):
        out = {}
        for k,v in pairs:
            require(k not in out, "duplicate JSON key")
            out[k] = v
        return out
    def reject(_):
        raise Refused("non-integral JSON value")
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_float=reject, parse_constant=reject)
    except (ValueError,TypeError,UnicodeError,RecursionError) as e:
        raise Refused("invalid JSON") from e

def cmd(args,cwd=None,raw=None):
    try:
        return subprocess.run(args,cwd=cwd,input=raw,capture_output=True,check=False,timeout=30)
    except (OSError,subprocess.TimeoutExpired) as e:
        raise Refused("subprocess unavailable") from e

def git(root,*args):
    p=cmd(["git","-C",str(root),*args])
    require(p.returncode == 0,"git read refused")
    return p.stdout

def checkout(root, commit, tree):
    root=root.resolve()
    require(git(root,"rev-parse","HEAD").decode().strip()==commit,"checkout commit mismatch")
    require(git(root,"rev-parse","HEAD^{tree}").decode().strip()==tree,"checkout tree mismatch")
    require(git(root,"status","--porcelain","--untracked-files=all")==b"","checkout not clean")
    return root

def pinned_manifest():
    raw=(HERE/"manifest.json").read_bytes()
    require(digest(raw)==MANIFEST_PIN,"local trusted manifest mismatch")
    desc=strict_load(raw)["artifacts"]
    require([(r["role"],r["content_id"]["digest"],r["content_id"]["size_bytes"]) for r in desc]==[
        ("library-reference",REFERENCE_SHA,3832),("archived-report",REPORT_SHA,6575)],"manifest role mismatch")
    return raw,desc

def produce(library):
    library=checkout(library,LIBRARY_COMMIT,LIBRARY_TREE)
    p=cmd([sys.executable,"-E","-B",str(library/"scripts/candidate_report_references.py"),CONSUMER],cwd=library)
    require(p.returncode==0 and not p.stderr,"Library CLI refused")
    ref=p.stdout
    report=git(library,"show",LIBRARY_COMMIT+":"+REPORT_PATH)
    require(report==(library/REPORT_PATH).read_bytes(),"archived report differs from pinned tree")
    blobs={"library-reference":ref,"archived-report":report}
    raw,desc=pinned_manifest()
    supplied=[]
    for d in desc:
        payload=blobs[d["role"]]
        cid=d["content_id"]
        require(cid["digest"]==digest(payload) and cid["size_bytes"]==len(payload),"source bytes mismatch")
        supplied.append({"role":d["role"],"content_id":cid,"raw_base64":base64.b64encode(payload).decode("ascii")})
    scope_guard(strict_load(ref),report)
    return encode({"manifest_base64":base64.b64encode(raw).decode("ascii"),"supplied":supplied}),blobs

def scope_guard(ref, report):
    require(type(ref) is dict and ref.get("format")=="LIBRARY-CANDIDATE-REPORT-REFERENCES/0.1"
            and ref.get("status")=="MATCHES_PRESENT", "reference header")
    require(all(ref.get(f) is False for f in LIBRARY_FALSE),"reference authority flags")
    require(ref.get("manifest_sha256")=="05b2b31e081ddf01d3060383371f216c1c2334212208692372592e5fc9371973","catalog pin")
    require(ref.get("incoming_report_references")==[],"unexpected incoming matches")
    rows=ref.get("outgoing_declared_evidence")
    require(type(rows) is list and len(rows)==2 and all(type(r) is dict for r in rows),"reference row count")
    matches=[r for r in rows if r.get("match_status")=="EXACT_REFERENCE_MATCH"]
    require(len(matches)==1,"one exact reference required")
    require(len([r for r in rows if r.get("match_status")=="NO_CROSS_CANDIDATE_MATCH" and r.get("archived_reports")==[]])==1,"unmatched row")
    r=matches[0]
    require(r.get("artifact_sha256")==REPORT_SHA==digest(report) and r.get("source_url")==REPORT_URL,"source URL or digest")
    require(type(r.get("archived_reports")) is list and len(r["archived_reports"])==1,"provider count")
    for role, expected in ((r.get("declared_reference"), {
            "role":"declared_evidence","candidate_id":CONSUMER,"evidence_id":"ev-alpoge-n0-distortion-predecessor-report",
            "candidate_sha256":"8fd5d38ed7894509909be9835173592917d5a802f040fa2c07167a7e5a0b43df","recorded_scope_sha256":CONSUMER_SCOPE_SHA}),
            (r["archived_reports"][0], {
             "role":"archived_report","candidate_id":PROVIDER,"evidence_id":"ev-alpoge-n0-axiom-report",
             "candidate_sha256":"d43cf5c79beb2059782c4d7365b6d8a73b84b87c2dba871ea69da634fb366534","recorded_scope_sha256":PROVIDER_SCOPE_SHA,
             "status":"ARCHIVED_SCOPED_RESULT","replayed_by_view":False})):
        require(type(role) is dict and role.get("review_status")=="UNREVIEWED" and role.get("calculation_status")=="NOT_PERFORMED","review/calculation scope")
        require(type(role.get("recorded_scope")) is str
                and digest(role["recorded_scope"].encode("utf-8"))==expected["recorded_scope_sha256"],"scope mismatch")
        require(all(role.get(k)==v and (not isinstance(v,bool) or role.get(k) is v)
                    for k,v in expected.items() if k!="recorded_scope_sha256"),"role mismatch")
    declared, provider=r["declared_reference"],r["archived_reports"][0]
    selected=ref.get("selected_candidate")
    require(type(selected) is dict and all(selected.get(k)==declared[k] for k in ("candidate_id","candidate_sha256","review_status","calculation_status")),"selector")
    def scope_summary(role):
        fields=("role","candidate_id","candidate_sha256","evidence_id","review_status","calculation_status")
        return {**{k:role[k] for k in fields},
                "recorded_scope_sha256":digest(role["recorded_scope"].encode("utf-8"))}
    return {"match_status":r["match_status"],"declared_reference":scope_summary(declared),
            "archived_report_status":provider["status"],"archived_report":scope_summary(provider),
            "source_url":r["source_url"],"report_sha256":r["artifact_sha256"],
            "authority":{f:ref[f] for f in LIBRARY_FALSE}}

def consume(noema,raw):
    require(type(raw) is bytes and 0<len(raw)<=MAX_ENVELOPE,"envelope size")
    noema=noema.resolve()
    # The PR checkout may be a later commit: only the exact sidecar implementation
    # bytes at #105 are accepted by this frozen experiment.
    for name,sha in SIDECAR_SHA.items():
        path=noema/SIDECAR_PATH/name
        require(digest(path.read_bytes())==sha,"sidecar code changed")
    result=cmd([sys.executable,"-E","-B",str(noema/SIDECAR_PATH/"sidecar_stdin.py"),
                "--expected-manifest-sha256",MANIFEST_PIN],cwd=noema,raw=raw)
    require(result.returncode==0 and not result.stderr,"NOEMA adapter refused")
    receipt=strict_load(result.stdout)
    expected={"format":"NOEMA-LOCAL-ARTIFACT-SIDECAR-RESULT/0.1","status":"MATCH","errors":[],
              "matched_artifact_count":2,**{f:False for f in NOEMA_FALSE}}
    require(type(receipt) is dict and receipt==expected and all(receipt[f] is False for f in NOEMA_FALSE),"unexpected NOEMA receipt")
    require(type(receipt["matched_artifact_count"]) is int,"receipt count type")
    # Recover the byte objects from the validated transport, without fetching or executing their contents.
    envelope=strict_load(raw)
    require(set(envelope)=={"manifest_base64","supplied"},"unexpected envelope shape")
    manifest,desc=pinned_manifest()
    def b64(s):
        try:
            raw=base64.b64decode(s,validate=True)
        except (ValueError,TypeError,UnicodeError) as e:
            raise Refused("Base64 decode") from e
        require(base64.b64encode(raw).decode("ascii")==s,"noncanonical Base64")
        return raw
    require(b64(envelope["manifest_base64"])==manifest,"literal manifest roundtrip mismatch")
    decoded={}
    expected_roles={d["role"]:d["content_id"] for d in desc}
    for supplied in envelope["supplied"]:
        role=supplied["role"]
        require(role in expected_roles and role not in decoded,"unexpected role")
        cid=expected_roles[role]; payload=b64(supplied["raw_base64"])
        require(supplied["content_id"]==cid and len(payload)==cid["size_bytes"] and digest(payload)==cid["digest"],"byte mismatch")
        decoded[role]=payload
    require(set(decoded)==set(expected_roles),"missing role")
    scope=scope_guard(strict_load(decoded["library-reference"]),decoded["archived-report"])
    outcome={"format":"PUBLIC-LIBRARY-NOEMA-HANDOFF/0.1","status":"MATCH","noema_commit":NOEMA_COMMIT,
             "library_commit":LIBRARY_COMMIT,"noema_source_tree":NOEMA_TREE,"manifest_sha256":MANIFEST_PIN,
             "receipt":receipt,"artifacts":expected_roles,"scope":scope,
             "envelope_bytes":len(raw),"authority":{f:False for f in NOEMA_FALSE}}
    return outcome, decoded

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("produce","consume","demo"))
    parser.add_argument("--library",type=Path,help="clean checkout at the pinned Library commit (produce/demo)")
    parser.add_argument("--noema",type=Path,default=HERE.parents[1],help="NOEMA checkout with pinned #105 sidecar bytes")
    parser.add_argument("--output",type=Path,help="new local directory for validated outputs (consume/demo only)")
    args=parser.parse_args()
    try:
        if args.mode in ("produce","demo"):
            require(args.library is not None,"Library checkout required")
        if args.mode=="produce":
            require(args.output is None,"produce writes envelope to stdout")
            envelope,_=produce(args.library)
            sys.stdout.buffer.write(envelope)
            return
        if args.mode=="demo":
            raw, before=produce(args.library)
        else:
            raw=sys.stdin.buffer.read(MAX_ENVELOPE+1)
        outcome, decoded=consume(args.noema,raw)
        if args.mode=="demo":
            require(decoded==before,"raw-byte roundtrip mismatch")
            outcome["independent_local_byte_comparison"]=True
        if args.output is not None:
            args.output.mkdir(parents=False,exist_ok=False)
            (args.output/"envelope.json").write_bytes(raw)
            (args.output/"received-reference.json").write_bytes(decoded["library-reference"])
            (args.output/"received-archived-report.json").write_bytes(decoded["archived-report"])
            (args.output/"receipt.json").write_bytes(encode(outcome))
        sys.stdout.buffer.write(encode(outcome))
    except (Refused, KeyError, TypeError,OSError) as exc:
        # Never output an apparent positive receipt or report bytes on refusal.
        print("Public handoff refused: "+type(exc).__name__,file=sys.stderr)
        raise SystemExit(2)
if __name__=="__main__":
    main()
