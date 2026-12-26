# NOEMA-DEPENDENCY-GUARD-DECISIONS/0.1 (experimental)

## Purpose and non-purpose

Real005 showed that putting the entire deterministic guard report into an already competent receiver's task adds application bytes without changing its answer in that one matched task. This separate optional projection transmits **decision overrides only** when the receiver already has the exact canonical prior digest and its raw dependency-state mapping. The complete guard report remains unchanged and is the diagnostic/audit output. This projection does not preserve supporting-claim IDs, conflict IDs, context metadata, prior records or report provenance. It does not authenticate a sender, establish absence of other conflict, justify scientific truth or confer authority.

## Wire

An exact canonical UTF-8 ASCII JSON array:

```json
["NOEMA-DEPENDENCY-GUARD-DECISIONS/0.1","0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",["dB","dResolved"]]
```

The example digest is illustrative, not an actual prior. The three elements are exactly:

1. Literal profile string `NOEMA-DEPENDENCY-GUARD-DECISIONS/0.1`.
2. Exact lowercase 64 ASCII hex characters, SHA-256 of the UTF-8 canonical native prior transcript, with no trailing newline. This is the existing full guard report's `canonical_wire_sha256`.
3. Array of 0–128 distinct dependency identifier strings matching `[A-Za-z][A-Za-z0-9_-]{0,63}`, strictly ascending ASCII lexicographic order (case-sensitive). These are **only** the IDs with guarded_state `blocked_live_conflict`.

No whitespace, trailing newline, extra elements, escape aliases, duplicate IDs, alternate profile, uppercase hash, or other JSON types are permitted. JSON canonical encoding is ASCII with comma and colon separators and no spaces, equivalent to Python `json.dumps(value, ensure_ascii=True, separators=(",",":"))` for this restricted array. All Python textual API arguments (including raw, expected_digest, and wire) are str, not bytes or other types. Malformed UTF-8 bytes are rejected at the CLI decoding boundary; a Python str with a lone surrogate is invalid. Wire string limit 9,000 encoded bytes; reject malformed UTF-8/Unicode, malformed JSON, over-limit, and noncanonical inputs, including semantically equivalent escaped identifiers or whitespace.

## Operations

- `project(raw)`: Run the existing full guard evaluation on the exact canonical supported native `NOEMA-DISCOURSE/0.4` or `/0.5` transcript. Emit the canonical array above with the exact report digest and sorted IDs whose full guard decision is blocked. Reject invalid/unsupported transcripts exactly as the full guard does.
- `apply(expected_digest, known_raw_states, wire)`: `expected_digest` must be the independently known exact lowercase SHA-256 pin of that prior. `known_raw_states` is an already-known in-memory dictionary with 0–128 dependency IDs (same identifier grammar) and each value exactly `met`, `unmet` or `unknown`; no other type/field is accepted. It is not parsed from an untrusted JSON object here. Decode/validate the canonical array; require wire hash equals expected digest. Every blocked ID must exist in the known raw mapping and its raw state must be `met`. Copy the raw states to a new result mapping, replacing only listed IDs by `blocked_live_conflict`; leave all others unchanged. Never mutate the input. Return exactly:

```json
{"profile":"NOEMA-DEPENDENCY-GUARD-DECISIONS/0.1","canonical_wire_sha256":"0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef","guarded_states":{"dA":"met","dB":"blocked_live_conflict","dU":"unknown"},"policy_satisfied":{"dA":true,"dB":false,"dU":false},"authorization_established":false}
```

Result maps contain exactly the same keys as the supplied raw map, no added or dropped dependencies; policy_satisfied is true iff computed label equals met. Mapping order has no semantic significance. A valid claimed projection can omit a true block or falsely list another met ID: apply checks syntax, binding and consistency with the supplied raw labels only. The caller must obtain the expected digest and raw labels independently; no cryptographic signature or proof of policy completeness is provided by apply.
- `replay(raw, wire)`: Independently rerun the full guard on the exact canonical supported prior transcript; recreate its exact canonical projection and require byte-for-byte equality with supplied wire. Return the same label result as apply, using the digest/raw map of the freshly computed full report. This rejects coherent but false additions or omissions even if supplied digest is correct. Replay establishes correspondence to this local deterministic policy on selected input, not source authenticity or underlying truth.

Invalid arguments raise ValueError and emit no partial result. The old guard API, wire profiles and output remain unchanged. No implicit default guard adoption.

## CLI (optional separate entry point)

`python guard_projection_cli.py project` reads one native prior transcript from stdin and writes one canonical JSON array plus LF to stdout.

`python guard_projection_cli.py replay --projection-file PATH` reads native prior from stdin and the supplied local projection file, checks exact local replay and writes the compact reconstructed JSON result plus LF. Canonical transcript and projection inputs may have one final LF as CLI transport delimiter only; no extra whitespace or delimiters. Bounds are prior guard MAX_TRANSCRIPT and projection 9,000 bytes (plus one LF); invalid UTF-8, unavailable file, oversized or malformed input returns exit 2, empty stdout, one fixed diagnostic line without raw content or traceback. No source URL opens, network or filesystem writes.

## Acceptance

Independent preimplementation cases cover zero/one/multiple blocked dependencies, raw unmet/unknown, direct and resolved question dependencies, live vs historical conflicts, stale/uncertain support, /0.4 and /0.5, malformed/unknown/duplicate/unordered/non-met override IDs, digest mismatch, malformed Unicode/size and canonical representation, raw-map type/bounds, and coherent false additions/omissions which apply may accept but replay rejects. Existing full guard vectors and original byte output remain unchanged.

Report actual previous Real005 application bytes unchanged. Any replacement of the full machine report in the preserved prompts is explicitly a counterfactual application-byte comparison with a sufficient recipient legend and identical compact format for the three representations, not a model trial or measured fidelity change.
