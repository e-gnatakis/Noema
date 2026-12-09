# NOEMA Semantic Translation Benchmark — pilot 0.1

**Status:** Experimental benchmark scaffold. Not a validated benchmark and not evidence that NOEMA outperforms English.

## Why this exists

The conversation-translation pilots identified recurring risks: speech-act loss, negation-scope expansion, attribution drift, conditional-direction collapse, unresolved reference, and invented specificity. This folder turns those observations into a small, reproducible evaluation format.

The benchmark compares three representations of the same input:

1. **Source English** — the original controlled utterance and its necessary context.
2. **Structured English** — an explicit, plain-English annotation of the same semantic features.
3. **Candidate NOEMA frame** — a typed, machine-readable semantic scaffold.

Important: the candidate frame is **not NOEMA source syntax**. The current executable grammar does not yet express these semantic structures. Calling this frame “NOEMA code” would overstate the implementation.

## Pilot corpus

The cases.json file contains synthetic, non-personal examples selected to cover distinct semantic phenomena. It deliberately includes questions, permissions, prohibitions, conditions, attribution, quantification and unresolved references. These cases are fixtures, not a representative sample of natural language.

Each case contains source utterance and minimal context; structured-English baseline; candidate NOEMA frame; gold semantic labels; phenomenon and annotation notes.

Gold labels are human-authored hypotheses about the intended reading. They require independent review before being treated as adjudicated ground truth.

## Reproduction

From the repository root, run:

    python experiments/semantic-translation-benchmark/evaluate.py
    python -m unittest discover -s experiments/semantic-translation-benchmark -p "test_*.py" -v

To score a reconstruction file:

    python experiments/semantic-translation-benchmark/evaluate.py --predictions path/to/predictions.json

Prediction file shape (one object per case ID):

    {
      "case-001": {
        "speech_act": "permission",
        "proposition": "publish_recording",
        "polarity": "positive",
        "modality": "permitted",
        "condition": "all_participants_agree",
        "scope": "condition_limits_permission",
        "attribution": "speaker_A",
        "reference": null,
        "epistemic_status": "asserted",
        "quantifier": "every_participant",
        "constraints": ["consent_required"],
        "unsupported_claims": []
      }
    }

The evaluator reports exact-match accuracy for categorical fields and set precision/recall/F1 for list fields. Missing fields are scored as incorrect. An empty gold and empty predicted set scores 1.0; extra unsupported claims are penalised.

## Label field guide

- **speech_act:** assertion, question, permission, directive, correction, revocation, and similar communicative force.
- **proposition:** the controlled proposition/action being evaluated.
- **polarity:** positive or negative polarity of that proposition.
- **modality:** modal force such as permitted, required, or not_authorized. Use null when no modality is expressed; do not use this field as a substitute for uncertainty.
- **condition:** a conditional antecedent or explicit condition. Temporal expressions such as “from now on” belong in scope, not here.
- **scope:** what the operator, condition, negation, or speech act governs.
- **attribution:** the participant to whom the utterance or reported claim is attributed.
- **reference:** resolved or unresolved discourse referents.
- **epistemic_status:** asserted, questioned, unresolved, underspecified, or another explicitly defined status.
- **quantifier:** a controlled quantifier label where relevant.
- **constraints:** additional meaning-preserving constraints that must survive reconstruction.
- **unsupported_claims:** claims added by the interpreter that are not licensed by the source.

These labels are deliberately coarse for the pilot. They are an evaluation vocabulary, not a final NOEMA ontology.

## Experimental procedure

1. Freeze a case version and its gold labels before collecting interpretations.
2. Give each interpreter exactly one representation condition at a time; do not show source text during reconstruction.
3. Randomise case order and condition order where feasible.
4. Collect structured predictions in the documented schema, including explicit nulls and empty lists.
5. Score each condition with the same evaluator.
6. Have a separate reviewer inspect disagreements and ambiguous gold labels.
7. Report per-feature errors, not only one aggregate score.

A valid independent comparison requires separate interpreters or a genuinely blind evaluation process. The same assistant authoring the source labels, candidate frame and reconstruction is not independent validation.

## What this benchmark can and cannot show

It can measure whether a supplied reconstruction preserves the selected labels in these fixtures. It cannot by itself measure natural-language understanding, cognitive effects, general language quality, usability, or semantic superiority. The gold labels may be incomplete or disputed. The corpus is small and synthetic; results must not be generalised beyond it.

## Privacy and governance

The initial corpus is synthetic. Do not add raw private conversation logs. Any future conversation-derived case must be privacy-screened, minimised, appropriately authorised, and reviewed separately for publication. Permission to use material for research does not automatically grant permission to publish it.

## Next gate

Before adding more cases, obtain an independent review of the schema and gold labels. Then run the same cases through English, structured English and the candidate frame with independent interpreters. Only after that should repeated failure patterns motivate changes to NOEMA's formal semantic layer.
