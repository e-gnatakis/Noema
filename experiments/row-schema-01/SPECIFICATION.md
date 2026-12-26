# NOEMA-ROW-SCHEMA/0.1 and NOEMA-ROW-BUNDLE/0.1 (experimental)

## Purpose

Grouped claim appends reduced the actual Real007 native wire substantially, but the measured full cold counterfactual still lost to natural English and ordinary JSON. A reusable **explicit typed row schema** can additionally transmit field vocabulary once and send ordered value slots. This is a bounded lossless projection to the existing native claim append, not automatic schema discovery, hidden context, new logic, arbitrary merge, authentication or an authority check. The schema must be supplied exactly by callers; its installation/distribution cost must be counted separately whenever reused.

## Supported inputs and bounds

Exact canonical native NOEMA-DISCOURSE/0.4 or /0.5 prior and nonempty native claim-only append as in the optional claim-group profile. Appended statement types fact, count, quantity only. Prior may have any records supported by the selected native codec. Unsupported appends are rejected, not projected approximately. No trailing LF, normalization or bytes coercion at the Python str-only API.

Existing native frame (16,384 UTF-8 bytes), token/depth, record (128) and transcript (2,113,665 UTF-8 bytes) limits unchanged. Schema maximum 65,536 UTF-8 bytes, 1–16 templates, each 1–128 statement templates, 1–256 dynamic slots. Bundle maximum MAX_NATIVE_TRANSCRIPT+8192 encoded bytes, 1–128 row frames plus one header, each native canonical lexical frame. These extra bounds can reject an otherwise valid native append; use full native discourse or claim grouping then. All invalid types, malformed Unicode, digest mismatch, malformed/noncanonical wire, unsupported expressions, bounds, schema/row mismatch, ambiguous template and invalid native result raise ValueError with no partial output. No automatic alternative representation.

## Exact reusable schema

```text
(rs NOEMA-ROW-SCHEMA/0.1)
(t R (f claim_id (v 1) (v 2)) (f proof-status (v 3) (v 4)))
(t Q (q count sensor (v 1) (v 2) (v 3) readings n))
```

The example shows the frame syntax only; a **valid schema lists templates in strictly ascending ASCII template-ID order**, so the Q line would precede R. Template IDs are unique native identifiers; one line per template. The illustrative Q template is not valid because the subject position is a required slot, not the literal `sensor`; a valid Q line is:

```text
(t Q (q count (v 1) (v 2) (v 3) readings n))
```

Each `(v N)` is an explicit typed dynamic slot reference, not a literal value. Slot numbers are canonical positive decimal 1..256, with first appearances exactly 1,2,... (no gaps or unused slots). Repeated slot reference is allowed only with identical expected slot type; values must then be byte-identical across its appearances. No implicit reuse from equal values.

Exact statement template forms:
- `(f PREDICATE (v SUBJECT) (v POLARITY))` where PREDICATE is a canonical native lexical literal, SUBJECT slot type atom, POLARITY slot type pol (+ or -).
- `(c METRIC (v PASSED) (v TOTAL) UNIT)` where METRIC and UNIT are canonical native lexical vocabulary literals; PASSED/TOTAL slot types uint.
- `(q METRIC (v SUBJECT) (v NUM) (v DEN) UNIT n)` (not-stated uncertainty), or u (unknown), or r with four additional bound slots:
  `(q METRIC (v SUBJECT) (v NUM) (v DEN) UNIT r (v LO_NUM) (v LO_DEN) (v HI_NUM) (v HI_DEN))`.
  SUBJECT atom, NUM and bound numerators sint, DEN and bound denominators pos. Template uncertainty tag is explicit structural vocabulary, selected by the row. No decimal approximation, unit conversion or statistical meaning.

Predicate, metric and unit literal atoms use exact native lexical canonical representation, including quoted atoms when required; no fixed literal source values in dynamic subject/polarity/numeric positions. Slot types mean: atom canonical native lexical atom; pol exact +/-; uint native unsigned count integer 0..999999999; sint native exact signed rational numerator (0 or nonzero signed decimal at most 18 digits, no -0); pos native positive rational denominator at most 18 digits. Reduction, containment and count passed<=total remain native validations. Schema has no expression evaluation, functions or inferred slots. A schema hash binds the exact UTF-8 canonical schema bytes, not a signature or implicit lookup.

## Exact row bundle

```text
(rb NOEMA-ROW-BUNDLE/0.1 PRIOR_SHA256 SCHEMA_SHA256)
(b R c 1 sender Sender observed s1 certain (e e1) (v distributed-contradiction + ACCEPTED +))
```

Both header hashes are lowercase 64 ASCII hex SHA-256 of exact canonical input prior and explicit schema, without trailing LF. Each b frame supplies:
- Template ID from explicit supplied schema.
- Explicit ID prefix and canonical starting index. Prefix is a nonempty native identifier ending in a nondigit, maximum 63 ASCII chars; start canonical 0..999999999 with no leading zero except 0. Claim IDs are prefix concatenated with consecutive canonical decimal integers (start+template offset), all native IDs <=64 chars. This is opt-in sequential ID encoding: arbitrary IDs, gaps or leading-zero suffixes fail pack. No renaming.
- Speaker, actor, mode, scope, certainty exactly as native; speaker and actor remain separate.
- Ordered one-to-sixteen distinct evidence source IDs in (e ...), explicitly supplied (already in prior).
- Exactly one lexical atom per slot in (v ...), in declared first-appearance order, preserving exact lexical quoted tokens; numeric and polarity slot types as declared. Values are not inferred from source/title.

Rows are in actual order, each corresponding to **one maximal contiguous group of identical exact native metadata/evidence order**. Adjacent rows with identical metadata are noncanonical even if templates differ; this bounded profile does not split a single maximal group into multiple templates. Nonadjacent recurring groups preserve order. All frames use exact native lexical canonical formatting: one ASCII separator, canonical native JSON quoted atoms, no blank lines/comments/trailing LF. No automatic template negotiation or schema lookup.

## Operations

- `pack(prior, schema, append)`: validate exact prior and schema; validate native exact combined transcript and claim-only append. Group actual adjacent native metadata exactly. Each maximal group must have sequential IDs by the prefix rule and match **exactly one** template by count/order, literal statement vocabulary and kind/uncertainty structure, with explicitly repeated slots requiring exact equality. No matching template, more than one matching template (even if same expansion), incompatible repeated slot, invalid native or arbitrary IDs fails. Emit exact row bundle with prior/schema digests and ordered row values. Packing does not invent or generate a schema from actual data.
- `expand(prior, schema, wire)`: validate exact prior/schema, digest binding, canonical row frames and declared template/slot types/count, metadata and IDs. Substitute explicitly provided slot tokens, preserving template statement and row order, reconstruct exact native claim frames and validate native combined transcript. Require canonical repacking equals exact supplied bundle byte-for-byte, rejecting redundant adjacent equivalent rows, ambiguous template selection, alternate ID prefix interpretation or any noncanonical shape. Return exact native append string, no added LF.
- No changes to prior, old native codecs, branch interface, compact grouping or guard; no partial output, implicit source access, source authenticity, permission or underlying truth.

## CLI (optional separate entry point)

`python row_cli.py pack --prior-file PATH --schema-file PATH` reads native append from stdin and explicitly selected local prior/schema files; prints exact bundle plus one LF.

`python row_cli.py expand --prior-file PATH --schema-file PATH` reads bundle from stdin; prints exact native append plus LF.

Each input may have a single trailing LF as transport delimiter only; decode UTF-8 strictly; validate prior and explicit schema before consuming stdin; bounded reads/fixed diagnostic without raw data, exit 2 and empty stdout on invalid/unavailable/oversized input. No URL fetch, implicit file access or writes.

## Acceptance

Independent preimplementation author exact positive and rejected cases covering fact/count/quantity uncertainty tags, repeated typed slots, multiple templates, nonadjacent groups, sequential ID start0, Unicode atoms, distinct speaker/actor, both prior profiles; malformed/noncanonical schema, wrong hash/prior, unsorted/duplicate templates, slot gap/unused/type mismatch, repeated-value mismatch, wrong slot count/type, ambiguous/no template, bad ID prefix/start/gap/overflow/duplicate, unsupported native records, malformed rational/count/range/refs and bounds. Exact old native combined wire, normalized ledger/state cross-checked after independent expected wire authoring. Previous codecs untouched.

Offline Real007 task-derived vocabulary-only schema may be explicitly constructed to match its actual native field structure and dynamic values, without embedding its actual source statuses/digests/numbers in schema. Compare pack→expand exact original append and full native state. Cold counterfactual must include distribution of schema bytes and sufficient legend/digest in both sender and receiver context and actual repeated row payload, original baselines unchanged. Warm counterfactual requires exact reusable schema already installed and explicitly counts one-time installation plus amortized per-task instruction/message costs; no hidden free context, no claiming an actual model win. Actual fresh reused-schema experiments only after independent verification and with genuine reusable task instructions/schema opportunity for natural baselines. If measured advantage does not materialize, report that rather than invent a better result.
