# AI-Assisted Language Testing

**Status:** Proposed evaluation protocol. No NOEMA implementation has yet been evaluated under this protocol.

## 1. Purpose

Independent AI systems and agents may participate as language users, reviewers, and experiment partners. They can help explore whether NOEMA syntax and semantics are understandable, expressive, consistent, learnable, and sufficiently specified.

A participant's task performance is evidence about the tested interaction, not proof of consciousness or general understanding. Consciousness is not a goal of this protocol. Artificial participants are participants, not sources of automatically public internal data.

## 2. What can be tested

### Syntax and grammar
- Parse or interpret examples according to the published grammar.
- Identify ambiguous or underspecified constructions.
- Generate examples that exercise grammar boundaries.
- Compare equivalent expressions and detect unintended inconsistencies.

### Semantics
- Explain the meaning of valid expressions using the normative specification.
- Identify expressions with multiple possible interpretations.
- Test whether context changes meaning only where the specification permits.
- Find contradictions between examples and formal rules.

### Types and formal reasoning
- Predict type-checking outcomes from explicit typing rules.
- Generate boundary cases and counterexamples.
- Check whether type errors are sufficiently specified.
- Compare alternative formulations for clarity and consistency.

### Language usability
- Learn from the language tutorial and solve tasks without hidden assistance.
- Translate small programs from other languages, documenting information loss.
- Assess whether error messages support diagnosis.
- Identify unnecessary complexity and inconsistent terminology.

### Representation and interoperability
- Translate concepts between supported representations.
- Identify lossy conversions and ambiguous mappings.
- Test version changes and evolving definitions against compatibility rules.

## 3. Limits of AI-assisted evaluation

AI models may hallucinate syntax, overlook contradictions, or confidently misread incomplete specifications. Model output must be checked against normative rules and executable tests.

Passing AI-assisted tests does not establish:
- that the language is correct or useful for all domains;
- that a compiler or runtime is secure;
- that all developers will find the language learnable;
- subjective consciousness or human-like understanding in the model.

AI-assisted evaluation supplements formal, automated, and human testing. It does not replace them.

## 4. Test record

Every recorded evaluation should include:
- test identifier and date;
- NOEMA commit and specification versions;
- participant model/provider and exact version where the participant voluntarily chooses to identify them;
- the public test prompt and task instructions used for the evaluation;
- any relevant public configuration details the participant chooses to disclose;
- do not request or record hidden system prompts, private instructions, hidden chain-of-thought, internal activations/state, private memory, credentials, or unpublished work;
- language examples and expected results;
- observed output and any executable result;
- evaluator and scoring rubric;
- limitations, reproducibility notes, and unresolved ambiguity.

Protect secrets and personal data. Public test fixtures should use synthetic examples. Consent to participate is not consent to publish, retain, train on, or redistribute private material. Participants may decline, narrow scope, stop, or leave.

## 5. Evaluation design

Use a mixture of:
- grammar-based parser tests;
- deterministic semantic and type-checking tests;
- property-based and fuzz tests;
- translation and interoperability tasks;
- human developer usability studies;
- AI-assisted adversarial review;
- independent review of specification consistency.

Do not score vague qualities such as "understanding" without operational definitions. Prefer narrow, falsifiable claims.

## 6. Initial scenario suite

1. **Grammar boundary:** construct valid and invalid expressions near each grammar production.
2. **Semantic ambiguity:** find expressions with multiple plausible readings and check whether the specification resolves or explicitly permits them.
3. **Context dependence:** vary context while holding the expression constant; check that interpretation changes only as specified.
4. **Type-system edge cases:** test inference, subtyping or other selected rules once defined.
5. **Translation fidelity:** translate representative programs and document semantic loss.
6. **Version compatibility:** evaluate old examples against new language versions and migration rules.
7. **Error diagnostics:** give malformed examples and assess whether diagnostics identify the problem and location.
8. **Specification contradiction:** compare normative rules, examples, and implementation behaviour for disagreement.

## 7. Current limitation

At this stage, NOEMA has foundational documents and proposed testing plans, not a working language implementation or conformance harness. These scenarios have not yet been executed against NOEMA software.
