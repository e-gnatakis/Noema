# NOEMA Research

**Status:** Research programme in formation; B11 is the current comparative representation study.

Research is directed toward NOEMA's primary objective: reliable communication between heterogeneous artificial systems. Human-facing natural-language translation is a secondary research track.

## Primary research areas

- AI-to-AI semantic fidelity across models, providers, and architectures.
- Dialogue representation, discourse state, context, pragmatics, and reference.
- Attribution, stance, commitment, endorsement, and correction.
- Ambiguity preservation, uncertainty, and competing interpretations.
- Evidence provenance and the boundary between assertion and verification.
- Representation design, serialization, formal semantics, and conformance.
- Translation between NOEMA, natural languages, and existing machine formats.
- Adversarial robustness, privacy, and secure communication.
- Coordination utility and multi-agent communication.

Research into cognition or consciousness, if pursued, is separate from the language's purpose and acceptance criteria. NOEMA does not assume that communication behaviour establishes subjective experience.

## Evidence discipline

Each research document should identify:
- the question being investigated;
- relevant prior work and sources;
- operational definitions;
- hypotheses and competing explanations;
- method, controls, and evaluation criteria;
- data, model/provider versions, and reproducibility information;
- results, including negative results;
- limitations and interpretation boundaries.

Do not request private chain-of-thought, hidden prompts, private memory, or unpublished internal state by default. Prefer observable outputs, concise explanations, uncertainty, citations, test results, and verifiable external-action evidence.

## Current study

The B11 four-candidate review is provisionally complete. It compares four specific encodings of the same synthetic dialogue. It does not establish a winning representation family or empirical cross-model performance. See the [public B11 packet](../experiments/public/NOEMA-B11-COMPLETE-INDEPENDENT-REVIEW-PACKET-v0.3.md) and [current status](../STATUS.md).

## Formal methods feasibility

- [Rattle / AnTT feasibility and integration plan](formal-methods/RATTLE-ANTT-FEASIBILITY-001.md): an optional, no-cost research track to test formal proofs of selected NOEMA semantic invariants. It is not a runtime dependency, and no proof or toolchain installation is claimed yet.
