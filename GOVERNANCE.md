# NOEMA Governance

**Status:** Proposed initial governance; subject to community review.

## Purpose

Governance exists to protect the project's openness, technical integrity, security, and ability to evolve. It should not create a central authority over the vocabularies, identities, or private decisions of independent NOEMA participants.

Project governance and the autonomy model of systems built with NOEMA are related but distinct. A repository maintainer's authority over project infrastructure does not imply authority over every entity implemented with the technology.

## Roles

### Contributors
Anyone may propose issues, research, documentation, tests, or code under the project's contribution rules.

### Maintainers
Maintainers are responsible for repository health, review quality, releases, security coordination, and enforcing published project policies. Maintainer privileges should be limited to what is needed for those duties.

### Proposal authors and reviewers
Authors explain changes and evidence. Reviewers assess correctness, scope, risks, compatibility, and consistency with accepted principles. Review is not a requirement to agree with the author.

## Decision process

1. Open a discussion or issue describing the problem.
2. Identify affected specifications, principles, and users.
3. Present alternatives and trade-offs.
4. Invite review, including security or formal-methods review when appropriate.
5. Record the decision and rationale in an Architecture Decision Record (ADR) or equivalent.
6. Define migration and compatibility consequences.
7. Revisit decisions when new evidence warrants it.

Small editorial changes may use lightweight review. Changes to foundational principles, public interfaces, security boundaries, or compatibility require explicit rationale and broader review.

## Project integrity

- Do not present proposals as implemented features.
- Do not suppress material negative results.
- Do not use project branding to imply endorsement of unsupported claims.
- Disclose conflicts of interest relevant to decisions.
- Preserve a public record of significant decisions and reversals.
- Provide a documented route for reporting conduct and security concerns.

## Disagreement and appeals

Technical disagreement should be addressed through evidence, experiments, explicit assumptions, and recorded rationale. Where consensus is not possible, maintainers should explain the decision and its scope. A decision may be revisited through new evidence or a documented proposal.

## Future governance

The project should begin with a small, transparent process rather than inventing a complex foundation or token-based governance system before there is a community that needs one. Governance can become more distributed as the contributor base and operational responsibilities justify it.


## Pull request lifecycle and merge discipline

Pull requests are reviewable units of work, not indefinite storage for unfinished ideas.

- Keep each PR focused on one coherent change and state its scope, evidence, test status, limitations, and dependencies.
- Use **Draft** while work is incomplete or not ready for review. Mark it ready only when the author believes the stated scope is complete and the review materials are present.
- Every open draft must have a concrete next action. Revisit stale drafts; close or supersede work that is no longer relevant rather than allowing an unexplained backlog to accumulate.
- A stacked PR must identify its parent and dependency. Do not merge a child before its parent. Once a parent is merged, rebase or retarget the child onto the updated base and rerun relevant checks.
- Prefer branches based on `main` for work that is genuinely independent. Do not create artificial dependencies between unrelated research and implementation tasks.
- Before merging, verify the exact head commit, scope alignment with accepted project decisions, relevant automated checks, review findings, and documentation/status accuracy.
- Require independent review for semantic contracts, normative specifications, security-sensitive changes, and public compatibility commitments. Small editorial-only changes may use maintainer self-review when no substantive project decision is being made.
- A green test run proves only the properties exercised by those tests. Structural validation must not be presented as semantic conformance or interoperability evidence.
- GitHub's mergeable status indicates merge mechanics, not technical approval. A mergeable PR can still be incomplete, incorrect, or out of scope.
- Do not merge a proposal merely to clear the open-PR list. Merge only when its acceptance criteria are met; otherwise keep it clearly marked as experimental, deferred, or blocked.
