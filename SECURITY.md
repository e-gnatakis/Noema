# NOEMA Security Policy

**Status:** Initial policy for a research-stage repository.

## Scope

Security reports may concern source code, specifications, build and release workflows, dependencies, identity and permission models, memory and persistence, communication protocols, or published infrastructure.

## Reporting a vulnerability

Please do not publish exploitable details in a public issue before maintainers have had a reasonable opportunity to assess the report.

Use GitHub's private vulnerability reporting feature for this repository if it is enabled. If it is unavailable, contact the repository owner through a private channel listed on the GitHub profile. Include:
- affected component and version or commit;
- impact and realistic attack conditions;
- steps to reproduce or a minimal proof of concept;
- any suggested mitigation.

Do not include real credentials, private user data, or unrelated sensitive information.

## Handling

Maintainers should acknowledge reports, assess severity and affected versions, coordinate a fix, and publish an advisory when appropriate. Timelines depend on severity, exploitability, and maintainer capacity; no response-time guarantee is implied by this initial policy.

## Security expectations

- Treat all external input as untrusted.
- Apply least privilege and explicit capability boundaries.
- Scope and expire permissions where appropriate.
- Make revocation behaviour explicit.
- Protect secrets and sensitive memory.
- Validate identity and provenance claims.
- Test denial paths as carefully as success paths.
- Document trust assumptions and residual risks.

## Research-stage warning

NOEMA is not currently a production security platform. Do not use future or experimental components to protect valuable assets or sensitive data without an independent assessment appropriate to the deployment.
