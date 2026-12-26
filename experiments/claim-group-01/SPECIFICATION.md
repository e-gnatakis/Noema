# NOEMA-CLAIM-GROUP/0.1 (experimental)

## Purpose

Real007 found native SX substantially larger than genuinely natural English and ordinary named-field JSON at equal source-field fidelity. The exact native reply repeated speaker, actor, mode, scope, certainty and evidence metadata across six contiguous groups of claims. This separate optional **claim-only append projection** removes that repetition and shortens statement tags, while preserving all fields, exact native record order and current decoder semantics. It is not a new inference layer, hidden model state, arbitrary-text translator, replacement for discourse, or authorization.

## Inputs and bounds

The prior is an exact valid canonical native NOEMA-DISCOURSE/0.4 or /0.5 transcript, with no trailing LF. The native append is nonempty canonical native record lines, no hello header or trailing LF. Its exact concatenation with the prior (single LF separator) must validate with the current selected native decoder. Only appended claim records whose statement type is fact, count or quantity are supported. Other records (scope/source/answer/open/depend/conflict/stance/correction/withdrawal) and claim statement types (occurrence, observation, causal) are explicitly unsupported in this profile, even though valid in the full native language. They are never approximated or dropped: use native discourse for them. Prior may contain any records supported by its selected profile. Source/scope refs used by the claim-only append must already exist in prior.

All Python textual API inputs are str, not bytes or other types. Exact UTF-8 bytes, no normalization, no trailing LF. Native prior and concatenated full frame/record/transcript limits unchanged (MAX_TRANSCRIPT 2,113,665 encoded bytes). Group wire bound MAX_GROUP_BYTES = MAX_TRANSCRIPT + 8192; at most 257 lines (1 header + up to 128 group/claim pairs), each exact canonical native lexical S-expression frame (same 16,384-byte lexical limit and depth/token limits). Invalid Unicode/lone surrogate, unknown profile, malformed/noncanonical wire, unsupported statement/record, invalid refs/values or over-bound input fails with ValueError; no partial output. No automatic alternative representation.

## Canonical group wire

First one header line:

```text
(cg NOEMA-CLAIM-GROUP/0.1 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef)
```

Digest must be exact lowercase 64 ASCII hex SHA-256 of exact canonical native prior UTF-8 bytes. Example digest above illustrative. Next repeat one or more **contiguous** groups:

```text
(g SPEAKER ACTOR MODE SCOPE CERTAINTY E1 E2 ...)
(r ID f PREDICATE SUBJECT +)
(r ID c METRIC PASSED TOTAL UNIT)
(r ID q METRIC SUBJECT NUM DEN UNIT n)
```

Group line explicitly carries all native metadata shared by its next one or more claim rows, until the next group. Speaker and actor remain separate. Mode reported/observed/alleged, certainty certain/uncertain, scope and ordered evidence IDs exactly as native. Evidence list has one to sixteen distinct native source IDs; no implicit inherited evidence from prior group. At least one row per group; consecutive groups with identical exact metadata/evidence order are noncanonical (combine them without changing row order). Repeated metadata after an intervening different group is valid and must not be reordered. No dictionary, alias substitution, implicit actor, source selection or scope defaults beyond the explicitly stated group.

Rows:
- `(r ID f PREDICATE SUBJECT +)` → native fact with polarity affirm; minus `-` → deny. Predicate and subject retain exact native lexical atoms, including any quoted literal.
- `(r ID c METRIC PASSED TOTAL UNIT)` → exact native count; integer strings and native bounds/ordering unchanged.
- `(r ID q METRIC SUBJECT NUM DEN UNIT n)` → native exact reduced rational with uncertainty not-stated. Tag `u` → uncertainty unknown. Tag `r` with four additional integers gives native containing-range:
  `(r ID q METRIC SUBJECT NUM DEN UNIT r LO_NUM LO_DEN HI_NUM HI_DEN)`.
  Exact rational tokens, unit, reduction, interval containment and uncertainty semantics remain those of the native decoder; no decimal approximation, unit conversion or statistical interpretation.

Identifiers, metadata, literal lexical tokens, record IDs, evidence ordering and statement order are preserved exactly. All frames use exact native lexical canonical formatting: one ASCII separator between tokens, native JSON quoted atom rules when necessary, no blank lines, comments, header repeats or trailing LF.

The compact example is syntax only; a matching real prior with those participants/scopes/sources and unique IDs is required.

## Operations

- `pack(prior, append)` validates exact supported prior and exact native combined transcript, checks the append is all supported claim records, then groups adjacent records with identical metadata/evidence (no ordering changes) and emits the above canonical wire with exact prior SHA. Even a single-record group may cost more than native; no universal compression promise.
- `expand(prior, wire)` validates exact prior, header digest, canonical group framing and row grammar. Reconstructs every exact native append claim frame, using the currently explicit group metadata and full native statement tags; rejects empty/redundant groups, unsupported or malformed tags, duplicate/invalid IDs, missing scope/source refs and all invalid native values. Validates the exact native combined transcript and requires canonical repacking equals supplied group wire byte-for-byte. Returns exact native append string; no added LF. Consequently pack→expand equals original append bytes and combined normalized ledger/state are unchanged; expand→pack equals exact supplied group wire. No lossy transform or authority.

Neither operation modifies prior bytes or prior state except through normal validated interpretation of the appended claims. No source URL opens, network I/O or signature/identity validation. Existing discourse codecs, branch interface and guard remain separate and unchanged.

## CLI (optional separate entry point)

`python claim_group_cli.py pack --prior-file PATH` reads native append on stdin, prior from explicitly selected local file; prints compact wire plus one LF.

`python claim_group_cli.py expand --prior-file PATH` reads group wire from stdin, prior from selected local file; prints exact native append plus LF.

Both may accept one final LF as transport delimiter only. Validate prior before consuming append wire, bound reads by the specified byte limit, fail malformed UTF-8/invalid/unavailable/oversized with exit 2, empty stdout and fixed diagnostic text without raw content or traceback. No implicit file access or writes.

## Acceptance

Independent author freeze before implementation: explicit positive examples across fact/count/quantity (signed rationals, unknown/not-stated/range uncertainty), metadata/evidence ordering, changed group, recurring nonadjacent group, Unicode quoted atoms, actor distinct from speaker, supported prior profiles, exact byte hashes and state; negative prior digest/profile, malformed group/row/header, empty/redundant group, unsupported record/statement, bad count/rational/uncertainty/reference/ID/literal, bounds and Unicode. Native claim validation/reference state cross-check may use old codecs after authoring exact expected wire/bytes. No gold reconstruction by compressor.

Actual Real007 native reply replay: pack→expand exact original append and full normalized state on the original prior. Measure full application-byte counterfactual replacing actual sender/receiver native legends with sufficient group grammar, exact prior digest and sender message (account for repeat propagation), holding all other actual tasks/replies fixed. Keep original actual JSON and natural English payloads unchanged; counterfactual is not new agent trial, model-quality gain or token count. Report losses if grouping still costs more.
