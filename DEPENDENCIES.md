# Licensing and dependency policy

**Project licence:** Apache License 2.0, applied to original NOEMA project material unless a file or directory states otherwise.

NOEMA is intended to remain genuine open-source software. The project may be used, modified, redistributed, and incorporated into commercial products under the applicable licence terms. No payment, subscription, proprietary runtime, or paid development service is required to use the repository's current reference implementation.

## Building our own libraries

We should create NOEMA-native libraries when they provide a meaningful language capability, a stable abstraction, or independence from an external implementation. Candidate areas include:
- core collections and data structures;
- text and Unicode processing;
- parser and syntax utilities;
- semantic and representation primitives;
- standard-library modules;
- serialization and interoperability adapters;
- compiler and developer tooling.

A library should be created because it solves a defined problem and can be maintained and tested—not simply to avoid every external dependency. Cryptography, compression, operating-system interfaces, and other security-sensitive or highly specialised foundations should generally use mature implementations unless a compelling technical case supports a native alternative.

## Third-party dependency rules

Before adding a dependency, record:
1. package and exact version or version range;
2. upstream source and maintainer;
3. licence identifier and licence text/source;
4. direct or transitive status;
5. purpose and why a standard-library or existing NOEMA component is insufficient;
6. security and maintenance considerations;
7. required notices or attribution.

Prefer established, actively maintained, permissively licensed dependencies (for example MIT, BSD-2-Clause, BSD-3-Clause, ISC, or Apache-2.0) where technically appropriate. Other OSI-approved licences may be considered case by case. Do not assume that every licence is compatible with every distribution model. Flag copyleft, source-availability, network-copyleft, non-commercial, source-available, custom, or unclear terms for review before adoption.

Do not add a dependency merely because it is convenient. Avoid unnecessary runtime dependencies and keep the reference kernel dependency-free where practical.

## Reproducibility and transparency

- Pin or constrain dependencies deliberately and maintain a lockfile when the packaging workflow requires one.
- Distinguish runtime, development, test, build, and optional dependencies.
- Keep a software bill of materials or dependency inventory as the project grows.
- Do not copy third-party code or data into the repository without checking its licence and preserving required notices.
- A dependency being free of charge does not by itself mean it is open source or legally reusable.

## Scope and limitations

Apache-2.0 applies to original NOEMA contributions. Third-party components retain their own licences. The project name and branding are not automatically licensed as trademarks by the software licence. This policy is engineering guidance, not legal advice; unusual licence combinations or substantial third-party imports require review.


## GitHub Actions supply-chain policy

- Pin third-party and first-party Actions to a full commit SHA in workflow files; include the upstream release tag in a trailing comment for human readability.
- Review upstream repository, exact commit, release notes, permissions, runtime requirements and transitive action dependencies before upgrades.
- Use the narrowest workflow/job permissions and explicit timeouts.
- Dependabot may propose updates, but a version update is not accepted without reviewing the resulting commit and workflow diff.
- Full-SHA pinning makes the referenced action revision immutable from the workflow's perspective; it does not prove the upstream code is safe or remove the need for review.


## Static security analysis

The repository includes a GitHub CodeQL workflow for the Python reference implementation. The workflow and CodeQL action are pinned to immutable upstream commit SHAs. Findings must be triaged and fixed or documented; a clean scan is not proof of security.
