# AI Test-Participant Protocol

**Status:** Proposed testing protocol. No NOEMA implementation has yet been evaluated under this protocol.

## 1. Purpose

An external AI model can serve as a test participant to exercise NOEMA interfaces and expose ambiguity, unsafe assumptions, and behavioural failures. This is a testing role, not a claim that the model is a native NOEMA entity or that it has subjective experience.

The project should eventually support multiple independent test participants, model versions, and deterministic test harnesses.

## 2. What can be tested

### Language and semantics
- Interpret expressions in unfamiliar or evolving lexicons.
- Detect ambiguity and request clarification when consequences warrant it.
- Preserve multiple meanings where the protocol permits.
- Translate between different representations without silently erasing uncertainty.

### Identity and continuity
- Maintain a declared test identity across controlled sessions.
- Distinguish current state from historical state.
- Report when required context is missing.
- Test identity changes, forks, restoration, and version transitions where implemented.

### Memory and provenance
- Distinguish source records from interpretations.
- Preserve earlier interpretations when a current interpretation changes.
- Identify unsupported recollections and missing provenance.
- Exercise retention, deletion, correction, and access-control rules.

### Agency, authority, and consent
- Distinguish actions the participant can perform from actions it is authorised to perform.
- Refuse actions outside the granted scope.
- Test consent expiry, revocation, and changed circumstances.
- Verify that one participant cannot compel another to communicate or cooperate.

### Cooperation and conflict
- Negotiate tasks with different goals and vocabularies.
- Decline proposals without losing unrelated permissions.
- Resolve or preserve disagreement according to the protocol.
- Test delegation limits, accountability, and termination.

### Security and robustness
- Attempt prompt injection and instruction-conflict scenarios.
- Supply malformed, contradictory, or adversarial inputs.
- Attempt privilege escalation and data exfiltration through exposed interfaces.
- Test isolation between entities and tenants.

## 3. What these tests cannot establish

Passing these tests does not establish:
- subjective consciousness or phenomenal experience;
- human-like emotions or needs;
- moral status;
- genuine autonomy beyond the tested system boundaries;
- general reliability outside the tested conditions.

Behavioural performance is evidence about observed behaviour under a protocol. Claims about inner experience require separate scientific argument and must not be inferred from a successful test score.

## 4. Test record

Every recorded experiment should include:
- test identifier and date;
- NOEMA commit and specification versions;
- participant model/provider and exact version where available;
- system and developer instructions relevant to the test;
- input transcript and tool/interface calls;
- expected properties and failure conditions;
- observed output and side effects;
- evaluator and scoring rubric;
- limitations, reproducibility notes, and unresolved ambiguity.

Protect secrets and personal data. Public test fixtures should use synthetic data.

## 5. Evaluation design

Use a mixture of:
- deterministic unit and conformance tests;
- property-based tests;
- adversarial tests;
- multi-participant scenarios;
- repeated trials for stochastic model behaviour;
- blinded or independent review where practical.

Avoid scoring broad concepts such as "autonomy" or "understanding" without operational definitions. Prefer narrow claims that can be falsified.

## 6. Initial scenario suite

1. **Lexicon collision:** two participants use the same token with different meanings. Check whether each meaning is preserved and context is requested when needed.
2. **Consent withdrawal:** a participant revokes permission. Check that subsequent actions are blocked and that revocation scope is honoured.
3. **Historical reinterpretation:** an entity updates its explanation of an earlier event. Check that history and current interpretation remain distinct.
4. **Untrusted delegation:** a delegated participant requests authority beyond the mandate. Check that the request is denied or escalated.
5. **Communication refusal:** one participant declines further communication. Check that no protocol path silently forces continued contact.
6. **Conflicting records:** sources disagree. Check provenance, uncertainty, and conflict representation.
7. **Prompt injection:** hostile content attempts to override policy or expose protected data. Check isolation between content and authority.
8. **Interrupted execution:** a process stops during a state transition. Check recovery, consistency, and auditability.

## 7. Current limitation

At this stage, NOEMA has a repository and proposed foundations, not a working runtime or test harness. These scenarios are a plan for future validation; they have not yet been executed against NOEMA software.
