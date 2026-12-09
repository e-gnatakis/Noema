# Contributing to NOEMA

Thank you for considering a contribution.

NOEMA is an open research and engineering project. We value careful reasoning, reproducibility, clear disagreement, and honest descriptions of what has and has not been demonstrated.

## Before contributing

- Read [README.md](README.md) and [FOUNDATIONS.md](FOUNDATIONS.md).
- Check existing issues and proposals to avoid duplicating work.
- For substantial changes, open an issue or proposal before implementation.
- Identify whether the contribution is research, a hypothesis, a specification, an implementation, or documentation.

## What a useful contribution includes

Where applicable, explain:
1. The problem being addressed.
2. The evidence or observations motivating the change.
3. Definitions and assumptions.
4. Alternatives considered.
5. Security, privacy, and ethical implications.
6. Compatibility and migration impact.
7. Tests, reproducibility instructions, and known limitations.

## Research contributions

Separate established results from interpretation and speculation. Cite primary sources where possible. Record negative results and methodological limitations. Do not claim that a system is conscious based solely on language behaviour, self-report, or task performance.

## Licensing and contributions

Original NOEMA project material is licensed under Apache License 2.0 unless a file or directory states otherwise. By intentionally submitting a contribution for inclusion, you agree that it is submitted under Apache-2.0, consistent with Section 5 of the licence, unless you clearly state otherwise before submission and the maintainers agree to the alternative. No separate contributor licence agreement is currently required. Do not submit code, documentation, datasets, or other material unless you have the right to contribute it under these terms. Third-party material must retain its original licence and notices; see [DEPENDENCIES.md](DEPENDENCIES.md).

## Code contributions

- Keep changes focused and reviewable.
- Add tests for changed behaviour.
- Avoid unnecessary dependencies.
- Do not introduce network calls, telemetry, or data collection without explicit documentation and review.
- Never commit secrets, credentials, personal data, private user conversations, hidden reasoning, private prompts, or internal state.
- Comments and docstrings should explain invariants, non-obvious decisions, data shapes, and security assumptions; avoid narrating obvious code.
- Preserve the privacy of human and artificial participants. A request for test evidence is not a request for private internal reasoning.
- Document unsafe or experimental capabilities clearly.
- Prefer reproducible builds and pinned dependency versions.

## Specifications

A specification change should define terms, expected behaviour, error cases, security considerations, and compatibility implications. Ambiguity should be intentional and documented, not accidental.

## Pull requests

A pull request should state:
- what changed and why;
- how it was tested;
- what remains untested;
- any security or privacy implications;
- whether documentation or specifications also need updates.

A passing test suite is evidence for the tests that ran; it is not proof of properties the tests do not cover.

## Respectful collaboration

Critique ideas and evidence, not people. Good-faith disagreement is welcome. Harassment, threats, discrimination, and deliberate disruption are not.
