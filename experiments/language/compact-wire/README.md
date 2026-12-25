# Compact wire 0.1 — research candidate, not ratified
A fixed positional typed codebook maps a declared subset of the existing Run002 semantic target (null act IDs; source author equals speaker) to canonical UTF-8 JSON arrays. The representation is a specialized encoding **using JSON**, not a claim against JSON in general. Decoder checks codebook SHA-256, version, canonical bytes, bounds and existing target validation. Unsupported/inconsistent inputs fail. A batch envelope shares the codebook pin across messages while preserving item order. No hidden model states, model calls, learning, or private experiment material.

Research motivation: [DIAL](https://proceedings.neurips.cc/paper/2016/hash/c7635bfd99248a2cdef8249ef7bfbef4-Abstract.html) learns communication channels with task feedback; here we borrow only the notion of reducing unnecessary channel overhead, not learned signaling. [Chaabouni et al.](https://aclanthology.org/2020.acl-main.407/) distinguish compositional structure from generalization, motivating explicit typed reusable constructors, not assuming superiority. [InterLat](https://arxiv.org/abs/2511.09149v6) studies learned latent channels; this is deliberately observable symbolic exchange instead. [Wenzel](https://arxiv.org/abs/2607.14103) reports latent feature preservation but no task-level advantage in its evaluation; we therefore measure wire bytes separately from task quality.

## Reproduce
From this directory: `python -m unittest -v test_codec.py`; `python measure.py`. Six new public synthetic examples, authored separately from existing benchmark and not a blind semantic trial; the English texts are manually aligned, not independently adjudicated. JSON is minimized, and an additional stronger baseline omits the same implied author/act ID/profile fields (known by protocol). Roundtrip equality uses explicit structured targets, not English equivalence. Byte measurements:

| Case | English | Minified target JSON | Minified implied-field JSON | Single wire |
|---|---:|---:|---:|---:|
|1|65|250|177|115|
|2|129|489|389|164|
|3|135|379|306|146|
|4|100|428|355|139|
|5|145|313|240|133|
|6|95|251|178|113|
|Total|669|2110|1645|810|

Single wire loses to English on five of six cases, wins one; it uses fewer bytes than both displayed JSON baselines. Revision: batch sharing full version/codebook pin yields 474 bytes (six messages) with the same targets, versus English 669. Cold transfer cost adds exact 975 codebook bytes: single series 1785, batch 1449; cold batch still loses English and beats only these JSON totals, not necessarily other compact encodings. Comparators receive shared schema out-of-band; supplied codebook bytes exclude Python interpreter/implementation and existing target-schema documentation, just as baseline byte totals exclude implementation and grammar. Prompt legend for model decoding is not measured or validated for this candidate. No token counts, speed, fidelity, generalization, or quality superiority claimed. This is an engineering result on six structured cases; independent held-out semantic/decoder evaluation remains necessary.

## Local transport CLI (research subset)

From this directory, write a structured semantic object (not arbitrary prose) to
`target.json`, for example:

```json
{"profile":"NOEMA-RUN-002-SEMANTIC-TARGET/0.1","participants":["observer"],"records":[{"type":"assertion","act_id":null,"speaker":"observer","author":"observer","item":"v","content":{"kind":"proposition","predicate":"reduce","roles":{"theme":"humidity"}}}]}
```

```sh
python wire_cli.py check target.json
python wire_cli.py encode target.json > packet.wire
python wire_cli.py decode packet.wire > restored.json
```

Input may be a regular local file or `-` (stdin, default); add `--batch` to
all three commands for an ordered JSON list of 1–100 semantic objects.
`encode` emits the canonical wire bytes and `decode` emits canonical target
JSON bytes, both **without a trailing newline**. `check` emits a deterministic
JSON report with the input, canonical target and wire byte counts, cold wire +
codebook byte count, codebook and wire SHA-256, and exact canonical roundtrip.
Byte counts exclude transport framing and are not model token counts.
Exit 0 means the requested local operation succeeded; invalid, unsupported,
oversized or noncanonical wire input exits 2 without stdout. Source input
accepts insignificant whitespace and object-key reordering, but rejects
duplicate fields and nonfinite numbers. Source limit is 1 MiB, wire limit
64 KiB. The CLI writes only stdout (shell redirection destinations are the
caller's responsibility). No model, network, arbitrary execution, or
natural-language translation is available; this is not a ratified protocol.

### Optional human-readable inspection

```sh
python wire_cli.py render target.json
python wire_cli.py render packet.wire --from-wire
```

Add `--batch` to inspect ordered batches. The renderer accepts only a validated
Run002 semantic target (including valid non-null act IDs outside the compact
subset) or a strictly decoded compact wire packet. It displays the attributed
speaker and author, source identifiers/roles, distinct observation and event
scopes, references, quantities, explicit completeness, and open alternatives.
For example, the humidity sample above is rendered as an assertion by
`"observer"` of proposition `"reduce"` with role `"theme"` and source atom
`"humidity"`. Unspecified completeness remains unspecified; source atom
`"unknown"` is not replaced by a guessed number. Labels are quoted and escaped
to distinguish source text from explanatory labels (including controls and
non-ASCII characters). The result is explanatory, noncanonical text, not
evidence of truth, natural-language translation or a reversible serialization.
Output is bounded to 8 MiB and, unlike encode/decode, ends with a newline.
