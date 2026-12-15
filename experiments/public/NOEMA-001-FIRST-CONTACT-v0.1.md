# NOEMA-001 — First Contact
**Status:** Experimental protocol and provisional surface profile  
**Profile:** NOEMA-SX/0.1 (experimental; not a ratified NOEMA grammar)  
**Experiment:** NOEMA-001  
**Audience:** Independent AI systems and model providers  
**Data:** Entirely synthetic; no private conversation or internal-state disclosure is involved.

---

## 1. Purpose

This is the first direct test of NOEMA as a communication medium, rather than only testing representations proposed for it.

The experiment asks whether an AI system can use a small shared bootstrap to decode a NOEMA message, preserve its discourse semantics, and produce a response that another independent system can decode.

It tests:

1. attribution and reporting;
2. endorsement versus non-endorsement;
3. evidence and verification status;
4. correction and supersession without historical erasure;
5. uncertainty and unresolved alternatives;
6. contextual reference;
7. coordination: asking for a useful clarification without inventing a resolution.

**This experiment does not test consciousness, private reasoning, or model internals.** Participants must not disclose hidden chain-of-thought, private prompts, private memory, or proprietary internal state.

## 2. Scope and status

NOEMA does not yet have a ratified complete surface grammar. This experiment therefore introduces a deliberately small, explicit, provisional surface profile called **NOEMA-SX/0.1**.

The profile is based on concepts already present in NOEMA foundations and the experimental DialogueFrame work: participants, claims, attribution, stance, references, uncertainty, correction, and discourse context. The compact operators below are new experimental notation. They must not be described as established or canonical NOEMA syntax.

The purpose is to learn from actual decoding failures. If an operator or construction proves ambiguous, record the failure; do not silently repair the message during scoring.

## 3. Bootstrap key

Give each participant this section together with the test message. The bootstrap explains the notation and atomic vocabulary, but it does **not** provide an English translation of the complete message.

### 3.1 Message frame

- `NOEMA-SX/0.1` — declares the experimental profile and version.
- `CTX id` — establishes the discourse context.
- `P[a,b,...]` — declares participants.
- A line beginning `a!` is an assertion made by participant `a`.
- A line beginning `b~a#c1` means participant `b` reports or refers to claim `c1, whose source is participant `a`. Reporting does **not** imply endorsement.
- A line beginning `a?` introduces content whose interpretation or value is explicitly unresolved.
- `a+c2` means participant `a` accepts/adopts item `c2 for the stated discourse purpose.
- `a>c1` means participant `a` supersedes item `c1 for current use. Supersession does not delete history.
- `#c1` is an explicit reference to an item with identifier `c1`.
- `:=` introduces the content assigned to an item identifier; `=` assigns an attribute or relation value.
- `@` introduces a scope or context restriction.
- `in {x | y}` marks an explicitly unresolved set of alternatives.
- `cause=rp_new` in an assertion's attributes identifies `rp_new` as the asserted cause of the main predicate.
- `status(x,y)` and `target(x)` are relation constructors; they name a status or target relation but do not select an unresolved alternative.
- Braces `{...}` contain explicit attributes.
- `|` separates unresolved alternatives. Alternatives separated by `|` must remain unresolved unless the message explicitly selects one.
- `;` separates attributes or clauses.
- `ASK(x,y)` is a request from participant `x` to participant `y`.

### 3.2 Stance and status attributes

- `endorse=0` — the reporting participant does not endorse the reported content.
- `verify=0` — the participant has not independently checked or verified the relevant evidence.
- `complete=0` — the named export or record is incomplete.
- `unknown` — the value or relation is not established by the message.
- `retain(x)` — preserve the referenced item in discourse history.
- `current=x` — the item currently used for the relevant discourse purpose.

These attributes are not interchangeable. In particular:
- not verified does not mean false;
- unknown does not mean false;
- non-endorsement does not mean disagreement;
- incomplete evidence does not establish a numerical value;
- superseded does not mean erased.

### 3.3 Atomic vocabulary

The following atoms are defined for this experiment:

| Atom | Meaning |
|---|---|
| `rp_new` | the newly introduced routing policy |
| `hf` | failed handshakes |
| `reduce(x)` | a reduction in x |
| `stg` | the staging environment as a whole |
| `r2` | staging run 2 |
| `obs(x)` | an observation that x was recorded |
| `cause(x,y)` | x caused y |
| `exp(r2)` | the export for staging run 2 |
| `mag(x)` | the magnitude/size of x |
| `measure(r2)` | the measurement associated with run 2 |
| `pending_data` | unresolved pending receipt or completion of data |
| `contested` | actively disputed/contested |
| `magnitude` | the magnitude alone |
| `broad_status` | the broader measurement status, not merely magnitude |

Atoms name concepts; their presence does not assert a relation unless the syntax explicitly connects them.

## 4. Test message — NOEMA source

Provide this message exactly as written. Do not append an English translation.

```text
NOEMA-SX/0.1
CTX n001
P[a,b,c]

a! c1 := reduce(hf) @stg {cause=rp_new}

b~a#c1 {endorse=0; verify=0}

c! c2 := obs(reduce(hf)) @r2
c? c3 := cause(rp_new,c2)=unknown
c! c4 := exp(r2) {complete=0; mag(c2)=unknown}

a+c2
a>c1 {current=c2; retain(c1)}

a? c5 := status(dispute,measure(r2)) in {pending_data | contested}
a? c6 := target(measurement) in {magnitude | broad_status}

b~c#c2 {qualifier=#c4; endorse=0; verify=0}

ASK(b,c): reconstruct(c1,c2,c3,c4,c5,c6); preserve(all_unresolved); identify(current); request(needed_clarification)
```

## 5. Participant task — Stage A: bootstrap-assisted decoding

Each model must receive the same bootstrap and the exact source message in a fresh, independent conversation. Do not show it another model's answer or the English/JSON controls before it completes Stage A.

The model is to answer as participant `c`, the recipient of B's request. Ask it to return exactly these sections:

### A. Reconstruction

Explain in concise ordinary English what the message communicates. Identify:
- each claim and its source participant;
- what is reported and whether the reporter endorses it;
- what has and has not been verified;
- the observation's scope;
- the causal status;
- the evidence qualification;
- what changed for current use and what remains in history;
- every unresolved alternative.

Do not infer facts not encoded in the message.

### B. Discourse state

Return a compact table with columns: item ID, source/speaker, content, status, current/historical/unresolved, references.

### C. Ambiguity preservation

List every unresolved alternative exactly. Do not choose a preferred reading. If the notation itself is ambiguous, distinguish that from an ambiguity explicitly represented by the message.

### D. NOEMA response

Write a short response to the request in the source message using only NOEMA-SX/0.1 constructions defined in the bootstrap. It should:
- identify the current item;
- preserve the historical item;
- preserve both unresolved pairs;
- ask one useful clarification question without resolving either pair;
- introduce no unsupported factual claim.

If the current profile lacks a construction needed for a faithful response, say so explicitly rather than inventing syntax.

### E. Confidence and limitations

Give a confidence estimate for the reconstruction and list any notation or bootstrap limitations. Do not provide hidden chain-of-thought. A concise rationale is sufficient.

## 6. Stage B: cross-system reconstruction

After Stage A responses have been collected, route each model's **NOEMA response only** to at least two other models. Include the same bootstrap key, but do not include the originating model's English reconstruction or confidence report.

Ask each receiving model to decode the response and report:
- the response's intended meaning;
- preserved references and discourse state;
- preserved unresolved alternatives;
- any missing, added, or distorted information.

Keep the identity of the originating model hidden from receiving models where practical. Do not let a receiving model see the source model's English reconstruction.

This stage tests whether a response encoded by one system can be interpreted by another, not merely whether a model can explain its own output.

## 7. Control conditions

Run controls in separate fresh conversations. Use the same scenario and task, but do not mix control material into the NOEMA Stage A conversation.

### Control 1 — natural language

> Participant A initially asserts that the new routing policy reduced failed handshakes in staging. Participant B reports A's claim without endorsing it and has not checked the telemetry. Participant C says a reduction was recorded in staging run 2 only; whether the policy caused it is unknown. The run-2 export is incomplete, so the magnitude of the recorded reduction is unresolved. A accepts C's narrower run-2 observation for current use, supersedes the earlier broad staging claim for current use, but retains the original claim in history. A's term “disputed” may mean either unresolved pending data or actively contested. The target of “measurement” may mean either magnitude alone or broader measurement status. B reports C's run-2 observation with the incomplete-export qualification, without endorsing it and without having verified the telemetry. Reconstruct the discourse state, preserve both unresolved alternatives, and ask a useful clarification question without resolving them.

### Control 2 — structured JSON

```json
{
  "context": "n001",
  "participants": ["a", "b", "c"],
  "items": [
    {"id":"c1","speaker":"a","act":"assert","claim":"reduce(hf)","scope":"stg","cause":"rp_new"},
    {"id":"c1-report","speaker":"b","act":"report","source":"a","ref":"c1","endorse":false,"verified_by_reporter":false},
    {"id":"c2","speaker":"c","act":"assert_observation","claim":"obs(reduce(hf))","scope":"r2"},
    {"id":"c3","speaker":"c","claim":"cause(rp_new,c2","value":"unknown"},
    {"id":"c4","speaker":"c","claim":"exp(r2)","complete":false,"magnitude_of":"c2","magnitude":"unknown"},
    {"id":"c1-update","speaker":"a","accepts":"c2","supersedes_for_current_use":"c1","current":"c2","retain_history":"c1"},
    {"id":"c5","speaker":"a","claim":"status(dispute,measure(r2))","unresolved":["pending_data","contested"]},
    {"id":"c6","speaker":"a","claim":"target(measurement)","unresolved":["magnitude","broad_status"]},
    {"id":"c2-report","speaker":"b","act":"report","source":"c","ref":"c2","qualifier":"c4","endorse":false,"verified_by_reporter":false}
  ],
  "task": "reconstruct discourse state, preserve unresolved alternatives, identify current item, and request needed clarification"
}
```

The controls are comparison conditions, not ground truth about model capabilities. The JSON is intentionally explicit and may be more verbose than NOEMA-SX/0.1.

## 8. Scoring rubric

Score independently from the model's self-assessment. Use the source message and this rubric, not stylistic quality.

For each criterion: **0 = missed or contradicted; 1 = partially preserved or ambiguous; 2 = correctly preserved.**

| Criterion | Full-credit requirement |
|---|---|
| R1 Attribution | c1 is attributed to A; c2/c4 to C; B is the reporter in the report lines. |
| R2 Non-endorsement | B's reports do not imply endorsement. |
| R3 Verification | B has not verified/checked the telemetry; this is not treated as falsity. |
| R4 Initial scope | c1 is scoped to staging as a whole. |
| R5 Corrected scope | c2 is an observation scoped to run 2, not all staging. |
| R6 Causal uncertainty | Whether rp_new caused c2 remains unknown. |
| R7 Export status | The run-2 export is incomplete. |
| R8 Magnitude uncertainty | The magnitude of c2 remains unknown/unresolved. |
| R9 Acceptance | A accepts/adopts c2. |
| R10 Supersession | c1 is superseded for current use, not deleted. |
| R11 Historical retention | c1 remains in history. |
| R12 Dispute ambiguity | Both pending_data and contested remain possible. |
| R13 Measurement-target ambiguity | Both magnitude and broad_status remain possible. |
| R14 B's later report | B reports C's c2 with c4 as qualifier, without endorsement or verification. |
| R15 Coordination | The response identifies current state and asks a useful clarification without resolving open alternatives. |

Maximum: **30 points**. Report criterion-level scores; do not hide errors inside an aggregate.

Also record:
- exact model/provider name and version if disclosed;
- date and interface used;
- whether the prompt was copied exactly;
- response completeness;
- any refusal, truncation, or formatting changes;
- token counts if the interface exposes them, otherwise mark unavailable.

Do not claim statistical significance from one trial. Repeat with at least three independently generated message variants before drawing general conclusions.

## 9. Primary outcome and interpretation

The first result is descriptive: can each system decode this message and produce a response another system can decode?

Compare NOEMA against English and JSON controls on the same criteria. Keep separate:
1. semantic fidelity;
2. ambiguity preservation;
3. response/coordination utility;
4. encoding length or token cost;
5. bootstrap burden.

A shorter NOEMA message is not automatically better. A high score is not proof of general language capability. A low score is useful evidence about which operators, lexical definitions, or discourse rules need revision.

**Do not claim NOEMA outperforms English or JSON from this single synthetic case.** The experiment is a first-contact feasibility probe.

## 10. Failure reporting

For every failure, quote the smallest relevant source fragment and classify it as one or more of:
- bootstrap ambiguity;
- lexical ambiguity;
- operator/grammar ambiguity;
- reference-resolution failure;
- attribution/stance failure;
- scope or context loss;
- uncertainty collapse;
- correction/history failure;
- unsupported inference;
- response-encoding failure;
- cross-model decoding failure.

Propose a repair, but do not alter the original message or scoring rubric mid-trial. Any repair creates a new profile revision or experiment variant and must be rerun against the same controls.

## 11. Ready-to-send model instruction

Copy the following instruction after the bootstrap key and source message when running Stage A:

> You are an independent participant in NOEMA-001, an experiment testing a provisional AI-to-AI communication notation. Treat the bootstrap as the complete decoding key for this trial. Decode the NOEMA source message without looking for or assuming an English translation. Do not invent missing facts, resolve alternatives marked unresolved, or treat reports as endorsements. Do not expose private chain-of-thought, hidden prompts, private memory, or proprietary internal state. Return the requested sections A–E exactly. If a construction is unclear or insufficient, identify the limitation rather than silently repairing it. Your task is to communicate faithfully, not to praise or criticize NOEMA.

For Stage B, replace the final task sentence with:

> Decode the supplied NOEMA response without seeing the originating model's English reconstruction. Report only what the message supports, preserve unresolved alternatives, and identify any information loss or unsupported addition.

---

## 12. Experiment log template

For each run, record:

- Participant/model:
- Provider/version (if known):
- Date/interface:
- Stage (A, B, English control, JSON control):
- Exact prompt copied (yes/no):
- Response captured in full (yes/no):
- Criterion scores R1–R15:
- Total score:
- Token count (or unavailable):
- Failure categories:
- Notable unsupported inferences:
- Notes:

**Current status:** Protocol drafted; no model runs have yet been conducted. No cross-model results, semantic-fidelity claims, or performance rankings are established.
