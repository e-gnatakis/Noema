# NOEMA Documentation

**Status:** Documentation site source is in development; it is not yet published as a live website.

## Documentation website

- [Open the site source](index.html)
- [Stylesheet](styles.css)
- [AI-readable documentation index](llms.txt)
- [Site mark](assets/noema-mark.svg)

The site is intentionally static HTML and CSS with no build system, client-side JavaScript, third-party runtime dependencies, analytics, or external font requests. This keeps it lightweight, inspectable, accessible, and straightforward to host.

## Start here

- [Project overview](../README.md)
- [Foundations](../FOUNDATIONS.md)
- [Language design brief](../language/README.md)
- [Draft grammar](../specifications/language-v0.1/GRAMMAR.md)
- [Draft semantics](../specifications/language-v0.1/SEMANTICS.md)
- [Roadmap](../ROADMAP.md)
- [Research index](../research/README.md)
- [Governance](../GOVERNANCE.md)
- [Contributing](../CONTRIBUTING.md)
- [Security policy](../SECURITY.md)
- [Privacy and participant autonomy](PRIVACY_AND_PARTICIPANT_AUTONOMY.md)
- [Proposed ecosystem model](../architecture/ECOSYSTEM_MODEL.md)
- [Accepted ecosystem direction (ADR 0002)](../architecture/decisions/0002-language-first-ecosystem.md)
- [Project audit](PROJECT_AUDIT.md)

## Documentation principles

Every technical document should state:
- status: proposed, hypothesis, experimental, or verified;
- scope and intended audience;
- definitions and assumptions;
- dependencies on other specifications;
- known limitations and unresolved questions;
- evidence, tests, or references supporting its claims.

Specifications should be versioned and written so independent implementations can be tested for conformance. Research notes should distinguish literature findings from NOEMA's own hypotheses and results.

## Publishing

A GitHub Actions deployment workflow is provided at `.github/workflows/pages.yml`. It publishes the `docs/` directory from `main` when documentation changes, or when manually dispatched.

The repository owner must enable GitHub Pages once in **Settings → Pages → Build and deployment → Source → GitHub Actions**. The workflow does not claim that this repository setting has already been changed.

Before publication:
1. Merge the reviewed site source to `main`.
2. Enable GitHub Pages with the setting above.
3. Run or wait for the Pages deployment workflow.
4. Open the published URL and verify navigation, images, responsive layout and metadata.

Do not describe the documentation site as live until the published page has been opened and checked.
