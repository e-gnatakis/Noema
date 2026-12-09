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

## Code contributions

- Keep changes focused and reviewable.
- Add tests for changed behaviour.
- Avoid unnecessary dependencies.
- Do not introduce network calls, telemetry, or data collection without explicit documentation and review.
- Never commit secrets, credentials, personal data, or private user conversations.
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
