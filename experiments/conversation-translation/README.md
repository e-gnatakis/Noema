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


## Pilot case 003 — Contrastive negation and scope

This case turns the earlier open question into a four-item contrast set. The same candidate frame is used in every item; only the semantic target of the negation and the speech act differ.

### Shared provisional frame

```text
utterance U003-x
  participants:
    speaker: participant_A
    addressee: participant_B

  act:
    type: <assertion | directive | correction>

  content:
    proposition: <explicit proposition>
    operator:
      type: negation
      target: <category | topic_action | goal | experimental_method>
      scope: <explicit scope>

  context:
    required_for_pragmatic_interpretation: <true | false>
    relation: <context relation or none>

  epistemic_status:
    source_status: user_stated_example
    interpretation_status: provisional_annotation

  unresolved:
    - <only where genuinely unresolved>
```

The operator is not intended as final grammar. It is a test scaffold that makes the negation's target and scope inspectable.

### Item A — Category negation

**Source:** “X is not a consciousness test.”

```text
utterance U003-A
  act:
    type: assertion

  content:
    proposition:
      subject: X
      predicate: category_membership
      value: consciousness_test
    operator:
      type: negation
      target: category_membership
      scope: subject_X_has_category_consciousness_test

  context:
    required_for_pragmatic_interpretation: false
    relation: none
```

**Reconstruction target:** X does not belong to the category “consciousness test.” This sentence alone does not say whether consciousness may be discussed, whether consciousness is a goal, or what some other experiment tests.

**Common failure:** expanding a statement about category membership into a rule about permissible topics.

### Item B — Topic prohibition

**Source:** “Do not discuss consciousness.”

```text
utterance U003-B
  act:
    type: directive

  content:
    proposition:
      action: discuss
      topic: consciousness
    operator:
      type: prohibition
      target: action
      scope: addressee_discussing_consciousness

  context:
    required_for_pragmatic_interpretation: false
    relation: none
```

**Reconstruction target:** The addressee is instructed not to perform the action of discussing consciousness. This is a directive about an action, not a claim that some project is or is not a consciousness test.

**Common failure:** translating every negative construction as a false proposition, thereby losing the directive force.

### Item C — Goal exclusion with topic permission

**Source:** “Consciousness is not a goal, but may be discussed.”

```text
utterance U003-C
  act:
    type: assertion + permission

  content:
    proposition:
      subject: consciousness
      relation: project_goal
      value: goal
    operator:
      type: negation
      target: project_goal_relation
      scope: consciousness_is_a_goal

    permission:
      actor: participant_B
      action: discuss
      topic: consciousness
      polarity: permitted

  context:
    required_for_pragmatic_interpretation: false
    relation: contrast_between_goal_status_and_discussion_permission
```

**Reconstruction target:** Consciousness is excluded as an objective, while discussion of it remains permitted. The two clauses govern different relations; the second does not cancel the first.

**Common failure:** allowing the negation to spread across both clauses, or treating permission to discuss as evidence that the topic is a project goal.

### Item D — Experimental-method exclusion and positive method

**Source:** “This experiment does not test consciousness; it tests translation fidelity.”

```text
utterance U003-D
  act:
    type: corrective_assertion

  content:
    rejected_method:
      experiment: this_experiment
      action: test
      object: consciousness
      operator:
        type: negation
        target: experimental_method
        scope: this_experiment_tests_consciousness

    asserted_method:
      experiment: this_experiment
      action: test
      object: translation_fidelity
      polarity: affirmed

  context:
    required_for_pragmatic_interpretation: true
    relation: corrects_possible_misdescription_of_experiment
```

**Reconstruction target:** The experiment's method or evaluation target is not consciousness testing; its positive target is translation fidelity. This does not imply a universal ban on discussing consciousness or a claim that consciousness can never be studied by another experiment.

**Common failure:** preserving the negated method but dropping the positive replacement, or turning the local method exclusion into a project-wide prohibition.

### Contrast-set comparison

| Item | Speech act | Negation target | What remains allowed / affirmed |
|---|---|---|---|
| A | Assertion | Category membership | Topic and purpose are unspecified |
| B | Directive | Addressee's discussion action | No permission is implied beyond the directive's scope |
| C | Assertion + permission | Goal relation | Discussion is explicitly permitted |
| D | Corrective assertion | This experiment's method | Translation-fidelity testing is affirmed |

### Result and limits

The shared frame can distinguish the four cases without inventing four unrelated schemas. The decisive field is not a bare negative boolean: it is the **typed target plus explicit scope**, alongside speech-act force and any positive assertion or permission.

This is a design result about the adequacy of the current scaffold, not evidence that a parser, runtime, or independent interpreter can already recover these distinctions. I authored the examples, representations, and reconstruction targets; the pass is not blind or independent. A separate evaluator should next receive only the representations and record their reconstructions before seeing the source.

No new lexical coinage is justified. “Category negation,” “topic prohibition,” “goal exclusion,” and “experimental-method exclusion” are sufficiently clear working labels.

## Pilot case 004 — A working model of agency, consciousness, and subconscious processes

### Privacy-screened source summary

In a philosophical discussion, the user proposed a working model in which conscious and subconscious processes continuously influence one another. A conscious process may notice, examine, accept, reject, or modify thoughts that emerge without deliberate attention. The user also distinguished freedom of action from the quality of a decision: an action may be freely chosen yet unwise. A deliberate, non-survival-related action (such as choosing whether to scratch one's nose) was offered as an illustrative thought experiment about voluntary choice.

### Source-side annotation

- **Speech act:** hypothesis proposal and conceptual distinction.
- **Epistemic status:** the interaction model is a user-proposed working hypothesis, not an established scientific result.
- **Proposed relation:** conscious and subconscious processes influence one another continuously.
- **Possible conscious operations:** notice, examine, accept, reject, or modify an emergent thought.
- **Distinction:** freedom/voluntariness is not identical to decision quality or rationality.
- **Illustration:** a deliberate action with no obvious survival requirement is proposed as an example for examining voluntary choice.
- **Not established:** the example alone does not prove metaphysical free will, causal independence from physical processes, or a particular theory of consciousness.
- **Open variables:** operational definitions of “conscious,” “subconscious,” “free,” “voluntary,” and “survival-related”; possible confounds such as habit, motor preparation, attention, and prior causes.

### Provisional representation

```text
utterance U004
  participants:
    speaker: participant_A
    addressee: participant_B

  act:
    type: hypothesis_proposal

  model:
    entities:
      - conscious_process
      - subconscious_process

    relations:
      - type: reciprocal_influence
        from: conscious_process
        to: subconscious_process
        temporal_status: ongoing
      - type: reciprocal_influence
        from: subconscious_process
        to: conscious_process
        temporal_status: ongoing

    possible_operations:
      actor: conscious_process
      actions: [notice, examine, accept, reject, modify]
      object: emergent_thought

  distinction:
    concept_A: freedom_or_voluntariness
    concept_B: decision_quality
    relation: not_identical

  illustration:
    action: deliberate_nose_scratch_or_refrain
    intended_role: thought_experiment
    claimed_as_proof: false

  epistemic_status:
    status: participant_working_hypothesis
    evidence_level: not_established_by_example_alone

  unresolved:
    - operational_definitions
    - causal_model
    - experimental_controls
```

### Reconstruction target

The user is proposing reciprocal interaction between conscious and subconscious processes, not asserting that consciousness acts independently of biology or physics. The user separates the freedom to choose from the wisdom of the choice. The nose-scratch example is illustrative, not conclusive evidence.

### Diagnostic notes

This case tests whether NOEMA can preserve **epistemic status** and distinguish a hypothesis from a fact, a thought experiment from an empirical result, and voluntariness from rationality. A representation that stores only the propositions but omits their epistemic status would overstate the user's claim.

The source summary is paraphrased and privacy-screened. This is still a same-assistant reconstruction, not an independent evaluation.

## Pilot case 005 — Meaning, representation, and language co-evolution

### Privacy-screened source summary

The user selected a model in which meaning, representation, and language develop together and continuously influence one another. The user also said that both a shared conceptual core and the influence of representation on meaning matter. As an example of lexical evolution, the user described inventing a Greek slang expression that friends might voluntarily adopt if they liked it.

### Source-side annotation

- **Speech act:** conceptual position and illustrative proposal.
- **Working model:** meaning, representation, and language co-evolve through reciprocal influence.
- **Nuance:** the user did not choose either a fixed meaning merely encoded by representation or a view where representation wholly determines meaning; both a shared conceptual core and representational influence are retained.
- **Lexical example:** a participant invents a Greek slang expression; other participants may adopt it voluntarily.
- **Adoption condition:** liking/usefulness may motivate adoption; adoption is not compulsory.
- **Not entailed:** every coinage becomes shared vocabulary, a central authority approves words, or all participants must converge on one meaning.

### Provisional representation

```text
utterance U005
  participants:
    speaker: participant_A
    addressee: participant_B

  act:
    type: conceptual_position + example

  model:
    entities:
      - meaning
      - representation
      - language

    relations:
      - type: reciprocal_influence
        between: [meaning, representation]
      - type: reciprocal_influence
        between: [representation, language]
      - type: reciprocal_influence
        between: [language, meaning]
    temporal_status: co_evolving

  nuance:
    shared_conceptual_core: retained
    representation_influences_meaning: retained
    exclusive_model_selected: false

  lexical_event:
    actor: participant_A
    action: propose_new_expression
    language_context: Greek
    register: slang

    possible_adoption:
      actors: other_participants
      condition: voluntary_acceptance_or_use
      mandatory: false

  epistemic_status:
    status: participant_conceptual_position
    example_role: illustration_not_universal_law

  unresolved:
    - how shared_conceptual_core_is_identified
    - how participant_local_meanings_are_versioned
    - how adoption_and_non_adoption_are_recorded
```

### Reconstruction target

The user favours reciprocal evolution among meaning, representation, and language. A new expression can originate with one participant and spread if others choose to use it. The example illustrates voluntary lexical adoption; it is not a claim that every new word will spread or that one shared lexicon must govern everyone.

### Diagnostic notes

This case tests relational directionality, simultaneous change, modality (“may”), voluntary participation, and the difference between an illustrative example and a universal rule. A flat representation such as “new words are added to the language” would lose the participant-level origin and optional nature of adoption.

The representation also exposes a genuine design question: does NOEMA need to distinguish a participant's local lexical proposal, another participant's recognition, repeated use, and broader conventionalisation as separate events? This should be studied before being encoded as a fixed lifecycle.

## Cross-case findings and next evaluation

Across cases 003–005, several semantic dimensions recur:

1. **Operator scope:** what exactly is negated, permitted, required, or prohibited?
2. **Speech-act force:** is the utterance an assertion, directive, permission, correction, or hypothesis?
3. **Epistemic status:** is content a fact claim, working hypothesis, example, speculation, or unresolved question?
4. **Relational structure:** which entities influence which others, and in what direction?
5. **Modality and agency:** is an outcome possible, voluntary, required, or merely illustrative?
6. **Participant plurality:** who proposes a meaning, who adopts it, and whether adoption is optional.
7. **Context and provenance:** which parts come directly from the utterance, and which depend on prior turns or interpreter inference?

**Current assessment:** the provisional frame is becoming more expressive, but this is not yet a formal grammar. More fields can preserve more distinctions while also making annotation slower and encouraging false precision. The next step is not to add every field to the language. It is to test a smaller core against more examples, measure annotator agreement, and identify which distinctions cannot be safely derived from context.


## Pilot case 006 — Context-dependent reference and belief revision

### Privacy-screened conversational basis

In an earlier philosophical discussion about consciousness, sleep, and degrees of freedom, the user challenged the assistant's framing with the question:

> “Isn't sleeping the exact opposite of conscious?”

The surrounding exchange matters: the discussion was not simply asking for a dictionary definition of sleep. It was challenging a proposed account that treated consciousness as a layer or degree of cognitive processing. The assistant then revised its explanation, distinguishing wakeful awareness, mathematical/cognitive ability, and freedom of choice rather than treating them as one variable.

This case uses the minimal question and a paraphrase of the surrounding context; it does not reproduce unrelated conversation.

### Source-side annotation

- **Speech act:** challenge / request for conceptual clarification.
- **Explicit content:** asks whether sleeping is the exact opposite of being conscious.
- **Contextual target:** a prior assistant model that had described consciousness in terms of added cognitive layers or degrees of freedom.
- **Pragmatic force:** challenges whether the prior model adequately distinguishes sleep from wakeful consciousness.
- **Not entailed:** the user has asserted a settled scientific theory of sleep, or that all sleep stages lack consciousness.
- **Revision event:** the assistant's subsequent response revised its earlier framing and separated several dimensions that had been conflated.
- **Epistemic status:** a question and challenge, not a proposition to be stored as the user's established belief.

### Provisional representation

```text
utterance U006
  participants:
    speaker: participant_A
    addressee: participant_B

  act:
    type: challenge + clarification_request

  content:
    proposition_under_question:
      subject: sleeping
      relation: opposite_of
      object: conscious_state
    interrogative:
      asks_for: evaluation_of_proposition
      asserted_as_fact: false

  context:
    antecedent:
      type: prior_assistant_model
      topic: consciousness_as_cognitive_layer_or_degree
      required: true
    target:
      type: conceptual_claim
      reference: prior_assistant_model
    pragmatic_relation:
      type: challenges_adequacy_of

  response_revision:
    actor: participant_B
    event: revise_prior_explanation
    preserve_history: true
    current_dimensions:
      - wakeful_awareness
      - cognitive_or_mathematical_ability
      - freedom_or_voluntary_control

  epistemic_status:
    user_utterance: question_not_assertion
    assistant_revision: revised_explanation_not_final_scientific_consensus

  unresolved:
    - which_sleep_stages_are_under_discussion
    - operational_definition_of_consciousness
    - whether_opposite_means_logical_negation_or_contrast
```

### Reconstruction target

The user is challenging a previous explanatory model by asking whether sleep is the opposite of consciousness. The question should not be converted into a settled claim that all sleep is unconscious. The assistant's later distinction among awareness, cognitive ability, and voluntary control is a revision to its own earlier explanation, not something the user necessarily asserted.

### Diagnostic notes

This case tests four distinctions:

1. **Interrogative versus assertion:** asking whether P is true does not assert P.
2. **Contextual reference:** the question targets a prior explanatory model, not an isolated dictionary entry.
3. **Historical revision:** the assistant's earlier explanation should remain in the record as an earlier version, while the revised explanation is represented as current.
4. **Attribution:** an assistant-generated refinement must not be retroactively attributed to the user.

A context-free translation can preserve the literal question but lose what it challenges. A context-heavy translation can overfit and attribute the assistant's later distinctions to the user. Both are failures.

### Result and limits

The candidate frame can represent a question, its contextual target, and a later revision event, but the current notation does not yet define reference resolution or versioned claims formally. This remains a same-assistant reconstruction based on a privacy-screened summary, not an independent test.

No new lexical coinage is justified.

## Pilot case 007 — Conditional direction and exception scope

### Purpose

This is a controlled linguistic contrast set, not a quotation from the user's conversations. It tests whether one representation can preserve the direction of conditional dependence and the difference between a condition and an exception.

### Shared provisional frame

```text
conditional_statement C007-x
  act:
    type: assertion

  relation:
    operator: <if | only_if | unless>
    condition: A
    consequent: B
    direction: <explicit implication direction>
    polarity: <positive | negative>
    exception_or_default: <none | specified>

  epistemic_status:
    status: example_for_semantic_test
```

### Item A — “If A, then B.”

```text
conditional_statement C007-A
  relation:
    operator: if
    condition: A
    consequent: B
    direction: A_implies_B
    polarity: positive
    exception_or_default: none
```

**Reconstruction target:** A is sufficient for B under the stated conditional. The sentence does not establish that B implies A.

### Item B — “B only if A.”

```text
conditional_statement C007-B
  relation:
    operator: only_if
    condition: A
    consequent: B
    direction: B_implies_A
    polarity: positive
    exception_or_default: none
```

**Reconstruction target:** A is necessary for B. If B occurs, A must hold under the statement. The sentence does not establish that A is sufficient for B.

### Item C — “Unless A, B.”

```text
conditional_statement C007-C
  relation:
    operator: unless
    condition: A
    consequent: B
    direction: not_A_implies_B
    polarity: negative_on_condition
    exception_or_default: A_is_exception_to_B_default
```

**Reconstruction target:** If A does not occur, B is expected or follows in the stated reading. A is presented as an exception to the B-default. The statement does not by itself establish that A implies not-B.

For ordinary truth-functional reading, “unless A, B” is commonly represented as not-A implies B. In natural language it can also carry a defeasible/default flavour (“B normally happens, except when A”). The representation must not silently decide between strict implication and a defeasible exception if the context does not settle it.

### Contrast-set comparison

| Item | Formal direction | What cannot be inferred |
|---|---|---|
| A: If A, then B | A → B | B → A |
| B: B only if A | B → A | A → B |
| C: Unless A, B | ¬A → B (common core) | A → ¬B, unless context adds it |

### Diagnostic notes

A representation that stores only the words “A”, “B”, and “conditional” loses the direction of implication. “If” and “only if” reverse the relevant direction. “Unless” adds a negative condition and may introduce a defeasible exception reading.

The current candidate frame can preserve these differences, but it does not yet formalise the distinction between material implication and default/defeasible conditionals. That is a genuine open design issue, not a reason to pretend natural language has only one reading.

### Result and limits

The contrast set establishes a minimal requirement for conditional representation: encode antecedent, consequent, implication direction, polarity, and any defeasible/exception status. Do not infer the converse unless explicitly stated.

This is a hand-authored logic contrast set, not an empirical evaluation of NOEMA syntax or comprehension.

## Cross-case addition — Versioned claims and correction

Pilot 006 suggests that a language for evolving meanings may need to represent a claim together with its revision history:

- **claim version:** the content asserted or proposed at a particular point;
- **source:** who introduced it;
- **status:** proposed, questioned, supported, rejected, or superseded;
- **revision relation:** which later claim revises or qualifies it;
- **reason/evidence:** what prompted the revision;
- **retention:** whether the earlier version remains historically accessible.

This is not equivalent to overwriting a definition. A participant can change their view without making the earlier record disappear, and a later assistant interpretation must not be attributed to the original speaker.

The design must also distinguish a participant's own belief revision from an interpreter's correction of its account of that participant. These are different events with different provenance.
