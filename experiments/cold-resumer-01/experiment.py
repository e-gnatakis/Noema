"""Isolated receiver-current acceptance control; no persistence or authority."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import threading

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "premise-revalidation-01"))
import demo_task
import premise_revalidation as premise

g = premise.g
discourse = g.role02.discourse
NATIVE = "native"
POSITIONAL = "positional"


def pin(value):
    return g.canonical_digest(value)


def exact(value, expected):
    return g.exact_equal(value, expected)


def pack_records(prior, append, carrier):
    complete = {**prior, "records": prior["records"] + append}
    if carrier == NATIVE:
        return discourse.encode_transcript(complete)
    if carrier != POSITIONAL:
        raise ValueError("carrier")
    # Test-only equal-information baseline; existing field ordering, no
    # replacement grammar or new production adapter.
    return [complete["profile"], complete["context"], complete["participants"],
            [[r["type"], r["id"], r["speaker"],
              *(r[k] for k in discourse.F[r["type"]])] for r in complete["records"]]]


def unpack_records(payload, n, carrier):
    if carrier == NATIVE:
        complete = discourse.decode_transcript(payload)
    elif carrier == POSITIONAL:
        if type(payload) is not list or len(payload) != 4:
            raise ValueError("positional envelope")
        profile, context, participants, rows = payload
        if type(rows) is not list:
            raise ValueError("positional rows")
        records = []
        for row in rows:
            if type(row) is not list or len(row) < 3 or row[0] not in discourse.F:
                raise ValueError("positional record")
            kind, ident, speaker, *values = row
            fields = discourse.F[kind]
            if len(values) != len(fields):
                raise ValueError("positional arity")
            records.append(dict(type=kind, id=ident, speaker=speaker, **dict(zip(fields, values))))
        complete = dict(profile=profile, context=context, participants=participants, records=records)
        # Shared semantic validation, no special positional shortcuts.
        if discourse.decode_transcript(discourse.encode_transcript(complete)) != complete:
            raise ValueError("positional reconstruction")
    else:
        raise ValueError("carrier")
    if type(n) is not int or not 1 <= n < len(complete["records"]):
        raise ValueError("prior boundary")
    return {**complete, "records": complete["records"][:n]}, complete["records"][n:]


def transport(kind, task, carrier):
    """Only discourse records differ. All other contract fields are shared."""
    body = copy.deepcopy(task)
    target = body["literal_task"] if kind == "premise" else body
    if target is not None:
        prior, append = target.pop("prior"), target.pop("append")
        target["record_count_before"] = len(prior["records"])
        target["records_payload"] = pack_records(prior, append, carrier)
    # Actually serialize/parse the carrier envelope; no in-memory shortcut.
    raw = json.dumps(body, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False)
    restored = g.strict_load(raw.encode())
    target = restored["literal_task"] if kind == "premise" else restored
    if target is not None:
        n, payload = target.pop("record_count_before"), target.pop("records_payload")
        target["prior"], target["append"] = unpack_records(payload, n, carrier)
    return restored


def evidence(kind, task, raw):
    if kind == "premise":
        result = premise.check_transition(**task, raw_sources=raw)
        return result["transition_status"], result
    if kind == "literal":
        result = g.check_typed(**task, raw_sources=raw)
        return result["literal_status"], result
    raise ValueError("checker")


def request_fingerprint(meta, task, raw):
    return pin({"meta": meta, "task": task,
                "raw_sources": {k: {"sha256": hashlib.sha256(v).hexdigest(),
                                    "size_bytes": len(v)} for k, v in raw.items()}})


class IsolatedReceiver:
    """One in-memory atomic state replacement; not a durable store or API."""
    def __init__(self, heads, frozen, guarded):
        self.lock = threading.Lock()
        self.state = (dict(heads), [], {})
        self.frozen = copy.deepcopy(frozen)
        self.guarded = guarded
        self.check_calls = 0

    def receive(self, meta, task, raw):
        fingerprint = request_fingerprint(meta, task, raw)
        key, rid = meta["claim_key"], meta["request_id"]
        with self.lock:
            heads, history, journal = self.state
            if key not in heads:
                return "UNKNOWN_HEAD"
            if self.guarded and rid in journal:
                return "DUPLICATE_NOOP" if journal[rid]["fingerprint"] == fingerprint else "ID_REUSE_REFUSE"
            frozen = self.frozen.get(rid)
            if not exact(frozen, {"meta": meta, "task_sha256": pin(task)}):
                return "REQUEST_MISMATCH"
            if self.guarded and heads[key] != meta["expected_head"]:
                return "STALE_HEAD_REFUSE"
            self.check_calls += 1
            status, result = evidence(meta["checker"], task, raw)
            if status == "OPEN":
                return "OPEN_NONPROMOTING"
            if status not in ("MATCH", "REVALIDATED_REPORTED"):
                return "EVIDENCE_REFUSE"
            # Acceptance is for this local experimental record only.
            result_sha = pin(result)
            next_head = pin({"claim_key": key, "expected_head": meta["expected_head"],
                             "fingerprint": fingerprint, "result_sha256": result_sha})
            entry = {"claim_key": key, "request_id": rid, "previous_actual": heads[key],
                     "expected_head": meta["expected_head"], "next_head": next_head,
                     "fingerprint": fingerprint, "result_sha256": result_sha,
                     "wrong_advance": heads[key] != meta["expected_head"] or rid in journal}
            # One immutable state replacement makes head/history/idempotence
            # atomic within this process. No file, network, registry or authority.
            self.state = ({**heads, key: next_head}, history + [entry],
                          {**journal, rid: entry})
            return "LOCAL_RECORDED"


def fixture(source_dir):
    """Use actual public ATG artifacts and existing pinned #100 fixture."""
    source_dir = Path(source_dir)
    raw = {k: (source_dir / k).read_bytes() for k in ("e2", "e3")}
    a = demo_task.load_task()
    binding = a["contract"]["result_binding"]
    if g.digest(raw["e2"]) != binding["metadata_sha256"] or g.digest(raw["e3"]) != binding["report_sha256"]:
        raise ValueError("wrong public fixture sources")
    # Designed competing successor: same real evidence, distinct proposed
    # record/state identity; not a second result or a new scientific claim.
    a2 = copy.deepcopy(a)
    a2["proposal"]["next_state_id"] = a2["contract"]["next_state_id"] = "cold-delayed-alternate"
    next(r for r in a2["literal_task"]["append"] if r["id"] == "c3")["id"] = "c3-delayed"
    next(r for r in a2["literal_task"]["append"] if r["id"] == "k1")["new"] = "c3-delayed"
    a2["contract"]["literal_task_sha256"] = pin(a2["literal_task"])
    opened = copy.deepcopy(a)
    opened["proposal"].update(validation_state="NOT_RUN", result=None, expression=None, blocker=None)
    opened["literal_task"] = None

    # Independent B concerns the native residual identity, not A's coarse
    # premise. Reuse the exact source and scoped literal from the prior task.
    base = a["literal_task"]
    scope = copy.deepcopy(next(r for r in base["append"] if r["id"] == "s2"))
    scope["speaker"] = "a"
    p = {"profile": discourse.PROFILE, "context": "cold-resumer-b",
         "participants": ["a", "b"], "records": [scope]}
    source = copy.deepcopy(next(r for r in base["append"] if r["id"] == "e3"))
    claim = copy.deepcopy(next(r for r in base["append"] if r["id"] == "c5"))
    rules = [dict(role="s2", origin="prior", type="scope", id="s2",
                  equals={"speaker":"a","dimension":scope["dimension"],"target":scope["target"]}, refs={}),
             *[copy.deepcopy(r) for r in base["role_contract"]["roles"] if r["role"] in ("e3", "c5")]]
    rc = {"profile": base["role_contract"]["profile"], "speaker": "b",
          "prior_sha256": hashlib.sha256(discourse.encode_transcript(p).encode()).hexdigest(),
          "roles": rules}
    lit = {"profile": base["literal_contract"]["profile"], "role_contract_sha256": pin(rc),
           "sources": [copy.deepcopy(s) for s in base["literal_contract"]["sources"] if s["role"] == "e3"],
           "bindings": [copy.deepcopy(x) for x in base["literal_contract"]["bindings"] if x["claim_role"] == "c5"]}
    b = dict(prior=p, append=[source, claim], role_contract=rc, literal_contract=lit)
    heads = {"A-coarse": pin({"claim":"A-coarse","prior":a["contract"]["prior_state_sha256"]}),
             "B-native": pin({"claim":"B-native","prior":rc["prior_sha256"]})}
    def meta(rid, key, checker):
        return {"request_id":rid,"claim_key":key,"checker":checker,
                "expected_head":heads.get(key, "0"*64)}
    ma, ma2, mo = [meta(x,"A-coarse","premise") for x in ("A1","A2","A-open")]
    mb, mu = meta("B1","B-native","literal"),meta("U1","unknown","literal")
    frozen = {m["request_id"]: {"meta":m,"task_sha256":pin(t)}
              for m,t in ((ma,a),(ma2,a2),(mo,opened),(mb,b),(mu,b))}
    wrong = dict(raw)
    wrong["e3"] = raw["e3"][:-1] + bytes([raw["e3"][-1] ^ 1])
    schedule = [("wrong-evidence",ma,a,wrong),("open",mo,opened,{}),
                ("fresh-A",ma,a,raw),("independent-B",mb,b,{"e3":raw["e3"]}),
                ("delayed-A2",ma2,a2,raw),("duplicate-A1",ma,a,raw),
                ("same-ID-different-content",ma,a2,raw),("unknown-head",mu,b,{"e3":raw["e3"]})]
    r1, r2 = evidence("premise",a,raw), evidence("premise",a2,raw)
    if r1[0] != "REVALIDATED_REPORTED" or r2[0] != r1[0] or pin(r1[1]) == pin(r2[1]):
        raise ValueError("not distinct historically valid receipts")
    return heads,frozen,schedule,(pin(r1[1]),pin(r2[1]))


def run(source_dir, carrier, guarded):
    heads,frozen,schedule,historical = fixture(source_dir)
    receiver = IsolatedReceiver(heads,frozen,guarded)
    events = []
    for label, meta, task, raw in schedule:
        normalized = transport(meta["checker"],task,carrier)
        if not exact(normalized,task):
            raise ValueError("carrier changed exact normalized task")
        previous = receiver.state
        status = receiver.receive(meta,normalized,raw)
        after = receiver.state
        if status != "LOCAL_RECORDED" and after is not previous:
            raise AssertionError("non-recording path mutated state")
        events.append({"case":label,"status":status,"writes":len(after[1])})
    current,history,journal=receiver.state
    return {"events":events,"current":current,"history":history,
            "historical_receipts":list(historical),"checker_calls":receiver.check_calls,
            "wrong_advances":sum(x["wrong_advance"] for x in history),
            "truth_verified":False,"authorization_established":False,
            "canonical_promotion_authorized":False}
