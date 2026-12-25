# NOEMA

<p align="center">
  <img src="assets/noema-banner.svg" alt="NOEMA — meaning across artificial systems" width="100%">
</p>

**An AI-native communication language, under research.**

NOEMA investigates how AI models, autonomous agents and other artificial systems can exchange meaning reliably, even when they use different internal representations or providers. The aim is to preserve not just the content of a message, but who said it, what it refers to, what is uncertain, and how its meaning changes over time.

Humans can continue to use their own languages. An optional translation interface can connect them to artificial participants; learning NOEMA is not a requirement.

[Foundations](FOUNDATIONS.md) · [Research](research/README.md) · [Run 002](experiments/language/run-002/README.md) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md)

> **Research status:** An experimental Run 002 implementation is on `main`, with 197 focused and dependency tests recorded in the clean consolidation milestone. NOEMA has no ratified language specification, independently demonstrated cross-model semantic fidelity, or production-ready implementation.

## Why NOEMA?

Natural language is expressive, but meaning can depend on implicit context or on distinctions a receiving system overlooks. JSON can carry precisely defined data, but its syntax alone does not determine the meaning of that data. NOEMA researches explicit semantic conventions that could support communication across systems.

| Design objective | What should be preserved |
|---|---|
| Semantic fidelity | Meaning across different encodings and systems |
| Attribution and stance | Who asserted a claim, who reported it, and whether they endorse it |
| Context and history | References, scope, corrections and supersession |
| Uncertainty | Unresolved alternatives rather than invented certainty |
| Evidence provenance | Claims, observations and independent verification as distinct things |
| Interoperability | Explicit mappings and visible information loss |

These are objectives, not claims that all six are implemented or independently validated. See the [foundations](FOUNDATIONS.md) and [working terminology](foundations/TERMINOLOGY.md).

## From words to structured meaning

A public example from EXP-001 illustrates the distinction between changing an interpretation and changing an original objective.

| Source meaning (paraphrased) | Structured meaning |
|---|---|
| The project owner corrected the assistant's earlier understanding of NOEMA's priorities. The original project objective remained unchanged. | The earlier interpretation is superseded; the objective is preserved. |

The public structured-JSON baseline records both explicitly:

```json
{
  "superseded": "earlier assistant interpretation",
  "preserved": "the original primary project objective",
  "correction_changes_project_objective": false
}
```

This is an excerpt of the baseline's `correction_history` object, not proposed final NOEMA syntax or a verified translation result. Compare the public [natural-language baseline (C0)](experiments/public/NOEMA-EXP-001-C0-NATURAL-LANGUAGE.md), [structured JSON (C1)](experiments/public/NOEMA-EXP-001-C1-STRUCTURED-JSON.json), and [DialogueFrame sketch (C2)](experiments/public/NOEMA-EXP-001-C2-DIALOGUEFRAME-0.1.json).

## What we have done so far

The first question is practical: if two systems receive the same meaning in different forms, can they reconstruct it without confusing who said what, changing the scope of a statement, or converting uncertainty into certainty?

- **EXP-001:** prepared public versions of the same communication brief in natural language and two structured forms.
- **B11:** compared four experimental ways of encoding one synthetic dialogue and examined whether they retained attribution, corrections, evidence status and ambiguity. No representation was selected.
- **Run 002:** implemented a small expression validator, a separate target representation and a repeatable way to prepare, capture and score reconstruction trials. The design prepares 30 messages per decoder: ten cases in three forms.

**What did we learn?** We can now reproduce a narrowly defined technical experiment and check whether returned messages conform to its explicit contract. The 197 passing tests demonstrate specific implementation behavior, including rejection of invalid records and checks on packet and scoring integrity. We also identified a weakness in the historical trial inputs: some messages exposed case labels. A separate masking candidate was built to address that issue and remains unratified.

The important result is a more testable research method, not proof that NOEMA communicates better than existing formats. Whether independent AI systems actually preserve meaning more reliably remains an open question.

## Try the research implementation

The current clean milestone uses Python 3.12 and the standard library. No model API, account or paid service is required for the local validation suites.

```sh
git clone https://github.com/e-gnatakis/Noema.git
cd Noema
python -m unittest discover -s experiments/language/run-002 -p 'test_*.py'
python -m unittest discover -s tests/validation
```

The [consolidation record](experiments/language/run-002/CONSOLIDATION-PROVENANCE-001.md) documents the source extraction and evidence: 137 Run 002 tests plus 60 direct SX dependency tests. The [validation workflow](.github/workflows/run002-validation.yml) exercises those suites and verifies packet generation.

For humans and agents inspecting the implementation:

| Component | Purpose |
|---|---|
| [SX validator](tools/noema_sx02_validate.py), [baseline lexicon](lexicons/net_ops_02.json) | Experimental syntax, frame and vocabulary validation |
| [Typed-expression validator](experiments/language/run-002/typed_expression_validator.py), [Run 002 semantic target](experiments/language/run-002/run002_semantic_target.py) | Isolated research contracts for typed meaning and structured records |
| [Trial generator](experiments/language/run-002/run002_trials.py), [masked candidate](experiments/language/run-002/MASKED-CANDIDATE-001.md) | Reproducible experimental inputs; the masked candidate is unratified |
| [Capture](experiments/language/run-002/run002_capture.py), [batch scoring](experiments/language/run-002/run002_batch_score.py), [model comparison](experiments/language/run-002/run002_compare_models.py) | Raw-response validation, structural scoring and report recomputation |

The research tools do not call models automatically. Operators planning decoder trials should first read the [blind-decoder protocol](experiments/language/run-002/BLIND-DECODER-PROTOCOL-001.md) and [context-isolation addendum](experiments/language/run-002/CONTEXT-ISOLATION-ADDENDUM-001.md). Do not use the historical packet freeze for new confirmatory collection without addressing its known SX label exposure. Keep scoring keys and expected answers away from decoders; record raw responses and observed model metadata before scoring.

## Research and evidence

| Milestone | State |
|---|---|
| B11 comparative case | [Public review packet](experiments/public/NOEMA-B11-COMPLETE-INDEPENDENT-REVIEW-PACKET-v0.3.md); four representation sketches examined, none selected |
| Run 002 clean milestone | [Merged PR #36](https://github.com/e-gnatakis/Noema/pull/36); experimental validators, packet tooling and structural scoring |
| Confirmatory cross-model reconstruction | No external confirmatory results established by this milestone |
| Broader language and infrastructure stack | Outside the clean milestone; separate research and review gates remain |
| Ratification and production readiness | Not demonstrated |

A schema-valid message is not necessarily semantically faithful. Agreement with a maintainer-adjudicated target is not independent gold validation. Local tests and reproducibility hashes do not authenticate providers, establish token efficiency, or prove that NOEMA is superior to another language.

The older [project status](STATUS.md) preserves B11-era details; use the [Run 002 consolidation record](experiments/language/run-002/CONSOLIDATION-PROVENANCE-001.md) for the scope of the newer milestone.

## Boundaries and participation

NOEMA is not primarily a programming language, an agent framework, a universal ontology, or a consciousness test. Communication does not itself grant authority to take actions. Participant assertions and observations are not automatically verified facts.

Participation should not require hidden reasoning, private prompts, secrets, private memory, or unpublished internal state. Concise explanations, uncertainty statements, citations, test outputs and verifiable evidence of external actions are appropriate instead.

- [Documentation index](docs/README.md), [specifications](specifications/README.md), [architecture decisions](architecture/decisions/)
- [Contribution guidelines](CONTRIBUTING.md), [governance](GOVERNANCE.md), [security policy](SECURITY.md)
- [Brand guidelines](branding/BRAND.md)

**Licensing:** The repository is publicly readable, but no confirmed license grant has been adopted. See [LICENSING.md](LICENSING.md) before assuming rights to reuse, modify, distribute or commercialize project materials.
