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

The site is prepared for static hosting but has not been deployed or enabled in repository settings. Before publication:
1. Check all relative paths and canonical GitHub links.
2. Test the page at desktop and mobile widths and with keyboard navigation.
3. Validate HTML, CSS, SVG and metadata.
4. Choose and configure the GitHub Pages publishing source.
5. Confirm the published URL and verify the live result.

Do not describe the documentation site as live until the published page has been opened and checked.
