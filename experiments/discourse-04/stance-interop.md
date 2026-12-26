# Independent JavaScript /0.4 interop

The direct JS reducer validates stance records in the same ordered history as all previous record kinds. It checks prior exact same-scope claim and source references, preserves historical target IDs, and derives their final states without substituting successors. The Python reference instead validates stance records and delegates earlier records to the prior profile. The JS implementation extends the existing direct JS event reducer without modifying any earlier profile or Python source.

The complete Python reference was frozen before JS code at branch commit `207feb707b157a910168cca63b85210f98d415cd`, against merged Python `8f03e34c699b9013f377a61644b3cbfcbab47ff4`. SHA-256 `b4fdc5e96f24e63846eefebb27538a5361ae6ae6f7e35fed40b24f8a173ea0fc`. This is a reference comparison, not new independent semantic gold. Existing independently expected stance fixture remains unchanged.

- 48 original cases: 14 exact full normalized/state matches and byte-identical native roundtrips; 34 invalid cases rejected.
- Older 47 ordinary /0.3 cases (12 exact projections, 35 rejects) and one explicit historical version transition as documented in the Python README; the old decoder still rejects the original future-version header.
- Earlier 44 quantity and 63 legacy vectors: 14 and 19 exact original projections; 30 and 44 rejects.
- Additional deterministic differential: 100 valid interleaved historical-target records with exact full Python output and roundtrip, 100 invalid speaker/target substitutions rejected. Separate tests check mixed exact rational, observation and dependency state, malformed input, unsupported projections, and absence of authority or inferred claims.

```sh
python experiments/discourse-04/freeze_js_stance_reference.py | cmp - experiments/discourse-04/stance-js-reference.json
node --test experiments/discourse-04/test_stance_decoder.mjs
```

All examples are fictional. These bounded codec/state tests establish no independent scientific truth, agent identity, authority, consensus or cross-provider/general communication superiority. No source URLs are opened. Actual attributed stance studies, if undertaken, require actual explicit declarations, not inference from a checker result.
