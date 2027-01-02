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


## Pull request readiness checklist

Before marking a PR ready for review, confirm that it:

- [ ] Has one clear purpose and a scope consistent with the current project foundations and accepted ADRs.
- [ ] Identifies its parent PR or other dependencies, or states that it is independent.
- [ ] Describes what changed, why it changed, and what remains unresolved.
- [ ] Reports exact tests/checks run and does not imply that unrelated properties were tested.
- [ ] Updates affected documentation, specifications, and status records.
- [ ] Contains no private conversations, credentials, personal data, or undisclosed third-party material.
- [ ] Includes the required independent review for semantic, normative, security-sensitive, or compatibility-affecting changes.

Keep incomplete work in Draft. A PR should be marked ready when it is ready for substantive review, not merely because its branch exists.

## Toolkit changes

Identify the authors and source of each contribution, any third-party terms and your permission to contribute. Offer original toolkit code under Apache-2.0 and original guide prose under CC BY 4.0. Document new data separately. Do not copy participant material into releases. A new release needs a reviewed path and hash manifest, an updated grant and a clean rebuild. Preserve earlier license records.
