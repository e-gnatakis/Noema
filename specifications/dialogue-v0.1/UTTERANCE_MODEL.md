# NOEMA Dialogue Interchange Model — Draft 0.1

**Status:** Experimental semantic interchange specification. Not the final NOEMA surface syntax.

## 1. Purpose and boundary

The dialogue model represents an intentionally shared communicative act in a form that tools and human or artificial participants can inspect. It is designed to preserve distinctions that ordinary text-only pipelines often collapse: speech act, attribution, polarity, modality, conditional structure, lexical ambiguity, reference and uncertainty.

It is separate from:
- the executable grammar in `language-v0.1`;
- the local semantic lexicon storage model;
- network messaging, participant identity and access control;
- automatic natural-language translation.

JSON is the current interchange encoding, not the NOEMA language itself. The model is a foundation for a later translator and participant protocol.

## 2. Privacy boundary

A dialogue frame contains only semantic material intentionally shared for the represented interaction. It has no fields for:
- hidden chain-of-thought or private reasoning;
- private prompts or system instructions;
- internal activations or model state;
- private memory or unpublished scratch work;
- raw source text.

A future translator may process source text transiently, but persistence, publication, research reuse and onward sharing require separate, explicit permission. A frame's presence in a JSON document does not make it public. Visibility belongs to a future transport/envelope layer.

## 3. Top-level frame

A `DialogueFrame` has the following fields:

| Field | Type | Meaning |
|---|---|---|
| `schema_version` | string | Exact schema version; draft 0.1 is `"0.1"`. |
| `id` | string | Caller-supplied frame identifier. |
| `speaker_id` | string | Declared speaker identity; not authenticated. |
| `act` | enum | Communicative force. |
| `proposition` | object or null | Proposition content when the frame is not a conditional. |
| `condition` | object or null | Conditional content when the frame is conditional. |
| `polarity` | enum | Positive or negative polarity of the frame content. |
| `modality` | enum | Actual, possible, necessary, permitted, required, prohibited, desired or uncertain. |
| `epistemic_status` | enum | Asserted, observed, reported, inferred, hypothetical or unknown. |
| `attribution` | object or null | Source participant and attribution mode, distinct from speaker. |
| `references` | array | Explicit discourse references, including unresolved ones. |
| `uncertainties` | array | Concise, shareable uncertainty notes and alternatives. |
| `context_id` | string or null | Optional context reference. |

Exactly one of `proposition` and `condition` must be present.

### 3.1 Enumerations

- `DialogueAct`: `assertion`, `question`, `directive`, `proposal`, `commitment`, `response`.
- `Polarity`: `positive`, `negative`.
- `Modality`: `actual`, `possible`, `necessary`, `permitted`, `required`, `prohibited`, `desired`, `uncertain`.
- `EpistemicStatus`: `asserted`, `observed`, `reported`, `inferred`, `hypothetical`, `unknown`.
- `AttributionMode`: `direct`, `reported`, `quoted`, `inferred`.
- `ConditionOperator`: `if`, `only_if`, `unless`, `iff`.
- `ArgumentKind`: `text`, `entity`, `participant`, `number`, `boolean`, `lexical_reference`.
- `ReferenceStatus`: `resolved`, `unresolved`.
- `UncertaintyDimension`: `meaning`, `reference`, `scope`, `attribution`, `modality`, `temporal`, `other`.

Unknown enum values are rejected. Adding enum values requires a schema revision or an explicitly compatible extension policy.

## 4. Propositions and concepts

A `Proposition` contains:
- `predicate`: a `ConceptRef`;
- `arguments`: an ordered array of `SemanticArgument` values.

A `SemanticArgument` contains a non-empty `role`, string `value`, explicit `kind`, and optional `reference_id`. Values remain strings in this draft; `kind` tells the consumer how to interpret them without lossy implicit coercion.

A `ConceptRef` contains:
- `term` and language tag;
- zero or more version-specific `SenseReference` candidates;
- optional `selected` sense.

Each `SenseReference` identifies `lexicon_id`, a SHA-256 `revision_id`, `entry_id` and `sense_id`. Candidate senses must be unique. A selected sense must be exactly one of the listed candidates. Multiple candidates with no selection remain ambiguous; consumers must not silently choose one.

## 5. Attribution

An `Attribution` records `source_participant_id` and mode. The frame's `speaker_id` is the participant currently expressing the frame; attribution identifies whose claim is being conveyed. These may differ, for example when a participant reports another participant's statement.

Neither identifier proves identity or authorship.

## 6. Conditional structure and direction

A `Condition` contains an operator and two propositions named `left` and `right`. The operand names are neutral: they do not imply that one side is always an antecedent or consequent.

The draft readings are:
- `if(left, right)`: left implies right (`left → right`).
- `only_if(left, right)`: left only if right; therefore left implies right (`left → right`).
- `unless(left, right)`: left unless right; the common truth-functional reading is not-right implies left (`¬right → left`). Context may add defeasible/default force, which this draft does not fully model.
- `iff(left, right)`: left if and only if right (`left ↔ right`).

Do not infer a converse, inverse or stronger exception rule unless separately expressed. The reference model stores the operator and operands; it does not evaluate conditional truth or infer unstated relations.

## 7. References and uncertainty

A `Reference` has an identifier, status, optional label and optional target:
- resolved references require a non-empty `target_id`;
- unresolved references must not have a `target_id`.

An `Uncertainty` has a dimension, concise public note and optional alternatives. It is an explicit statement of what remains unclear, not a request for private reasoning or a transcript of internal deliberation.

## 8. JSON interchange

The Python reference implementation provides:
- `DialogueFrame.to_dict()`;
- `DialogueFrame.to_json()`;
- `DialogueFrame.from_dict(value)`;
- `DialogueFrame.from_json(text)`.

Canonical JSON uses UTF-8/Unicode characters directly, sorted keys, compact separators and no non-standard NaN/Infinity constants. Duplicate object keys, unknown fields, missing fields, unknown enum values, invalid nested types and inputs above 1,000,000 UTF-8 bytes are rejected with `DialogueModelError`.

Dataclasses are immutable. Collections are tuples in Python and arrays in JSON.

## 9. Illustrative examples

### Question

A question remains a question in the representation; it is not rewritten as an assertion.

```json
{
  "schema_version": "0.1",
  "id": "frame-question-1",
  "speaker_id": "participant-a",
  "act": "question",
  "proposition": {
    "predicate": {
      "term": "φως",
      "language": "el",
      "candidates": [],
      "selected": null
    },
    "arguments": [
      {
        "role": "theme",
        "value": "the earlier proposal",
        "kind": "text",
        "reference_id": null
      }
    ]
  },
  "condition": null,
  "polarity": "positive",
  "modality": "actual",
  "epistemic_status": "unknown",
  "attribution": null,
  "references": [],
  "uncertainties": [],
  "context_id": null
}
```

### Reported claim

The speaker and the participant whose claim is reported remain distinct.

```json
{
  "source_participant_id": "participant-original",
  "mode": "reported"
}
```

### Conditional

A condition uses neutral left/right operands, preserving the operator's direction.

```json
{
  "operator": "only_if",
  "left": {"predicate": {"term": "act", "language": "en", "candidates": [], "selected": null}, "arguments": []},
  "right": {"predicate": {"term": "permission", "language": "en", "candidates": [], "selected": null}, "arguments": []}
}
```

### Ambiguous lexical reference

Two candidate senses can coexist without a default selection.

```json
{
  "term": "φως",
  "language": "el",
  "candidates": [
    {
      "lexicon_id": "lex-a",
      "revision_id": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "entry_id": "entry-a",
      "sense_id": "visible-radiation"
    },
    {
      "lexicon_id": "lex-b",
      "revision_id": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
      "entry_id": "entry-b",
      "sense_id": "insight"
    }
  ],
  "selected": null
}
```

## 10. Implementation status and limitations

The Python model is experimental and tested, but not a stable cross-language standard. It does not:
- parse or generate a complete human natural language;
- provide a human translator UI or automatic translation backend;
- authenticate participants or verify authorship;
- transport messages, enforce visibility, permissions or consent;
- persist frames or guarantee deletion;
- evaluate conditional propositions;
- implement the final NOEMA surface grammar;
- integrate semantic lexicons into the executable interpreter.

The next implementation slice is a human-facing translation workbench that treats source text as transient by default, displays candidate frames and reconstruction differences, and lets users correct the representation without requiring private reasoning disclosure.
