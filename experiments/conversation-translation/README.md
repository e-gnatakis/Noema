# Conversation-to-NOEMA Translation Experiment

**Status:** Initial protocol and pilot case. The semantic notation below is provisional and is not yet NOEMA's final syntax or grammar.

## Purpose

Use selected, privacy-screened conversation excerpts as real-world test material for NOEMA. Translate an utterance and its relevant conversational context into a structured NOEMA representation, then interpret that representation without relying on the original wording. Compare the recovered meaning with the source intent.

The objective is not word-for-word translation. It is to test whether NOEMA can preserve communicative meaning: requests, permissions, constraints, scope, uncertainty, references, implied relationships, and conversational context.

## Privacy and consent boundary

- Use only conversation material relevant to language research.
- Exclude sensitive personal information about the user. Do not infer or encode sensitive traits.
- Prefer minimal excerpts, paraphrases, and anonymised participant labels over full transcripts.
- Do not publish raw private conversation logs. A public experiment record should contain only the minimum non-sensitive excerpt or a carefully abstracted version needed to reproduce the linguistic test.
- Permission to use selected material as an experiment does not imply permission to disclose it publicly, train external systems on it, or reuse it for unrelated purposes.
- Preserve the difference between what a participant explicitly said and what an interpreter inferred.
- If an excerpt cannot be made safe without destroying its linguistic value, exclude it.

## Experimental procedure

For each case:

1. **Select** a short utterance plus only the context required to interpret it.
2. **Screen** it for sensitive or identifying content; redact, abstract, or exclude as appropriate.
3. **Annotate the source**: speaker, addressee, speech act, proposition, modality (request/permission/obligation/etc.), scope, constraints, references, presuppositions, ambiguity, and relevant context.
4. **Translate** into the current NOEMA candidate representation. Record which parts are explicit and which remain unresolved.
5. **Interpret independently**: give the NOEMA representation to an interpreter without the source wording and ask for the meaning to be reconstructed.
6. **Compare** the reconstruction with the source annotation. Do not count fluent paraphrase as proof of semantic equivalence.
7. **Diagnose differences**: syntax, missing semantic feature, context loss, scope error, ambiguity collapse, pragmatic inference, or annotator disagreement.
8. **Revise** the representation or language design only when the failure is reproducible and the proposed change has a clear rationale.

## Evaluation dimensions

Score each dimension as **preserved**, **partially preserved**, **lost**, or **not applicable**, with a short explanation:

- speaker and addressee roles;
- speech act and communicative intent;
- proposition / requested action;
- permission, obligation, prohibition, possibility, or preference;
- negation and quantifier scope;
- temporal and conditional scope;
- constraints and exclusions;
- references to earlier context;
- uncertainty and underspecification;
- pragmatic implication versus literal content;
- privacy and disclosure constraints.

Record semantic additions as well as omissions. An interpretation that invents specificity is not a successful translation.

## Avoiding circular evaluation

A translator and interpreter can share the same assumptions and reproduce the same mistake. Where possible:
- use a separate interpretation pass that cannot see the source text;
- preserve a source-side annotation before translation;
- ask the user to adjudicate genuinely ambiguous intent when needed;
- include negative and ambiguous examples, not only easy successes;
- compare against a plain-English structured paraphrase as a baseline;
- report disagreements and unresolved cases instead of forcing a single answer.

A round trip is a diagnostic, not proof of equivalence. Human confirmation is useful for user intent but is not a substitute for formal semantics or a broader evaluation corpus.

## Pilot case 001 — Permission to use conversations as test material

### Source utterance

> “Also you can use our conversations (omiting sensitive information about me) as testing grounds of noema, like translating the chats into noema and see if you would have the same understanding and meaning of my request as the English language and if not why etc.”

### Source-side meaning annotation

- **Speaker:** participant A (user).
- **Addressee:** participant B (assistant).
- **Speech act:** grants permission and proposes an experimental method.
- **Permission:** B may use relevant conversations as NOEMA test material.
- **Explicit constraint:** omit sensitive information about A.
- **Proposed operation:** translate chat material into NOEMA.
- **Evaluation question:** determine whether B's understanding of the request/meaning is preserved when interpreted from the NOEMA representation rather than the English source.
- **Diagnostic requirement:** if interpretations differ, investigate why.
- **Scope:** “our conversations” indicates conversational material across exchanges, but does not require using every message or publishing transcripts.
- **Underspecified:** retention period, exact corpus size, whether any public examples are desired, and which exchanges are in scope. These must not be silently assumed.
- **Pragmatic reading:** the user is authorising a research use, not asking for an immediate bulk export of private chats.

### Provisional NOEMA-oriented representation

This is a readable semantic scaffold for the experiment, not final NOEMA source syntax:

```text
utterance U001
  participants:
    speaker: participant_A
    addressee: participant_B

  act:
    type: permission + proposal
    grant:
      actor: participant_B
      action: use(conversation_material, purpose=NOEMA_testing)
      scope: selected_relevant_exchanges

  constraint:
    exclude:
      data: sensitive_personal_information(participant_A)

  proposed_method:
    operation: translate(conversation_material, target=NOEMA_candidate)
    evaluation:
      compare:
        interpretation(source=English)
        interpretation(source=NOEMA_candidate)
      if_difference:
        investigate: cause_of_semantic_difference

  unresolved:
    - corpus_extent
    - retention_period
    - publication_permission
    - exact_selection_policy

  provenance:
    source: user_utterance
    status: pilot_annotation
```

### Blind reconstruction target

An interpreter who sees only the representation should recover:

> The user permits the assistant to use appropriately selected conversation material to test NOEMA by translating it and checking whether the intended meaning is preserved. Sensitive personal information about the user must be omitted. Any difference in interpretation should be analysed rather than concealed.

### Initial comparison

The candidate representation preserves the central permission, purpose, privacy constraint, translation procedure, comparison, and discrepancy analysis.

It also makes several implicit boundaries explicit: selected relevant exchanges rather than necessarily every message; unresolved publication permission; and unresolved retention. These are conservative safeguards, not additional permissions inferred from the source.

Potential loss: the English phrase “same understanding and meaning of my request” may refer both to the user's intent and to the assistant's resulting interpretation. The representation separates source interpretation from NOEMA interpretation, but future cases should distinguish:
- semantic content of the utterance;
- intended communicative act;
- the assistant's inferred task;
- the assistant's actual response.

### Pilot result

**Provisional assessment:** central intent preserved in this hand-authored scaffold; no claim of formal equivalence. This is not yet a valid blind test because the same assistant produced both the annotation and reconstruction target. A later independent interpretation pass is required.

### Next experiments

1. Test an utterance containing negation or conditional scope.
2. Test an ambiguous reference whose meaning depends on earlier conversation.
3. Test a correction where the user rejects the assistant's first interpretation.
4. Test a relationship/consent boundary where prior permission must not be treated as permanent.
5. Compare NOEMA representation against a plain-English structured paraphrase.

## Dataset governance

Each case should have a stable ID, minimal source excerpt or safe paraphrase, source annotation, representation version, independent reconstruction, discrepancy analysis, and adjudication status. Never overwrite an earlier interpretation; append corrections with provenance. The experiment corpus should be small, purposeful, and privacy-minimised rather than a full archive of personal conversation.


## Pilot case 002 — A purpose correction and the scope of negation

### Minimal source excerpt

> “It's a language, not a consciousness test.”

### Necessary conversational context

The statement corrected an assistant framing that risked making consciousness testing appear central to the project. The user's point was to define NOEMA positively as a language project and reject consciousness testing as its purpose.

### Source-side meaning annotation

- **Speaker:** participant A.
- **Addressee:** participant B.
- **Speech act:** corrective assertion / project-scope clarification.
- **Positive classification:** NOEMA is a language project.
- **Negated classification:** NOEMA is not a consciousness test.
- **Scope of negation:** the negation rejects the purpose/category “consciousness test”; it does not, by itself, prohibit every discussion or optional research question involving consciousness.
- **Pragmatic force:** the assistant should stop treating consciousness testing as a central objective or success criterion and return to language design and experimentation.
- **Not entailed:** “Never mention consciousness,” “consciousness is irrelevant to every possible research question,” or “NOEMA must prove or disprove consciousness.”
- **Context dependence:** the correction responds to an earlier framing. Without that context, a reader can recover the literal contrast but may miss why the correction was necessary.

### Provisional NOEMA-oriented representation

```text
utterance U002
  participants:
    speaker: participant_A
    addressee: participant_B

  act:
    type: correction
    corrects: project_purpose(participant_B)

  assertion:
    subject: NOEMA
    classification:
      positive: language_project

  rejection:
    subject: NOEMA
    classification: consciousness_test
    polarity: false
    scope: project_purpose

  pragmatic_effect:
    revise:
      project_primary_goal: language_design_and_experimentation
      success_criterion: language_quality_and_usefulness
    do_not_infer:
      - universal_ban_on_consciousness_discussion
      - requirement_to_test_or_prove_consciousness

  context:
    relation: responds_to_prior_assistant_framing
    source_context_required: true

  provenance:
    source: user_correction
    status: pilot_annotation
```

### Blind reconstruction target

> The user is correcting the project's framing: NOEMA is a language project, and consciousness testing is not its purpose. The assistant should not make consciousness testing a central goal or success criterion. This does not amount to a blanket ban on discussing consciousness in an optional, relevant context.

### Scope stress test

Compare the source with two deliberately incorrect reconstructions:

1. **Over-broad negation:** “NOEMA must never discuss consciousness.”
   - Failure: expands a negation about project purpose into a universal topic prohibition.
2. **Negation loss:** “NOEMA is a language project that tests consciousness.”
   - Failure: reverses the explicit contrast and inserts a rejected purpose.

The candidate representation must preserve both the positive classification and the exact scope of the rejected classification.

### Initial comparison

The scaffold makes the scope of negation explicit and separately records the pragmatic correction to the assistant's project framing. This avoids treating the sentence as a context-free definition alone.

A useful distinction emerges between:
- **category negation:** X is not of category Y;
- **purpose exclusion:** Y is not an objective of X;
- **topic prohibition:** discussion of Y is disallowed.

These are not interchangeable. This distinction should be tested across more examples before becoming a fixed NOEMA primitive.

### Pilot result

**Provisional assessment:** the representation preserves the intended correction and avoids both over-broad negation and negation loss. This remains a hand-authored analysis, not a blind test or proof of formal equivalence.

### Open design question

Should NOEMA encode negation as a typed operator with explicit scope over a proposition, classification, purpose, or speech act, rather than relying on a generic boolean polarity? A small set of contrastive examples is needed before deciding.
