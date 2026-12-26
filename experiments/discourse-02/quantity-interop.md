# JavaScript exact quantity discourse conformance

The independently implemented JavaScript /0.2 codec uses the separate native canonical parser and ledger reducer architecture from the existing JavaScript /0.1 implementation, extended for the [exact quantity specification](SPECIFICATION.md). It uses **BigInt**, never binary64 division, for reduced rational validation and exact cross-product range comparison. Numerator and denominator remain exact decimal strings in normalized JSON. Quantity syntax, uncertainty forms, typed signature, conflict/correction/history and question resolution follow the written versioned grammar. The /0.1 JavaScript and Python profile files remain unchanged and reject /0.2 quantity syntax.

The new JS codec independently decodes native SX, derives ledger state and encodes exact normalized values back to canonical SX. It accepts a legacy-only explicit projection only after separately decoding the substituted /0.1 header with the original JavaScript /0.1 decoder and comparing every normalized record and state value (apart from the header's profile identifier). Any quantity statement or quantity query anywhere in history rejects projection, including an inactive one. It does not silently convert units, approximate rational values, resolve scientific disagreement or authorize action.

## Frozen and additional comparisons

The original 44 independently authored/boundary quantity cases remain unchanged (SHA-256 `f93f4fecaf89851968dba978679cd1b8d2172cb5d36c0aad239206e5f769e799`). Before implementing JS /0.2, exact full normalized/state outputs of merged Python reference `fd58ae299d4b4b6663f381c36595d98ae73b83f0` on those same cases were separately frozen (SHA-256 `e0406651862faaa215a1c7db7140004c650951a86ee9dbcae6b2b1c517cd679f`, commit `41fb039924f0ab17d0c8f8f02142edc7cb6e9344`). That reference freeze is not new independent semantic gold; the original independent expected quantity fields and state remain part of the tests.

Observed independent JS results:

- **44/44** frozen quantity cases matched both the already specified expected outcomes and the full Python reference (14 valid exact normalized/state and byte-identical encoder roundtrips; 30 rejected).
- **63/63** prior /0.1 frozen discourse cases under the /0.2 legacy-only header agreed (19 exact normalized/state and byte-identical explicit original /0.1 projection; 44 rejected).
- **200/200** separately labeled deterministic postfreeze differential comparisons with large adjacent fractions near binary64 precision boundaries (100 valid exact normalized/state and encoder roundtrips; 100 invalid reversed-range controls).
- Additional independently implemented checks for mixed legacy/quantity states, stale/reanswer, historical quantity projection rejection, central-only conflict, unit/actor boundary, unsafe normalized numeric fields and malformed CLI input.

These are bounded cross-runtime codec and ledger conformance comparisons, not foundation-model reconstruction trials, general language superiority or scientific validation.

## Run locally

Requires Node.js 22 (and Python 3.12 for the differential comparison tests). The codec itself has no Python dependency. It uses standard Node libraries and the existing pure JS JSON/canonicalization helpers, with no external packages or network calls.

```sh
python experiments/discourse-02/freeze_js_quantity_reference.py | cmp - experiments/discourse-02/quantity-js-reference.json
node --test experiments/discourse-02/test_quantity_decoder.mjs
node experiments/discourse-02/quantity_decoder.mjs both <<'SX'
(hello NOEMA-DISCOURSE/0.2 demo a b)
(scope s1 b sample sample-A)
(source e1 b https://example.org/study)
(claim c1 b Lab reported s1 certain (quantity sample-mean-difference subject (rational 7 3) g (uncertainty not-stated)) (evidence e1))
SX
```

Commands `decode`, `check`, `both`, `encode`, `project` parallel the Python CLI (0 success, 2 malformed/incompatible). Library decoding requires exact canonical frames and no trailing LF; CLI strips at most one final LF as transport. Encoding accepts a bounded strict JSON envelope, rejects duplicate names, malformed Unicode, unsafe integers, non-integer numeric tokens and excessive nesting; native integers and exact rational strings are additionally bounded by the profile. No unsupported or incompatible quantity is coerced into a legacy representation.

### Actual public source-report check

Use original bytes of the [pinned Library result](https://raw.githubusercontent.com/e-gnatakis/LibraryOfAlexandriAI/1efe8a604721ebebbf52550a5b05a233077bb992/data/palmer-penguins/result.json):

```sh
node experiments/discourse-02/demo_palmer_quantity.mjs /path/to/result.json
```

The independent JS demo checks the original file pin and exact source-reported Adelie sample male-minus-female mean difference **49250/73 g**, 73 female and 73 male complete records; it emits normalized records/ledger identical to the Python demo. It reports uncertainty not-stated, source-report mode and exact sample scope, with `independent_calculation_performed=false`, `scientific_truth_verified=false`, `authorization_established=false`. Neither implementation computes the underlying scientific result from raw measurements here. Both read only the explicitly supplied regular local file, not a received URL, and retain the same provenance label.
