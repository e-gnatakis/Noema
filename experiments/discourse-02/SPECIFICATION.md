# Experimental NOEMA-DISCOURSE/0.2 — exact quantity statements

**Status:** proposed bounded versioned extension for experimental conformance. It is not a ratified NOEMA standard, a proof or a scientific vocabulary. The existing NOEMA-DISCOURSE/0.1 profile, bytes, parser, state semantics and interoperability tests are unchanged.

## Expressive gap

The original typed discourse [profile](../discourse-01/README.md) represents attributed, scoped count or fact statements, provenance, explicit corrections and unresolved questions. It cannot natively preserve a signed rational measurement/statistic with an exact unit, subject and explicit uncertainty representation. Encoding those values inside an opaque predicate/subject string would lose typed validation, exact quantity comparison and protection against incompatible units. The earlier [Run 002 experimental typed content](../language/run-002/README.md) supports finite JSON-number quantities with opaque units and recursively typed event/observation/causal descriptions, but its quantity node is not an exact signed reduced rational, and it does not on its own supply this discourse record's attributed actor, scope, mode, evidence and explicit uncertainty. Do not equate the profiles or invent a lossy conversion.

The minimal new capability here is a **reported or observed exact rational quantity**, not a truth oracle or more general event/causal language. An actual data source motivating it is the public pinned [Palmer sample result](https://raw.githubusercontent.com/e-gnatakis/LibraryOfAlexandriAI/1efe8a604721ebebbf52550a5b05a233077bb992/data/palmer-penguins/result.json) (SHA-256 `561ad242c3a9ddca36c864307bea7f1a0fd03afea3a9ca9092f3a98243de45fb`, Git blob `97c71d1fe1728a4d5427c85885eba7b71ac10b31`). Its Adelie complete-case sample male-minus-female mean body mass is stored exactly as `49250/73` g (73 complete male and 73 complete female records in that group). No population/causal inference, primary measurement replication, uncertainty interval, scientific approval or unit conversion is asserted here. It is an example of a source report, not this language validator independently verifying the underlying calculation.

## Wire and normalized contract

Use header `(hello NOEMA-DISCOURSE/0.2 CONTEXT PARTICIPANT PARTICIPANT...)`. The existing canonical frame, ID, text, URL, source, scope, reference, resource, count and fact grammar/rules are retained unchanged. Add only the following statement and query production in this profile:

```
STATEMENT = existing count | existing fact | QUANTITY
QUANTITY = (quantity METRIC SUBJECT (rational SIGNED_NUM POS_DEN) UNIT UNCERTAINTY)
QUERY = existing count query | existing fact query | (quantity METRIC SUBJECT UNIT)
UNCERTAINTY = (uncertainty not-stated)
            | (uncertainty unknown)
            | (uncertainty containing-range (rational LO_NUM LO_DEN) (rational HI_NUM HI_DEN))
```

All METRIC, SUBJECT and UNIT fields are the existing bounded canonical text atoms. They are nonempty and case-/code-point-sensitive. A unit is an opaque exact label: `g` and `kg` are different signatures. Do not implicitly normalize, infer dimensions, perform unit conversions or reinterpret metric/subject. Scope retains the existing two text labels (dimension and target); speaker is a declared transmitting participant, attributed actor is a separate ID and need not be a participant. Evidence remains 1–16 distinct prior source IDs, not opened or authenticated by the grammar.

A rational numerator token is `0` or optional `-` followed by a nonzero digit and up to 17 additional ASCII digits. The denominator is a positive nonzero digit followed by up to 17 ASCII digits. Decimal digits exclude the sign. No positive sign, negative zero, leading zero, decimal point, exponent notation, whitespace inside tokens or alternate encodings. Each magnitude is less than 10^18 (<2^60). Require the canonical reduced fraction: gcd(abs(numerator), denominator) = 1. Zero is exactly `0 1`. Rejection, not automatic reduction, is the canonical decoder's behavior. Differences and range comparisons must use exact integer arithmetic (cross products below 10^36); JavaScript implementations use BigInt or equivalent, never binary64 division for comparison.

Normalized statement JSON example (decimal strings preserve exact integers in heterogeneous runtimes):

```json
{"kind":"quantity","metric":"sample-mean-body-mass-difference","subject":"Adelie complete male minus female","value":{"numerator":"49250","denominator":"73"},"unit":"g","uncertainty":{"kind":"not-stated"}}
```

A normalized quantity query has exactly `kind,metric,subject,unit`. The two non-range uncertainty forms normalize as `{"kind":"not-stated"}` or `{"kind":"unknown"}`. Range form is exactly `{"kind":"containing-range","lower":{"numerator":"...","denominator":"..."},"upper":{"numerator":"...","denominator":"..."}}`. Every value/bound follows the same reduced rational rules. Require lower ≤ central value ≤ upper using exact comparisons, inclusive. The range is only a reported containing interval in the same unit: no probability distribution, confidence level, credible interval, standard deviation, significance, or population claim is inferred. Equal bounds are allowed for a stated degenerate range; this still does not establish zero measurement error. In particular `not-stated` means the source/record did not supply uncertainty, and `unknown` means explicitly unknown; neither means zero uncertainty. A source may label a value exact as reported without establishing truth.

## Ledger semantics

All existing /0.1 event/state rules are retained for legacy records. A quantity statement signature is (quantity, metric, subject, unit) within the existing exact scope ID. Central rational value equality is exact; its canonical pair is compared without conversion or rounding.

- A conflict may record two distinct active claims of the same scoped quantity signature with different central rational values. Overlapping ranges do not adjudicate or remove that conflict; different uncertainty forms with identical central values do not alone establish the explicit numerical conflict.
- A correction may replace an earlier active quantity claim with a later active claim of the same attributed actor, scope and signature if the central exact value, uncertainty representation, mode or certainty changes. Withdrawal keeps the existing actor check. Old claims remain historical; dependencies and answers never silently substitute the new ID.
- A quantity question may receive an explicit answer pointing to an active, certain, same-scope claim with matching quantity signature. Certainty is recorded stance; an answer can still have unknown or not-stated uncertainty. The answer's resolution does not establish that uncertainty is resolved, resolve conflicts or prove the claim. It becomes stale if that claim is superseded or withdrawn, and can be renewed only by an explicit new answer.
- Existing direct dependency conditions `all-pass` and `affirm` require respectively a count and a fact, so they reject a quantity prerequisite. A quantity can participate only through an explicit matching question with the existing `resolved` dependency. No threshold expression, numerical ordering of claims, dimensional relation or automatic implication is added.
- No source authenticity, scientific proof, observed actor identity, execution authority, unit conversion or causal relation is established; `authorization_established=false` remains.

Example native records (source report, not a new experiment or inference):

```
(hello NOEMA-DISCOURSE/0.2 palmer a b)
(scope s1 b sample palmer-adelie-complete-male-female)
(source e1 b https://raw.githubusercontent.com/e-gnatakis/LibraryOfAlexandriAI/1efe8a604721ebebbf52550a5b05a233077bb992/data/palmer-penguins/result.json)
(claim c1 b Library reported s1 certain (quantity sample-mean-body-mass-difference "Adelie complete male minus female" (rational 49250 73) g (uncertainty not-stated)) (evidence e1))
```

## Compatibility and acceptance

Version-specific decoders reject unknown versions and unsupported constructs. /0.1 strictly rejects a quantity statement or query; it is never weakened into opaque fact/count. A /0.2 transcript consisting entirely of legacy records may be projected to /0.1 only by the explicit version header substitution, validating both complete transcripts and requiring normalized records and ledger state to match exactly apart from profile identifier. A /0.2 transcript containing any quantity statement or query cannot be projected; no silent approximation. /0.1 corpus bytes remain unchanged.

Before implementation, independently author and freeze valid / invalid cases from this written contract. Include actual sourced Palmer exact report and separate fictional negative/large/zero rationals, signed canonical form, unreduced values, unknown versus not-stated uncertainty, invalid/ordered/degenerate containing ranges, unit and scope incompatibility, observed vs reported actor separation, correction only of uncertainty, stale/reanswer, direct dependency rejection, explicit version and legacy projection, and lexical/resource boundaries. Exact normalized records and ledger views for valid vectors should be independently specified where feasible, not retroactively altered to fit the implementation. A passing test is structural and semantic-contract conformance for bounded examples, not independent verification of the scientific data. The separate pinned evidence count/task receipt tools remain scoped to /0.1 until an explicit reviewed extension, and must not silently accept new quantity statements as counts.
