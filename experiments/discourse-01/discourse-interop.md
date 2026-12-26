# Independent JavaScript discourse decoding and ledger conformance

The experimental [NOEMA-DISCOURSE/0.1 grammar](README.md) now has a second implementation for its bounded canonical SX transcript and ledger state. JavaScript independently parses exact native frames and reduces the typed records into the normalized ledger and derived state. It has no dependency on the Python decoder at runtime and does not repair noncanonical input. This is a bounded cross-runtime language implementation, not a second model or evidence that AI language understanding is generally better than JSON or English.

## Implementation-independent conformance requirements (experimental)

- A transcript is exact UTF-8 Unicode scalar text, no normalization, 2–129 nonempty LF-separated frames (header + 1–128 records). A frame is at most 16,384 UTF-8 bytes, with at most 2,048 tokens including parentheses and maximum recursive node depth 8 (root at depth 0). The whole input bound is 129 × 16,385 bytes. Canonical frames use literal opening/closing parentheses and precisely one ASCII space between child elements; no leading/trailing whitespace or alternative separators. Empty frames are rejected. Library decoding does not accept a terminal LF; the CLI removes at most one final LF as a transport convention.
- IDs contain an ASCII letter followed by 0–63 ASCII letters, digits, underscores or hyphens. Header version is exact and participants are 2–16 distinct IDs; every record identifier is globally unique; transmitting speaker is a declared participant. An actor need not be a participant and is not authenticated by the grammar.
- Text is 1–1,024 Unicode code points with at least one non-whitespace code point; no ASCII C0 controls, DEL or surrogates. Text with whitespace or parentheses, double quote or backslash is expressed as a canonical JSON-quoted string with raw Unicode scalar characters (no unnecessary escapes); otherwise it is a bare atom. The reference whitespace set is U+0009–000D, U+001C–0020, U+0085, U+00A0, U+1680, U+2000–200A, U+2028, U+2029, U+202F, U+205F and U+3000. No Unicode normalization is made. Numeric count tokens are decimal ASCII 0–999,999,999 inclusive, no sign, leading zeros except the single token 0, exponent or fractional notation; passed cannot exceed total.
- Source text must be an inert syntactic HTTPS reference, never opened. Authority uses dot-separated ASCII alphanumeric DNS labels (interior hyphen allowed, no leading/trailing hyphen), maximum label length 63 and authority length 257 including optional `:443`; a digit/dot-only host must be an exact four-octet decimal IPv4 address with octets 0–255 and no leading zeros except 0. No userinfo, queries, fragments, whitespace or backslashes; percent escapes in the path require two hex digits. Duplicate source URLs and duplicate scope dimension/target pairs are invalid.
- Scope, source and claim references are strictly backward and have required record kinds. Claim evidence has 1–16 distinct existing source IDs. Counts and factual polarity retain their exact scoped signature; reported mode and certainty are not truth claims. Conflict requires two distinct active claims of the same scoped signature but different values; no duplicate unordered pair. Correction needs an earlier active old claim and later active replacement with same attributed actor, scope and signature and changed value, mode or certainty; withdrawal needs the same attributed actor. The sender is not thereby an authorized actor.
- Questions track the exact active certain matching claim explicitly supplied by an answer; an inactive answer becomes stale and can be superseded only by an explicit new answer. Live competing claims are not adjudicated. Dependencies reference exact existing claims or questions in the same scope. All-pass requires a count; affirm requires a fact; resolved requires an open question. Active certain count prerequisites with nonzero total are met iff passed equals total, otherwise unmet. Active certain fact prerequisites are met iff affirmative, otherwise unmet. Inactive, uncertain or zero-denominator claims and unresolved or stale question prerequisites are unknown. No substitution of another matching claim or silent conflict resolution. All derived views preserve exact IDs and `authorization_established=false`.
- Invalid structure or unsupported syntax is rejected rather than normalized into a valid transcript. The JS implementation exposes generic errors; exact exception wording is not a cross-runtime conformance requirement.

The normalized fields and ledger state are compared exactly as JSON values (object key order is immaterial, arrays, identifiers and values are not). No normalization of input scalars or references is permitted. These requirements cover this experimental profile only, not other NOEMA profiles or unrestricted source URLs or language.

## Frozen and additional comparisons

A fresh grammar-only case author read the public written profile rather than runtime code/tests. Their 17 fictional cases (5 valid, 12 invalid) probe attribution, scope, conflict, correction/withdrawal, stale questions and unknown dependencies, invalid evidence and forward references. A separate boundary generator adds 46 explicit lexical/resource/semantic cases. All independently expected valid/invalid labels agreed with the pinned Python reference. Before any JS decoder implementation, exact transcripts, expected accept/reject, Python normalized records and state were committed in `discourse-vectors.json`, with SHA-256 `8336d3c3b1741fcdfffa499c0a3eb4848146fc7819859a33f48829504742a188`, reference commit `4cf55df2013b355a3f2a2cbab14c8274ba0e7648`.

The independent JavaScript decoder matched all **63/63** frozen cases (19 exact accepted normalized ledgers/states and 44 rejected inputs). It also passed separately labeled postfreeze checks: 200 deterministic randomized paired scenarios (100 valid and 100 invalid, reference normalized/state compared on accepted cases), explicit renewed stale answers, exact inactive dependencies, correction by attributed actor with distinct speaker, duplicate/redundant conflict or correction failures and UTF-8/resource/CLI boundaries. These are bounded conformance results, not independent foundation model observations. Further cross-implementation fuzzing, independent specification review and wider profile support remain needed.

## Run locally

```sh
python experiments/discourse-01/freeze_discourse_vectors.py | cmp - experiments/discourse-01/discourse-vectors.json
node --test experiments/discourse-01/test_discourse_decoder.mjs
node experiments/discourse-01/discourse_decoder.mjs both <<'SX'
(hello NOEMA-DISCOURSE/0.1 demo a b)
(scope s1 b group G)
(source e1 b https://example.org/study)
(claim c1 b Lab reported s1 certain (count matches 5 5 observations) (evidence e1))
(depend d1 a s1 coverage all-pass c1)
SX
```

CLI commands `decode`, `check`, `both` return normalized records, state or both respectively. Exit 0 means successful decoding of this grammar, exit 2 malformed/incompatible input. The Python parser remains the original reference; neither implementation verifies scientific truth, authenticates sources or executes actions.
