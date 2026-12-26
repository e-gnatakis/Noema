# NOEMA-PARALLEL-APPEND/0.1 (experimental)

## Purpose

Real006 used an explicit trial-only combination of two independently produced native appends to one exact common prior, then downstream review. The separate public branch envelope allows a caller to perform this bounded native operation on arbitrary supported ledgers without tacit merging or ordering. This is not a distributed consensus protocol, CRDT, automatic conflict resolver, identity proof, authority check, or source verification.

## Supported prior and packet

The prior is an exact canonical UTF-8 native `NOEMA-DISCOURSE/0.4` or `/0.5` transcript, valid under the corresponding existing decoder. All API textual arguments are Python str (not bytes/other types). No trailing newline or normalization is permitted at the API boundary. Earlier and unknown profiles are unsupported by this interface, and their codecs remain unchanged.

A branch packet is a canonical JSON array of five string elements:

```json
["NOEMA-PARALLEL-APPEND/0.1","0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef","branch-a","a","(claim c2 a Author reported s1 certain (fact ready build affirm) (evidence e1))"]
```

- Literal profile.
- Exact lowercase 64 ASCII hex SHA-256 of the UTF-8 canonical prior, without trailing LF. Example digest above is illustrative.
- Branch identifier, matching `[A-Za-z][A-Za-z0-9_-]{0,63}`. Branch IDs exist in their own packet namespace.
- Declared speaker, same identifier grammar; must be a participant already declared in the exact prior. Every appended record must use this speaker. Attributed actor remains separately represented by the native record; no identity or permission is inferred.
- Nonempty exact native append text (one or more complete native record lines, no hello header, no trailing LF). Preserve exact append bytes, including meaningful native record order. Appends independently reference only the original prior and earlier records in that same append.

Canonical envelope encoding is compact UTF-8 JSON with no whitespace outside strings; exactly equivalent to Python `json.dumps(value, ensure_ascii=False, separators=(",",":"))` for this restricted array. No alternate escapes for otherwise literal characters, trailing newline, extra values, malformed Unicode or wrong type. Embedded native LF is encoded as the canonical JSON string escape. No Unicode normalization.

Bounds: prior and combined native transcript use the existing native MAX_TRANSCRIPT (2,113,665 UTF-8 bytes) and native frame/record limits. Append byte limit MAX_TRANSCRIPT; envelope byte limit `2*MAX_TRANSCRIPT+1024`; 1–16 packets in a merge; total envelope-byte limit `2*MAX_TRANSCRIPT+16*1024`. Fail closed on malformed Unicode/UTF-8 or resource/size violations. For Python API, lone surrogate is invalid; CLI byte decoder rejects invalid UTF-8.

## Operations

### prepare(prior, branch_id, speaker, append)

Validate exact prior and its native profile; validate identifier/speaker shape and append type/bounds. Validate `prior + "\n" + append` using the exact same native decoder. Require all appended records have the declared speaker and that speaker is a declared participant of the prior; no record can be auto-filled. Return the canonical envelope string containing the exact prior digest, identifiers and exact append. No side effects or authority.

### merge(prior, packets)

Require a list of 1–16 packets in caller-provided order. Validate exact prior once. For each packet in that order:

1. Validate canonical envelope syntax, bounds, profile, exact prior digest match, declared speaker in prior.
2. Reject a duplicate branch identifier.
3. Independently validate the appended native records against the **same original prior** and declared speaker. Do not validate a branch against a prior already extended by another branch.
4. Reject any appended record ID already introduced by another branch; IDs already in the original prior are rejected by independent branch decode.
5. Preserve each packet/append digest and record ID order, enforce cumulative byte bounds.

Concatenate `prior + "\n" + append_1 + "\n" + append_2 ...` in exact caller order. Run the existing native decoder and state inspector on that combined wire. An individually valid packet pair can still be invalid together (e.g. twice answering the same open question, twice correcting the same prior active claim, duplicate source URL or conflict pair). Reject the combined invalid transcript; never automatically reorder, retry, deduplicate, drop, correct, rename, choose latest, insert a missing conflict or resolve a question. Any successful result is for the explicit provided order only.

The successful return object has exactly these fields:

- `profile`: literal parallel-append profile.
- `prior_sha256`: exact original prior SHA-256.
- `branches`: ordered list of objects with exactly `branch_id`, `speaker`, `packet_sha256`, `append_sha256`, `record_ids` (new IDs in actual native order).
- `merged_wire`: exact canonical concatenated native transcript, no LF appended.
- `merged_sha256`: SHA-256 of those exact native bytes.
- `normalized`: the existing native decoder's exact normalized records.
- `state`: the existing native inspector's exact ledger-state object.
- `authorization_established`: false.

All digests are byte hashes, not signatures. No partial result on failure. Shape or validity of combined ledger does not establish evidence truth, sender authenticity or authorization. The standalone optional dependency guard remains separate and can be evaluated on the returned native wire if explicitly requested.

## Failure codes

Raise `BranchError` (subclass of ValueError) with a fixed `code` string, no raw content. Process prior first; then input/packet shape and size, canonical syntax, exact digest, known speaker, duplicate branch ID, independent native branch validity, appended ID collision, cumulative bounds, combined native validity. If more than one condition fails, first reached condition determines code. Single-issue conformance cases use:

- `BAD_PRIOR`: invalid, unsupported or noncanonical prior (prior size exceeding native bound also counts as BAD_PRIOR).
- `BAD_PACKET`: invalid envelope/profile/identifier/text type or shape, unknown speaker, empty append, noncanonical syntax, malformed Unicode; list type invalid or zero packets.
- `PRIOR_MISMATCH`: packet has a valid but different prior digest.
- `BRANCH_DUPLICATE`: duplicate branch ID or appended record ID across branches.
- `BRANCH_INVALID`: independently invalid native append or declared-speaker mismatch in appended records.
- `COMBINED_INVALID`: separately valid branches fail jointly under explicitly requested order.
- `LIMIT`: packet/append size, branch count >16, total envelope bytes or combined native byte size exceed given bounds. Existing native decoder record/frame limits within individual appends count as BRANCH_INVALID; combined native decoder record/frame limits count as COMBINED_INVALID.

## CLI (optional separate entry point)

- `python parallel_cli.py prepare --prior-file PATH --branch-id ID --speaker SPEAKER`: read append from stdin, prior from explicitly selected local file, return canonical packet plus one LF.
- `python parallel_cli.py merge --prior-file PATH --packet-file PATH [--packet-file PATH ...]`: read files in user-selected argument order, return successful result compact UTF-8 JSON plus LF.

Each CLI input may have one final LF as transport delimiter only; no extra whitespace. File/text/packet size bounds enforced before excessive reads; reject invalid UTF-8, unavailable file and malformed inputs with exit 2, empty stdout, one fixed diagnostic line containing only failure code (I/O/transport decode failure: BAD_PACKET). No external URL reads, network, implicit file access or writes. Old profiles unchanged.

## Acceptance

Before implementation independently author exact positive and rejected cases, including /0.4 and /0.5, exact Unicode bytes, explicit order permutations, one-order-valid/other-order-invalid semantics, same-question or same-old correction conflicts, duplicate sources/conflict pairs, cross-branch forward references, disjoint IDs, packet mismatch/malformed syntax and limits. Expected native wire/IDs/digests manually derived; old native codec may provide reference normalized state after authoring. Adversarial review must verify independently valid branches may jointly fail and never return partial output. Replay actual preserved Real006 parallel native branches offline with exact resulting ledger and branch digest; no new model trial or performance claim. Full previous codec bytes unchanged.
