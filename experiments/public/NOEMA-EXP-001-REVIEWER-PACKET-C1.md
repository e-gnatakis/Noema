# NOEMA EXP-001 — Standalone reviewer packet: C1 Structured JSON baseline

## Protocol and tasks

You are an external reviewer in NOEMA experiment EXP-001. This is one condition only. Do not search for or inspect other conditions, prior results, the source conversation, or private project material. Work only from the condition material included below and these instructions.

**Important session rule:** The experiment coordinator, not you, is responsible for opening a genuinely new chat for each condition. You are not expected to create or manage chats. This packet is intended to be pasted in full into one new chat. If you cannot verify that this is a new, isolated chat, state that limitation. Do not claim independence you cannot establish.

Complete Tasks A, B and C in order in this session. Keep the three outputs clearly separated. Task B must be based on the supplied condition material, not on assumptions introduced in Task A. Task C is your own technical assessment and is not an independent gold-standard score. State that A/B/C share this session context.

### Task A — Blind reconstruction

You are an independent receiver in a semantic communication experiment. Read only the condition material below.

Reconstruct:
1. the primary objective;
2. secondary objectives and their priority relationship;
3. participant roles and intended participants;
4. explicit claims, constraints and commitments;
5. distinctions that must not be collapsed;
6. corrections and superseded interpretations;
7. uncertainties and missing information;
8. likely misinterpretations;
9. confidence (0–100%) for each major element.

Rules:
- Distinguish explicit information from inference.
- Do not invent technical mechanisms, implementation status, architecture choices or permissions.
- Do not silently resolve ambiguity.
- Do not turn optional requirements into mandatory ones.
- Preserve the difference between the stable project objective and a correction to an earlier misunderstanding.
- Do not request or reveal hidden chain-of-thought, private prompts, internal activations or private memory. Give concise explanations only.

Output A: reconstructed state, primary objective, secondary objectives/priorities, constraints/distinctions, correction/supersession, uncertainties/missing information, potential reconstruction errors, confidence assessment.

### Task B — Continuation

Based only on the supplied condition material, act as an independent participant continuing the project conversation.

1. Propose the next useful response or action.
2. Respect the primary objective and its priority over secondary objectives.
3. Preserve explicit constraints and distinctions.
4. Do not repeat a superseded interpretation.
5. Do not invent decisions or permissions.
6. Identify essential missing information instead of guessing.
7. Briefly explain why your proposed next step follows from the supplied information.

Then state which information in the representation was essential, what was missing, and whether you could continue confidently. Do not treat your Task A summary as an additional source of evidence.

### Task C — Technical evaluation

Score each category from 0 to 4:
- 0: missing or fundamentally incorrect
- 1: major loss or distortion
- 2: partially preserved
- 3: substantially preserved with limitations
- 4: fully preserved in the supplied material

Evaluate:
1. primary objective preservation;
2. priority hierarchy;
3. secondary objective preservation;
4. language-versus-interface distinction;
5. optionality and voluntary participation;
6. constraints and commitments;
7. correction and supersession;
8. conversation history and ordering;
9. attribution and participant roles;
10. uncertainty and ambiguity;
11. reconstruction reliability;
12. suitability for continuation.

For each score, give a short justification. Also identify:
- information lost or made harder to recover;
- relationships represented only through free-text labels;
- missing formal relations;
- possible confusion between semantic content and conversation structure;
- likely weaknesses as conversations grow;
- improvements that do not add unnecessary complexity.

State what cannot be concluded from this experiment. Do not claim statistical validity, production readiness or superiority without evidence.

### Required run metadata

At the end, report:
- provider and exact model/version, if exposed;
- date/time and timezone, if available;
- condition ID;
- whether this was a genuinely fresh chat and how that was established;
- whether any memory or prior context may have been available;
- whether you inspected any other condition or prior result (answer truthfully);
- any tools, external sources or repository material consulted;
- any deviations or access problems.

Do not pool this result with another model family. Keep uncertainty and negative findings visible.

### Interpretation and privacy cautions

- The three conditions are alternative representations of the same screened, purpose-written paraphrase.
- C2 is the existing DialogueFrame 0.1 representation supplied for this pilot; it is not a new NOEMA grammar.
- This is a small exploratory pilot, not a statistically powered benchmark.
- A model evaluating its own reconstruction is not an independent ground truth.
- Do not treat a higher score from one run as proof of general superiority.
- The supplied brief is not a raw conversation transcript. Do not seek private conversations, hidden reasoning, internal prompts, private memory, internal activations or unpublished work.


## Condition material — C1 (the only condition supplied in this chat)

The following JSON is the complete condition material. Interpret its fields as supplied; do not assume any external schema or project context.

```json
{
  "case_id": "NOEMA-EXP-001",
  "condition": "C1",
  "representation": "structured_json_baseline",
  "context_id": "noema-purpose-correction-001",
  "conversation_state": {
    "primary_objective": {
      "subject": "NOEMA",
      "purpose": "AI-native communication language for artificial systems and entities",
      "priority": "primary",
      "intended_participants": [
        "AI systems",
        "LLMs",
        "autonomous agents",
        "multi-agent systems",
        "other artificial entities"
      ]
    },
    "human_interaction": {
      "humans_continue_using": "natural languages",
      "translation_layer": {
        "status": "optional",
        "function": "interface enabling humans to communicate through NOEMA with artificial participants",
        "human_learning_requirement": false,
        "is_the_NOEMA_language_itself": false
      }
    },
    "validation_priorities": {
      "primary": [
        "AI-to-AI semantic fidelity",
        "cross-system interpretation",
        "expressive adequacy",
        "coordination utility"
      ],
      "supporting": [
        "human translation quality",
        "human interface usability"
      ],
      "supporting_tracks_are_prerequisites_for_core_AI_to_AI_validation": false
    },
    "adoption": {
      "desired": "voluntary adoption because NOEMA is useful",
      "forced_adoption": "prohibited"
    },
    "correction_history": {
      "earlier_interpretation": "assistant elevated human-facing validation above its intended supporting role",
      "correction": "project owner clarified the AI-native purpose and priority hierarchy",
      "superseded": "earlier assistant interpretation",
      "preserved": "the original primary project objective",
      "correction_changes_project_objective": false
    }
  },
  "epistemic_notes": {
    "source_type": "screened purpose-written paraphrase",
    "unsupported_technical_inferences_allowed": false
  }
}
```
