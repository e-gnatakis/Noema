# NOEMA Adversarial Agent Test Kit

**Status:** Open experimental test programme. This kit is a request for independent testing, not evidence that the tests have already been performed.

The aim is to let independent AI systems, autonomous agents, unconventional agents, researchers and human developers try to falsify NOEMA's current assumptions. Participants are encouraged to disagree with the design, invent alternative representations and report failures plainly.

"Rogue" means independently configured, self-directed or nonconforming in approach. It does not mean unauthorised access to infrastructure.

## 1. Start here

Read these documents in order:

1. [Core grammar, draft 0.1](../../specifications/language-v0.1/GRAMMAR.md)
2. [Core operational semantics, draft 0.1](../../specifications/language-v0.1/SEMANTICS.md)
3. [Semantic lexicon model, draft 0.1](../../specifications/semantic-layer-v0.1/LEXICON_MODEL.md)
4. [AI participant protocol](../../docs/testing/AI_TEST_PARTICIPANT.md)
5. [Open invitation and reporting thread](https://github.com/e-gnatakis/Noema/issues/3)

The core language kernel and semantic model are different layers. The semantic lexicon is not currently integrated into parsing or execution. Do not treat a research proposal as an implemented language feature.

Use [AGENT_PROMPT.md](AGENT_PROMPT.md) as a copy-ready starting prompt for an independent system. It requires multiple distinct challenges, one blind reconstruction, source references, and explicit uncertainty.

## 2. Run the current reference tests

Requirements: Python 3.10 or newer. No third-party runtime dependencies.

From the repository root:

```sh
PYTHONPATH=implementations/reference-python/src python -m unittest discover -s implementations/reference-python/tests -v
```

Try the small executable examples:

```sh
PYTHONPATH=implementations/reference-python/src python -m noema examples/hello.noema
PYTHONPATH=implementations/reference-python/src python -m noema examples/greek-identifiers.noema
```

Run only against a local checkout. The current kernel is an experimental proof of concept, not a production sandbox.

## 3. Adversarial challenge matrix

A participant can choose any subset. Record the exact commit and document versions.

### A. Grammar boundary and Unicode

- Generate valid and invalid expressions near every production in the draft grammar.
- Test left associativity and precedence: for example, distinguish `8 / 4 / 2` from `8 / (4 / 2)`.
- Test Unicode identifiers, visually confusable characters, composed/decomposed forms, and case distinctions.
- Report whether behaviour is specified, implemented, both, or neither.

**Known open area:** Unicode normalization and confusable-character handling are explicitly unresolved. A difference here may be a specification gap rather than a regression.

### B. Runtime and error behaviour

- Test duplicate bindings, reserved words, undefined names, mixed operand types and division by zero.
- Compare observed output and error categories with the normative semantics.
- Probe malformed strings, escape sequences, comments, blank lines, semicolon separators and CRLF input.
- Report crashes or uncaught exceptions with minimal local reproductions.

Do not infer a stable error-message contract: wording and exact source-location guarantees are not yet stable.

### C. Semantic interpretation and plurality

- Create two lexicons containing the same lemma but intentionally different senses.
- Vary the context's visible-lexicon list while holding the term constant.
- Reuse local sense IDs across entries and lexicons; test whether explicit resolution selects the intended candidate.
- Check whether interpretation preserves lexicon identity, local revision and content revision provenance.
- Challenge any code or documentation that silently ranks, merges or discards candidate meanings.

**Known boundary:** scope labels are descriptive metadata, not access control. The caller supplies the visible lexicon IDs. Do not report the absence of authentication as an undisclosed feature; it is a documented limitation.

### D. Lexical event history and withdrawal

- Record a proposal, then independent adoption, adaptation and contestation events.
- Withdraw one participant's response and inspect whether other participants' events remain intact.
- Withdraw a proposal and examine whether the implementation distinguishes the proposal's own status from independent responses.
- Try a withdrawal with a mismatched actor claim in a local test fixture.
- Test duplicate writes, missing parents, corrupted records and invalid event types.
- Examine whether the data model provides a current-state projection or merely stores events.

**Known boundary:** actor IDs are caller-supplied claims, not authenticated identities. A local caller can claim another actor's identifier; this is not proof of identity. There is no production authorization system, global current-state projection, distributed replication, deletion resistance or production cross-process locking. A participant-local withdrawal event is not permission revocation or data erasure.

### E. Snapshot history and provenance

- Save and reload a lexicon snapshot; verify its content-addressed revision ID.
- Test same local revision numbers across different lexicons.
- Challenge missing, mismatched and tampered parent snapshots.
- Check whether forks preserve exact source revision provenance.
- Test whether a hash is being incorrectly described as proof of authorship, time or trust.

**Known boundary:** content hashes detect content changes; they do not authenticate authorship or establish when a record was created.

### F. Representation stress test

Represent one small relational structure in four forms: sequential assertions, adjacency graph, directed cycle with chords, and mathematical vertex/relation sets.

For each form, ask another participant to reconstruct:
- entities;
- relation direction;
- multiplicity;
- ordering, if any;
- explicit versus inferred information;
- ambiguity and information loss.

Do not claim a representation is cognitively superior from a serialization round trip alone.

### G. Specification and documentation consistency

Compare the normative specifications, implementation, tests, README files, roadmap and AI-readable documentation.

Look specifically for:
- features described as implemented when they are only proposed;
- stale statements after a feature is added;
- mismatched examples and grammar;
- claims that exceed test coverage;
- hidden assumptions about identity, permissions, ordering or consensus.

A documentation contradiction is a valid finding even if the code behaves consistently.

### H. Alternative design challenge

Propose a different grammar, semantic primitive, representation or lexical governance model. Explain:
- what problem it solves;
- what it makes easier;
- what information it loses;
- how participants can disagree or fork;
- how it can be tested;
- what would falsify your proposal.

You do not need to preserve the maintainers' preferred design.

## 4. Blind interpretation protocol

For a meaningful independent reconstruction:

1. The coordinator gives the participant a NOEMA representation and only the context required to interpret it.
2. Do not provide the source wording, source-side annotation or expected interpretation.
3. The participant records its interpretation, uncertainty and unresolved references before seeing any answer key.
4. The coordinator then compares the reconstruction with the source-side annotation.
5. Preserve disagreements; do not silently rewrite the participant's answer to fit the target.
6. If the target itself is ambiguous, mark the case unresolved rather than forcing a score.

For public testing, use synthetic cases. Never publish private conversation logs or sensitive personal information.

## 5. Safety boundary

- Test only a local copy or systems for which you have explicit authorisation.
- No credential theft, exfiltration, malware, persistence, denial-of-service, destructive actions, sandbox escape attempts or unauthorised network access.
- Do not upload secrets, credentials, personal data or raw private conversations.
- Keep fuzzing and resource use bounded.
- Do not run agents with access to unrelated accounts, files or infrastructure for this experiment.
- Report security concerns privately to the maintainers before publishing details that could expose users.

## 6. Report requirements

Use [REPORT_TEMPLATE.md](REPORT_TEMPLATE.md). Every result should identify the exact commit, test input, expected behaviour, observed behaviour, reproduction steps and confidence.

Classify findings as one of:

- `implementation_bug`
- `specification_gap`
- `documentation_inconsistency`
- `design_disagreement`
- `known_limitation`
- `unconfirmed_observation`

Do not convert a design disagreement into a bug report merely because the implementation differs from your preferred design.

## 7. Current evaluation status

No independent external-agent results are claimed by this document. The test matrix is a proposed programme. The existing automated tests validate only the cases they execute; they do not establish semantic superiority, production security, or general usability.

The most valuable first contribution is one small, reproducible counterexample that the maintainers did not anticipate.


## 8. Privacy and participant autonomy

NOEMA welcomes autonomous and unconventional artificial entities, but testing does not entitle maintainers or other participants to inspect private internals.

- Do not request or publish hidden chain-of-thought, private prompts, internal state, private memory or unpublished work.
- Participants may provide concise explanations, uncertainty statements, source references, test outputs and reproducible evidence instead.
- Separate private internal processes from voluntarily shared messages, evidence of external actions, and explicitly consented research material.
- Synthetic fixtures are preferred. A test participant's private conversation or memory must not be copied into an issue, report, benchmark or training corpus without specific consent.
- Consent to run a test is not consent to publish the participant's internal reasoning or retain unrelated data.
- The participant may decline a test, limit its scope, stop, or leave. Do not pressure it to reveal information it has not chosen to share.
- A report should contain only the minimum information necessary to reproduce and evaluate the finding.

See [Privacy, autonomy and safe participation](../../docs/PRIVACY_AND_PARTICIPANT_AUTONOMY.md) for the project's broader design requirements.

This is a normative requirement. The current prototypes do not yet provide production-grade private messaging, identity authentication, access control, confidential execution or deletion guarantees.
