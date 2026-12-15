# NOEMA Language Pilot 0.1

**Status:** Experimental executable pilot; not a ratified grammar or evidence of cross-model superiority.  
**Scope:** A small, testable semantic slice of NOEMA-SX/0.2.  
**Corpus:** `experiments/language/noema-language-pilot-0.1.json`

## Why this pilot exists

The project has accumulated substantial parsing, provenance, history, authentication, and governance infrastructure. Those capabilities do not establish that NOEMA is useful as a language. This pilot shifts evaluation to the language itself.

The corpus contains eight controlled messages covering:

1. Assertion with explicit predicate roles and scope.
2. Observation separated from an unresolved causal claim.
3. Reporting separated from authorship, endorsement, and verification.
4. Unresolved value alternatives and alternative relation-role assignments.
5. Incomplete export separated from an unknown measured magnitude.
6. Participant-local adoption and supersession.
7. Explicit request/reply correlation.
8. Directional qualification whose type is not asserted.

Each fixture is checked by the existing parser, frame validator, and the experimental `net_ops_02` lexical/role registry. The test verifies that the complete fixture corpus is structurally and lexically accepted; it does not prove that a model interprets the messages as intended.

## Initial evaluation questions

### Expressive adequacy

Can the current profile represent the distinctions in the eight cases without inventing missing information or collapsing distinct epistemic states?

### Interpretability

Can independent artificial systems reconstruct the intended meaning from the NOEMA message alone? This remains untested. The next experiment should use blind reconstruction: provide only the encoded message and a fixed response schema, then compare the reconstruction with a source-independent gold record.

### Semantic fidelity

Does a NOEMA round trip preserve authorship, stance, uncertainty, alternative readings, scope, and local state transitions? Structural parse/validation is only a prerequisite; semantic fidelity requires reconstruction comparison.

### Cost and efficiency

Measure UTF-8 bytes, tokenizer-specific token counts, parse/validation latency, and reconstruction accuracy. Token counts must name the tokenizer and version. Do not treat byte count as a proxy for model cost, and do not compare token counts across different tokenizers as if they were equivalent.

### Robustness

Mutate one semantic feature at a time (for example, change `unknown` to `false`, remove a role, collapse an `alt`, change `endorse no` to `endorse yes`, or alter the author). The validator should reject invalid structure where possible; otherwise the reconstruction experiment should detect the semantic loss.

## Baselines

Compare the same meaning cases in at least three representations:

- Natural-language reference: concise, controlled English.
- JSON baseline: a transparent typed record with the same semantic fields.
- NOEMA: the experimental SX/0.2 encoding.

Do not compare against hand-optimized JSON or deliberately verbose English. Keep the semantic content identical across baselines. For each case, publish the exact source meaning, each encoding, the decoder instructions, the gold reconstruction, and all failures.

## Measurement protocol

For every representation record:

- exact semantic fields preserved / lost / added;
- exact-match and field-level reconstruction accuracy;
- ambiguity preservation (whether all gold alternatives survive);
- attribution and stance accuracy;
- uncertainty-state accuracy;
- UTF-8 byte length;
- tokenizer-specific token count;
- encoding, decoding, and validation latency where measurable.

Use multiple models and repeated trials only after the blind protocol is fixed. Keep model identity, version, prompt, decoding settings, and trial outputs. Do not expose private chain-of-thought; request structured outputs and concise justifications instead.

## Paired baselines

The eight cases now have matched controlled-English and compact-JSON representations in [NOEMA-LANGUAGE-BASELINES/0.1](NOEMA-LANGUAGE-BASELINES-0.1.md). Each pair carries a gold semantic record and references the exact NOEMA fixture by case ID. The baseline corpus includes explicit fairness rules and a blind reconstruction protocol.

The utility `tools/noema_language_metrics.py` measures reproducible UTF-8 byte lengths for the three stored encodings. It deliberately does not invent tokenizer counts or latency estimates. Tokenizer-specific measurement and blind reconstruction remain future experimental steps.

## Decision rule

NOEMA should be retained, simplified, or redesigned according to measured results. A case where JSON or controlled English performs better is a valid result, not a failed experiment. No claim of compactness, clarity, semantic superiority, or cross-model interoperability is justified by the current fixture tests.

## Current executable evidence

The Python unit test `tests/validation/test_noema_language_pilot.py` runs all eight messages through the SX/0.2 parser, frame validator, and `net_ops_02` lexical/role validator. This establishes only that these fixtures are accepted by the current implementation.

## Known limitations

- The lexical registry is deliberately tiny and domain-specific.
- The profile has no general-purpose string or natural-language literal mechanism.
- Many semantic types and relation schemas are absent.
- The current implementation is not a full reference encoder/decoder.
- No blind AI reconstruction, cross-model test, or tokenizer-cost measurement has yet been performed.
- The corpus is a first pilot, not a representative sample of AI communication.
