# Finite B11 migrated ordered DRT-like carrier /0.1

A distinct authored update-chain migration of the reviewed synthetic B11 canonical checkpoint, not a reconstruction benchmark, historical Candidate B, or standards-level DRT semantics.

The [written grammar](DRT-SPECIFICATION.md) was fixed before independent author and adapter. The [actual authored carrier](author-drt.json) uses 83 typed referents, 190 explicit positional conditions (37 object,50 origins,38 fact,38 fact-source,8 reading-member,8 reading,11 reading-includes), 282 unique local IDs including header/eight update scopes. Update array order, parent, turn and speaker identities are meaningful, not sorted or inferred. Source metadata is separately declared in header, and later utterance content cannot be referenced as prior. See [independent author review](author-drt-review.md).

The one-way [author encoder](author_drt.py) migrated the exact reviewed canonical source fixture, not the graph or adapter. Preimplementation freeze `3f26153863d3700908d4e618c9f611a9c61ae60b`: authored carrier SHA-256 `91b09c54126b5b0248a57750d43625b2d1080b53b5a31132ad7f74177d9b2ad6`, nine independent trace targets, 77 exact mutation input hashes (SHA-256 `9433728b22d07209b7d85409f73bf02dab9cce2fc5f01498097cf7835f039174`). No author or frozen expectations edited after implementation.

## Try it locally

```sh
python experiments/b11-drt-01/drt_cli.py check < experiments/b11-drt-01/author-drt.json
python experiments/b11-drt-01/drt_cli.py project < experiments/b11-drt-01/author-drt.json
python -m unittest discover -s experiments/b11-drt-01 -v
```

[Actual projection bundle](actual-projection-bundle.json) SHA-256 `1dc8597ac9f73734aa09a6b09a04bd408cf39ed772b3a067dd83fa39e7f87ac7` is measured adapter output, not gold. Every local referent and condition is consumed, 75 exact local record traces, all nine independently transcribed selected trace targets match. Full canonical normalized 37 objects/38 facts/37 origins equals the separately frozen reviewed source fixture. Header/ordered chain trace preserved. Projection reads actual positional conditions only, with gold loading disabled in a test; canonical validation is separate. A local-ID rename and reordering of unordered declarations preserves exact canonical content, and changes trace/digest; reversing meaningful update order rejects.

All 77 frozen controls matched on the first implementation run: 2 accepted,75 rejected (including each38 required fact omissions, 5 broken-chain, 12 mapping, 6 local identity, 6 canonical-role, 6 structural, 2 canonical-source negatives). All 7 focused groups passed. Wrong valid type-compatible role or annotation source is actually projected, then separately rejected by canonical validator; missing required fact is never filled, forward content reference rejected. Resolved local trace does not authenticate any source, prove actual telemetry, or establish general semantic fidelity. No candidate ranking or historical Candidate B conformance. Typed AST migration remains separate.