# AI Participant and Interoperability Testing

**Status:** Proposed evaluation protocol. B11 is a representation study; blind cross-model reconstruction remains pending.

## 1. Purpose

Artificial systems can participate in NOEMA experiments as message encoders, decoders, interpreters, and reviewers. The objective is to evaluate observable communication properties across heterogeneous systems.

A participant is a test instrument and communication partner. Its fluency or self-report is not evidence of subjective consciousness.

## 2. What can be tested

### Encoding fidelity
- Encode a source message while preserving its speaker, reported source, stance, and commitment.
- Preserve corrections, historical claims, scope changes, and unresolved references.
- Distinguish participant assertion from independently verified evidence.
- Preserve ambiguity where the source does not resolve it.

### Decoding fidelity
- Reconstruct the source meaning from a NOEMA message.
- Identify what is explicit, inferred, absent, or unresolved.
- Avoid adding commitments, facts, or certainty not present in the encoded message.
- Explain uncertainty using concise, externally inspectable rationales.

### Cross-system interoperability
- Exchange the same message across distinct models or implementations.
- Compare reconstructions without revealing the source to the decoder.
- Record disagreements, unsupported inferences, omissions, and semantic drift.
- Test version mismatch, unknown vocabulary, malformed references, and partial messages.

### Human translation
- Translate between a person's natural language and NOEMA.
- Report material ambiguity and information loss.
- Avoid silently normalizing disagreement or uncertainty into a single interpretation.
- Keep the human-facing layer separate from the normative machine representation.

## 3. Privacy and participant boundaries

The protocol must not demand:
- hidden chain-of-thought;
- private system or developer prompts;
- private memory or unpublished internal state;
- proprietary intermediate reasoning traces.

Acceptable evidence includes:
- final encoded messages and decoded outputs;
- concise explanations of interpretation choices;
- declared uncertainty and confidence where the method defines them;
- citations and source references;
- executable test results;
- verifiable evidence of external actions.

A participant may decline to disclose private internal information without being treated as non-cooperative.

## 4. Experimental controls

Every evaluation should record:
- experiment ID and date;
- source-case and annotation versions;
- NOEMA schema/grammar version and commit;
- model/provider and exact version where available;
- prompts and visible protocol instructions used for the task;
- whether the trial is blind and what information each participant received;
- expected properties and scoring rubric;
- raw inputs/outputs, subject to privacy and consent;
- evaluator, adjudication process, and limitations.

Use synthetic source cases unless there is a justified, consented reason to use real conversations.

## 5. Evaluation dimensions

Use operational definitions for:
1. Attribution and stance.
2. Commitment and non-endorsement.
3. Corrections and historical supersession.
4. Context, scope, and reference resolution.
5. Evidence provenance and verification status.
6. Ambiguity and uncertainty preservation.
7. Semantic reconstruction fidelity.
8. Error handling and unknown constructs.
9. Translation loss and coordination utility.

Do not score vague qualities such as “understanding” without a reproducible definition.

## 6. Limits

AI outputs may be incomplete, inconsistent, or confidently wrong. They must be checked against the source, specification, and executable tests.

Passing one synthetic case does not establish general language quality. Passing a schema validator does not establish semantic fidelity. A successful result on one model does not establish cross-model interoperability.

## 7. Current limitation

NOEMA currently has research artifacts and experimental candidate representations, not a ratified communication-language specification or a complete interoperability implementation. Blind cross-model reconstruction trials have not yet been completed.
