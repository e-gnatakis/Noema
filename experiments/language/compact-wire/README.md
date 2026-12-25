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
