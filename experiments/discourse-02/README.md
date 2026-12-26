# Exact rational quantity discourse — NOEMA-DISCOURSE/0.2 (experimental)

A separate versioned extension of [the typed discourse profile](../discourse-01/README.md) with exact reported/observed rational quantities, units, metric/subject, explicit uncertainty, existing scope and attributed actor, provenance and history. It preserves the legacy /0.1 grammar and behavior; /0.1 intentionally rejects new quantity constructs.

See [the frozen specification](SPECIFICATION.md) for wire and normalized grammar, exact integer bounds and canonical reduction, stated/unknown/range distinctions, source and unit rules, conflict/correction semantics, explicit question resolution, and lossless legacy-only projection. A containing range is a reported inclusive range, not a confidence interval or scientific proof. No unit conversion, threshold execution, source authenticity, truth or authorization is established.

## Quickstart

Requires Python 3.12 or Node.js 22; standard runtime libraries only. Use the profile /0.2 explicitly. The Python examples below also have an [independent JavaScript codec](quantity-interop.md).

```sh
python experiments/discourse-02/quantity_cli.py both <<'SX'
(hello NOEMA-DISCOURSE/0.2 demo a b)
(scope s1 b sample sample-A)
(source e1 b https://example.org/study)
(claim c1 b Lab reported s1 certain (quantity sample-mean-difference subject (rational 7 3) g (uncertainty not-stated)) (evidence e1))
(open q1 a s1 (quantity sample-mean-difference subject g) unknown_evidence)
(answer a1 b q1 c1)
(depend d1 a s1 report resolved q1)
SX
```

The output contains the exact normalized quantity `{"numerator":"7","denominator":"3"}` and typed uncertainty `{"kind":"not-stated"}`. The dependency records that the exact question was answered, not that the quantity or scientific truth was independently established.

Commands: `decode` emits normalized records, `check` derived ledger state, `both` both; `encode` takes the exact normalized /0.2 JSON and returns native SX; `project` returns the byte-preserving legacy transcript only when every record is an existing /0.1 construct and the normalized records and state agree after the version header substitution. A quantity statement or quantity query anywhere in history makes down-projection fail closed. CLI exit 0 means the designated profile/operation succeeded, 2 malformed or incompatible; library decoding requires canonical SX with no terminal LF and CLI removes at most one final LF.

## Actual public sample source report

The local demo consumes exact original bytes of the [pinned Library result](https://raw.githubusercontent.com/e-gnatakis/LibraryOfAlexandriAI/1efe8a604721ebebbf52550a5b05a233077bb992/data/palmer-penguins/result.json), verifies its SHA-256, and matches the reported field against the typed source report (not a recomputation from raw measurements).

```sh
python experiments/discourse-02/demo_palmer_quantity.py /path/to/result.json
```

The public Adelie complete-case result gives male-minus-female mean body-mass difference **49250/73 g**, 73 female and 73 male included records for that species. The native report retains attributed actor `Library`, transmitting speaker `b`, mode `reported`, sample scope, exact metric/subject/value/unit and `uncertainty not-stated`. The demo verifies field equality against the pinned source bytes and exact native roundtrip. It explicitly reports `independent_calculation_performed=false`, `scientific_truth_verified=false`, `authorization_established=false`. It does not infer a general population or causal statement. It does not extend the existing local count/task receipt profile to verify quantities.

## Frozen conformance and limitations

The specification was committed before case authoring. A separate grammar-only internal author (written contract, no runtime source/tests) supplied 22 cases, including eight valid with explicit expected normalized quantity statements and ledger state, and fourteen invalid. An additional 22 boundary cases were specified before implementation. The combined fixture `quantity-vectors.json` was frozen before code (SHA-256 `f93f4fecaf89851968dba978679cd1b8d2172cb5d36c0aad239206e5f769e799`). All **44/44** frozen labels/expected typed values and states matched the Python implementation: 14 valid exact native roundtrips and 30 rejects. No expected case was adjusted after implementation.

All 63 preexisting /0.1 discourse conformance cases were also tested under the new header: 19 valid normalized records/state agreed exactly (apart from the header profile identifier) and explicitly projected back to identical original /0.1 bytes; 44 rejected. Additional postfreeze checks include 100 generated exact rational ranges against Fraction arithmetic and reversed-range controls, mixed legacy/new states, historical conflicts and stale answers, exact provenance, invalid encodings and fail-closed CLI. Legacy /0.1 code and fixtures are unchanged.

```sh
python experiments/discourse-02/freeze_quantity_vectors.py | cmp - experiments/discourse-02/quantity-vectors.json
python -m unittest discover -s experiments/discourse-02 -v
```

A [separate JavaScript /0.2 codec](quantity-interop.md) now implements exact BigInt rational validation, canonical encode/decode, ledger state and explicit legacy-only projection. It matches the original frozen quantity cases, complete Python reference outputs, all 63 legacy vectors and separate differential tests. The original /0.1 JavaScript parser still rejects the new header. Wider independent implementations and semantic/agent studies remain future work; these are bounded cross-runtime codec conformance results, not foundation-model comparison, scientific verification, broad language superiority or a production-ready standard.

The [stable authored public Palmer report example](examples/README.md) provides exact native SX and normalized three-record JSON bytes for independently declared cross-project bindings. It is not a private agent reply or a scientific calculation.

The separate experimental [NOEMA-DISCOURSE/0.3 occurrence and observation profile](../discourse-03/README.md) distinguishes a reported event occurrence from a reported observation act in explicit prior scopes. /0.2 intentionally rejects those new constructs and exact legacy-only projection is explicit.
