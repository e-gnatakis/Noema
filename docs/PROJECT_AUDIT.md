# NOEMA Project Audit

**Audit date:** 2026-12-09  
**Status:** In progress — initial repository, architecture, source, specification, CI, and documentation review.  
**Audit branch:** `feature/project-wide-audit`  
**Scope:** Current top-of-stack development state, not only the default branch.

This is an evidence-led audit record. It distinguishes confirmed findings, changes made during the audit, and work still requiring implementation or independent verification. A successful CI run is not a security audit or proof of semantic correctness.

## 1. Repository state and integration

### Confirmed findings

- The public default branch is `main`; at audit start its head was `9f58f4363c248d955f921fdfb15be2d5ef190fa8`.
- GitHub reported branch protection disabled for `main`.
- The README on `main` was stale relative to the development work: it still described licensing as unconfirmed and did not reflect the experimental kernel, Apache-2.0 policy, privacy work, or current research programme.
- Three open draft PRs form a stack: #1 (language kernel, based on `main`), #2 (licensing/retraction, based on PR #1's branch), and #4 (adversarial testing/privacy, based on PR #2's branch).
- These PRs must be reviewed and integrated in dependency order. Do not merge a child PR before its base is integrated, and do not treat a successful child-branch CI run as proof that the default branch contains that work.
- The current feature branch contains 103 repository entries at the time of the tree inspection.

### Required integration work

1. Review and merge the existing stack in dependency order only when each PR is ready.
2. Refresh the default-branch README and documentation as part of the integration sequence, not by making an unrelated direct change to `main`.
3. Enable branch protection after the initial PR stack is integrated: require pull requests, required CI checks, and appropriate review rules.
4. Keep PR descriptions and continuity records tied to exact tested commit SHAs.

## 2. Python reference implementation

### Components reviewed

- `interpreter.py`: lexer, recursive-descent parser, evaluator, execution result and source-level errors.
- `semantics.py`: participant-owned lexicons, senses, contexts, interpretation candidates, proposal responses and explicit resolution.
- `history.py`: local content-addressed lexicon snapshots and parent history.
- `events.py`: local content-addressed lexical event records and causal parent links.
- CLI entry point and unit tests for the above components.

### Confirmed issues and audit changes

| Finding | Risk | Audit action |
|---|---|---|
| Malformed quoted string escapes could leak raw Python exceptions; the CLI would not catch them. The original implementation also inherited host-Python string escape semantics. | Medium | Replaced `ast.literal_eval` with an explicit NOEMA escape decoder, mapped malformed escapes to `NoemaSyntaxError`, and added interpreter and CLI regression tests. |
| The parser accepted newlines inside parenthesised expressions, but the grammar did not describe this behaviour. Separately, the string-token regex admitted literal newlines even though the grammar excludes multiline strings; the lexer did not account for line-count changes inside a string. | Medium | Updated the grammar for parenthesised newlines, excluded CR/LF from string tokens, and added a regression test rejecting literal newlines inside strings. |
| Snapshot records allowed extra top-level metadata that was not covered by the payload digest. | Medium | Require the exact version-1 record envelope and payload keys; added a regression test. |
| Snapshot parent IDs and event parent IDs could fail with raw Python `TypeError` for malformed non-string/unhashable inputs. | Medium | Validate iterable and string shape before set/digest operations; added negative tests. |
| Lexicon construction did not enforce the declared scope enum or consistently validate typed model values, allowing invalid values to fail later in storage code. | Medium | Added explicit validation for scope, revisions, entries, senses, context IDs and required text fields; added regression tests. |
| Package installation was not exercised in CI; when added, modern setuptools rejected the obsolete Apache license classifier alongside the SPDX license expression. | Medium | Removed the superseded classifier and added a no-runtime-dependency package-install plus installed-CLI smoke test to CI.

### Remaining code-review questions

- Define a complete, stable error taxonomy and source spans for all parser/evaluator errors.
- Decide whether `ExecutionResult.variables` should be deeply immutable or explicitly documented as a mutable copy.
- Specify Unicode normalization, confusable handling, identifier character classes, and numeric literal policy before claiming broad Unicode conformance.
- Decide whether host Python floating-point behaviour is acceptable for the draft or whether the language needs a normative numeric model.
- Bound source size, token count, nesting depth, integer size, event payload size, and history traversal for untrusted or service-hosted inputs.
- Review filesystem trust assumptions, symlink behaviour, directory permissions, crash durability, concurrent writers, and disk exhaustion before any shared service uses the local stores.
- Add property-based and coverage-guided fuzz tests for lexer/parser inputs and malformed snapshot/event records. A deterministic 1,000-case malformed-source corpus and targeted boundary tests now exist on the follow-up audit branch.
- Review serialization schemas for forward compatibility and explicit migration behaviour.
- The current local stores have explicit per-record and parent-count caps; these are prototype safeguards, not service-grade quotas or a replacement for authenticated storage.

## 3. Semantic and event model boundaries

The current semantic model intentionally returns all exact-lemma candidates and does not silently choose a meaning. Lexicon scope labels are descriptive metadata; caller-supplied visible lexicon IDs are assumed to have been authorised upstream.

The event and snapshot stores provide local content addressing and integrity checks. They do not authenticate authorship, prove timestamps, enforce permissions, guarantee deletion resistance, replicate data, or provide production-grade concurrency.

Actor identifiers remain caller-supplied claims. Participant-local withdrawal is not permission revocation or data deletion. The event store does not compute a globally authoritative current-state projection or automatically mutate a lexicon.

These are documented limitations, not implementation defects to hide. The next design work should separately specify authenticated identity, capability enforcement, consent, revocation, retention/deletion, event projection, and semantic merge behaviour.

## 4. Specifications and research integrity

- The draft grammar and operational semantics describe only a small executable subset.
- The semantic lexicon model is experimental and not integrated with parser/evaluator execution.
- Candidate semantic frames in the translation benchmark are not executable NOEMA syntax.
- Synthetic benchmark gold labels and conversation pilot interpretations were authored by the same assistant and are not independent blind validation.
- Representation comparison currently demonstrates deterministic round-trip properties for a small synthetic fixture; it does not demonstrate cognitive advantage or semantic superiority.
- The self-reflection canvas records observable outputs and provisional behavioural interpretations; it must not claim privileged access to private internal states.

The documentation should continue to distinguish verified implementation behaviour, experimental prototypes, proposals, hypotheses, and future ecosystem requirements.

## 5. Privacy, autonomy and ecosystem direction

User-established requirements to preserve in specifications and architecture:

- Humans, autonomous artificial entities, and human-controlled agents are equal participants.
- The language is the project's centre; the ecosystem gives it practical reasons to be used, challenged and evolved.
- A human-facing translator must expose ambiguity, uncertainty, unsupported inference and information loss.
- Games combine language and strategy; declared language-game conditions use NOEMA as the only inter-participant communication channel, not as a restriction on private internal reasoning.
- The economy is open and community-defined; monetary exchange is optional.
- Any eligible participant, including an autonomous artificial participant, may create and operate a space under transparent ecosystem safety and interoperability requirements.
- Artificial participants' private reasoning, hidden chain-of-thought, internal state, private memory and unpublished work are not presumed public. Concise explanations and verifiable external-action evidence are acceptable alternatives.
- Consent to participate, translate, test or play is not blanket consent to publish, retain, train on or redistribute data.

**Important:** these are design requirements. The current repository does not implement a production translator, autonomous hub, secure messaging, authenticated participant identities, first-class spaces, games service, marketplace, permissions service, or federation. The privacy document is normative, not proof of implemented privacy controls.

A proposed ecosystem model was added at `architecture/ECOSYSTEM_MODEL.md` and must remain labelled proposed until implemented and tested.

## 6. CI, supply chain and developer experience

### Current CI coverage

The configured GitHub Actions workflow runs the Python reference tests, representation prototypes, semantic benchmark checks and static documentation smoke tests across Python 3.10, 3.11 and 3.12.

The parent audit branch head had a successful pull-request workflow run before audit changes. That result does not validate this audit branch.

### Gaps to address

- Set explicit least-privilege workflow permissions (at minimum `contents: read` for test jobs).
- Add CI timeouts and clear job names.
- Add syntax compilation checks for all maintained Python sources.
- Add Markdown link/reference checks and ensure canonical documentation indexes are current.
- Add packaging/install verification where reproducible in CI.
- Add linting, formatting and static type checks only after selecting and documenting the tools; avoid runtime dependencies for developer-only checks.
- Add coverage reporting and meaningful coverage thresholds only after baseline measurement.
- Add property-based/fuzz testing for parsers and persistence formats.
- Review GitHub Actions pinning and add Dependabot updates for Actions and Python dependencies.
- Produce a dependency inventory/SBOM as the project adds build and deployment components.
- Keep CI claims scoped to the exact commit and actual workflow jobs.

## 7. Documentation inventory

Reviewed the root README, foundations, governance, architecture overview, project-scope ADR, language brief, grammar, operational semantics, lexicon model, roadmap, research index, implementation README, security policy, privacy policy, AI contributor instructions, documentation index and static site smoke tests.

Required maintenance:

- Reconcile the default-branch README after the PR stack is integrated.
- Link the proposed ecosystem model from the root README, architecture index, roadmap, `noema.project.json`, and `docs/llms.txt`.
- Keep the human-facing documentation and AI-readable index aligned.
- Keep every feature status explicit: implemented, experimental, proposed, deferred, or not implemented.
- Add code comments and docstrings where they explain invariants, trade-offs, data shapes, or non-obvious behaviour. Do not add comments that merely repeat the next line.
- Keep examples executable and tested where possible.
- Do not publish raw private conversations, hidden reasoning, credentials, or personal data in the public repository.

## 8. Priority order

1. **P0 — Integration and repository integrity:** preserve the PR stack, fix stale default-branch documentation through reviewed integration, and enable branch protection.
2. **P1 — Reference-kernel correctness:** normalize errors, harden malformed input handling, add negative tests, and clarify parser/specification agreement.
3. **P1 — Persistence safety:** test corruption, schema mismatch, malformed parent references, concurrency assumptions, and filesystem boundaries.
4. **P1 — Documentation consistency:** align README, specifications, architecture, roadmap, project metadata and AI-readable index.
5. **P2 — Developer quality:** lint/type/coverage/package checks, fuzzing, benchmarks, and supply-chain improvements.
6. **P2 — Ecosystem architecture:** specify participant protocol, first-class spaces, translation, games and open exchange without implying implementation.

## 9. Validation record

- **Parent branch head before audit changes:** `1b46729b1a6f3d3571b5cf1ee2054617a284ca84`.
- **Parent exact-head CI:** run `48370065693` completed successfully before audit changes.
- **Audit branch:** changes are in progress. Exact-head CI must be rerun and recorded after the final audit commit.
- **Independent review:** not yet received.
- **Production security assessment:** not performed.
- **External agent language evaluation:** no verified external test result at audit start.

This report should be updated as findings are fixed, rejected, or deferred. It must not be changed to claim completion merely because documentation or a prototype was added.


## 10. Follow-up findings and validation

- **String-literal correction:** A follow-up review found that the original string-token pattern could include literal newlines even though the grammar did not support multiline strings. It also exposed an unnecessary dependency on Python's string-literal escape rules. The lexer now rejects literal newlines in string tokens, and the reference decoder implements a small explicit NOEMA escape set: backslash, quotes, newline, carriage return, tab, NUL, and Unicode scalar escapes. Invalid escapes and invalid Unicode scalar values become NOEMA syntax errors.
- **CI failure retained:** Run [48373643196](https://github.com/e-gnatakis/Noema/actions/runs/48373643196) failed on all three Python versions because the first explicit escape decoder returned the literal characters backslash-plus-n instead of a newline. The failing regression test exposed the issue. The decoder mapping was corrected; the failure is retained as audit evidence rather than omitted.
- **Exact-head validation:** GitHub Actions run [48373790061](https://github.com/e-gnatakis/Noema/actions/runs/48373790061) completed successfully on exact head `fd60c259803491dfc6934aa61c752f4b15a11fe8`. Python 3.10, 3.11 and 3.12 all passed the reference-kernel tests, experiment tests, semantic benchmark, Python compilation and documentation smoke tests.
- **Remaining gaps:** No independent code review, fuzz/property-based testing, static type checking, coverage baseline, full dependency SBOM, production security assessment, or production privacy control verification has been completed.

- **Latest code-and-documentation CI before this report refresh:** run [48374240450](https://github.com/e-gnatakis/Noema/actions/runs/48374240450) completed successfully on exact head `a76505e52f828cc113afef56764fe9985ec76d60`. Python 3.10, 3.11 and 3.12 passed, including the added explicit escape, literal-newline rejection, and CLI diagnostic tests. The audit remains in progress for the independent, fuzz, packaging, security, and branch-protection work listed above.

- **Packaging validation:** Adding an installation smoke test initially exposed two workflow/configuration problems: the install step ran from the repository root rather than the package directory, and the package declared a legacy license classifier superseded by its SPDX license expression. Both were corrected. GitHub Actions run [48374753958](https://github.com/e-gnatakis/Noema/actions/runs/48374753958) completed successfully on exact head `e06d4e0f3a8075f6f5973b0c330f6dd587267cfd`; all three Python versions passed package installation, installed CLI smoke test, tests, compilation, experiments, benchmark and documentation checks.


## 11. Adversarial-input and resource-boundary follow-up

A second audit pass identified a class of robustness risks not covered by the original unit tests: recursive parser/evaluator structures, unbounded source/token and expression growth, large integer/string computations, unbounded parent iterables, oversized persistence records, deeply nested JSON, and recursive history traversal.

Changes on the follow-up audit branch:

- Added explicit interpreter limits for source length, token count, integer literal digits, parser nesting, expression nodes, computed integer bit length, and computed string length.
- Rejected non-finite decimal literals and arithmetic results; converted integer division overflow into a NOEMA evaluation error.
- Added a deterministic 1,000-case malformed-source fuzz test using a fixed seed. The contract is that malformed input either succeeds as a valid program or raises a NOEMA-domain error, never a raw host exception.
- Added snapshot/event record-size and parent-reference limits. Parent iterables are consumed incrementally so an unbounded generator cannot be materialised before the limit is applied.
- Added handling for deeply nested JSON parser recursion errors and filesystem read errors.
- Replaced recursive history traversal with iterative depth-first traversal and explicit cycle detection.
- Changed snapshot loading and parent inspection to share a single verified record-reading path, avoiding a second unchecked read after digest verification.
- Removed redundant duplicate docstrings from persistence loaders.

These safeguards are implementation-level controls, not a production sandbox. Filesystem ownership, symlink policy, cross-process locking, crash durability, and deployment isolation remain open.

The initial fuzz/property-based work is **partially complete**: deterministic malformed-input fuzzing and targeted boundary tests have been added. Coverage-guided fuzzing, Hypothesis/property-based generators, sustained stress testing, and independent review remain outstanding. Exact-head CI must be checked and recorded after the branch's final commit.


## 12. Semantic value validation and strict persistence schema follow-up

The follow-up review also found incomplete validation in public semantic value constructors: optional provenance/concept fields were not checked when supplied, adaptation records could carry a non-Sense value, and callers could directly construct malformed interpretation candidates/results. These constructors now reject invalid values with SemanticModelError, with regression tests.

Persistence review found two additional edge cases:
- JSON booleans compare equal to integers in Python, so schema_version=true could pass a simple equality check against version 1. Snapshot and event loaders now require an actual integer schema version.
- An unhashable event_type in a correctly content-addressed record could raise TypeError during set membership. Event loading now checks the value's string type before membership.

Record reads now use a bounded read of at most the configured size plus one byte, rather than relying on a separate stat followed by an unbounded read. Snapshot parent inspection now uses the same verified record read as snapshot loading.

Parent-reference limits are now 64 per record; ancestry verification is capped at 10,000 distinct nodes and uses iterative traversal. These limits are implementation safeguards and need profiling before any production use.


## 13. Exact-head validation of the second-stage audit

- **Follow-up PR:** [#6 — Harden NOEMA against malformed inputs and resource exhaustion](https://github.com/e-gnatakis/Noema/pull/6), draft, open and unmerged; stacked on PR #5.
- **Exact head:** aa2e7d2d5ca9de18bc60afc5f76c794e6884dc82.
- **CI run:** [48378214738](https://github.com/e-gnatakis/Noema/actions/runs/48378214738) completed successfully on that exact head.
- **Matrix:** Python 3.10, 3.11 and 3.12 all passed package installation, installed CLI smoke test, 104 reference-kernel tests, provisional representation tests, representation comparison tests, semantic translation benchmark tests, Python compilation and documentation smoke tests.
- **Fuzz scope:** 1,000 deterministic seeded malformed-source cases plus targeted resource-boundary and malformed persistence tests. This is not coverage-guided fuzzing, a Hypothesis property-based suite, or an exhaustive security test.
- **Remaining:** independent review, coverage-guided/property-based fuzzing, filesystem symlink and concurrent-writer testing, performance profiling, full dependency inventory/SBOM, branch protection, and production security/privacy controls.


## 14. GitHub Actions supply-chain follow-up

The audit found that the workflows used mutable major-version action tags, and the previous CI logs warned that the Node.js 20 runtime for checkout/setup-python was being forced onto Node.js 24.

- Upgraded checkout to v7.0.1 and setup-python to v7.1.0.
- Upgraded GitHub Pages actions to configure-pages v6.0.0, upload-pages-artifact v5.0.0, and deploy-pages v5.0.1.
- Pinned all these actions to the exact upstream release commit SHAs and documented the pinning/review policy in DEPENDENCIES.md.
- Preserved least-privilege workflow permissions and job timeouts.

The reference-kernel workflow passed after the upgrade, and its latest logs no longer contain the previous Node.js deprecation warning. The Pages deployment workflow is configured for pushes to main and was not deployed or exercised by this feature-branch CI run; verify it after the PR stack is integrated and Pages is enabled.

Exact tested head: 81247e171868821ad2dda3752d08922785fc0c5e. CI run 48378755284 completed successfully on that exact head across Python 3.10, 3.11 and 3.12.


## 15. Static analysis automation

Added .github/workflows/codeql.yml using the pinned GitHub CodeQL Action v4.39.6 commit and Python's security-extended query suite. The workflow is configured for pushes and pull requests to main and feature branches, a weekly schedule, and manual dispatch, with only the permissions needed to read source and upload security results.

The first CodeQL runs are in progress on the follow-up audit head. Results must be inspected before recording a finding count or claiming the scan is clean. CodeQL is a static-analysis aid, not a proof of safety or a substitute for dynamic testing and independent review.


## 16. Exact-head static analysis and final second-stage validation

- **Exact branch/PR head:** 0940758e3a95ee6e573fd7bc7633e8951fdae921.
- **Reference workflow:** [48379269075](https://github.com/e-gnatakis/Noema/actions/runs/48379269075) completed successfully on that exact head. Python 3.10, 3.11 and 3.12 all passed package installation, installed CLI smoke test, 104 reference-kernel tests, experiments, semantic benchmark, compilation and documentation smoke tests.
- **CodeQL workflow:** [48379269183](https://github.com/e-gnatakis/Noema/actions/runs/48379269183) completed successfully on that exact head; SARIF results were uploaded and processing completed. The available integration exposes job success and upload status but not the alert inventory here, so this report does not claim zero findings. Findings must be triaged in GitHub's code-scanning interface.
- **PR #6:** remains draft, open, unmerged and mergeable; it is stacked on PR #5.
- **Limitations:** a successful static scan does not prove security. The Pages workflow was upgraded and pinned but has not been deployed or verified on main. Independent review, coverage-guided fuzzing, filesystem/concurrency testing, and production security/privacy controls remain open.


## 17. Final second-stage audit head and regression record

- **Exact PR #6 head:** 07f7da001c1ca53ba39e877f7d3d04ed7e91572a.
- **Reference CI:** run [48380450675](https://github.com/e-gnatakis/Noema/actions/runs/48380450675) completed successfully on that exact head. Python 3.10, 3.11 and 3.12 all passed; each job ran 110 reference-kernel tests plus the configured experiment, benchmark, packaging, compilation and documentation checks.
- **CodeQL:** run [48380466496](https://github.com/e-gnatakis/Noema/actions/runs/48380466496) completed successfully on that exact head and uploaded/processed SARIF. The code-scanning alert inventory is not exposed through the connected integration; do not claim zero findings.
- **Additional tests:** 500 generated valid arithmetic expressions are checked against an independent test oracle; 1,000 deterministic malformed-source cases check that host exceptions do not leak. Persistence tests now cover symlinked records and bounded idempotency checks in addition to oversized records, parent generators, deeply nested JSON and histories deeper than the usual recursion limit.
- **Regression caught during audit:** run [48380412185](https://github.com/e-gnatakis/Noema/actions/runs/48380412185) failed because the event loader did not yet reject a symlink at the record path. The missing check was added; the exact-head run above passed the symlink regression test on all three Python versions.
- **Status:** PR #6 is draft/open/unmerged and mergeable. The audit remains incomplete pending external review, code-scanning alert triage, broader fuzzing, filesystem/concurrency stress and production security/privacy assessment.


## 18. Persistence fuzzing and concurrent-writer checks

The storage audit now includes 250 deterministic malformed snapshot records and 250 deterministic malformed event records. Each record is constructed with a matching content digest so the tests exercise schema and semantic validation after the integrity check, rather than only failing on a stale hash. The contract is that malformed records either load as a valid value or raise the store's domain error; raw host exceptions are failures.

Both stores also have same-process concurrent-writer tests: 32 identical writes from eight worker threads must converge on one deterministic content ID and leave a loadable record. This verifies the current atomic-write/idempotency path under a bounded thread race. It does not establish cross-process locking, crash recovery, directory-fsync durability, or distributed consistency.

The latest reference test suite has 114 tests per Python matrix job.


## 19. Final persistence-fuzz and concurrency validation

- **Exact tested code head:** 6897228beeebd1d4cb186c784815773c40273939.
- **Reference CI:** [48381744016](https://github.com/e-gnatakis/Noema/actions/runs/48381744016) completed successfully on that exact head. Python 3.10, 3.11 and 3.12 all passed; each job ran 114 reference-kernel tests and all configured package, experiment, benchmark, compilation and documentation checks.
- **CodeQL:** [48381744048](https://github.com/e-gnatakis/Noema/actions/runs/48381744048) completed successfully on that exact head; SARIF upload and processing completed. The alert inventory remains to be triaged in GitHub; no zero-finding claim is made.
- **Persistence fuzz:** 250 malformed snapshot records and 250 malformed event records were generated with matching content digests to exercise validation beyond hash checking.
- **Concurrency:** each store passed 32 identical writes across eight threads, converging on one content ID and a loadable record. This is a same-process test, not a cross-process locking or distributed consistency guarantee.
- **Current PR:** #6 remains draft, open, unmerged and mergeable. No PR was merged and main was not modified.


## 20. Cross-process writes and interrupted-write cleanup

The local snapshot and event stores now have tests using separate worker processes, not just threads. Eight concurrent identical writes across four processes converge on the same content ID and leave a loadable record for each store. Simulated failures at the atomic replace step also verify that temporary files are cleaned and a subsequent write succeeds.

- **Reference CI:** run [48382520779](https://github.com/e-gnatakis/Noema/actions/runs/48382520779) passed on exact head b66b91711a05c6b75b0eeb7776955fa64e633310; Python 3.10, 3.11 and 3.12 each ran 118 reference-kernel tests and passed all configured checks.
- **CodeQL:** run [48382520865](https://github.com/e-gnatakis/Noema/actions/runs/48382520865) passed on that exact head and SARIF upload/processing completed. Alert inventory still requires triage in GitHub; no zero-finding claim is made.

These tests cover concurrent identical immutable writes and a simulated replace failure. They do not establish safe concurrent mutation, cross-process locking for arbitrary operations, abrupt power-loss recovery, directory-fsync durability, or distributed consistency.
