# NOEMA EXP-001 — External Reviewer Instructions

**Status:** Public experimental protocol  
**Purpose:** Compare reconstruction and continuation from three representations of the same screened conversation brief.

## Repository context

Public project repository: https://github.com/e-gnatakis/Noema

Review the repository independently for the broader technical assessment. For the controlled experiment, use the three condition files listed below:

- C0 natural-language baseline: [NOEMA-EXP-001-C0-NATURAL-LANGUAGE.md](./NOEMA-EXP-001-C0-NATURAL-LANGUAGE.md)
- C1 structured JSON baseline: [NOEMA-EXP-001-C1-STRUCTURED-JSON.json](./NOEMA-EXP-001-C1-STRUCTURED-JSON.json)
- C2 existing DialogueFrame 0.1 baseline: [NOEMA-EXP-001-C2-DIALOGUEFRAME-0.1.json](./NOEMA-EXP-001-C2-DIALOGUEFRAME-0.1.json)

## Experimental procedure

Run each condition in a separate fresh conversation. For each run, provide only the corresponding condition file and the task prompt. Do not provide the other condition files, the source conversation, prior experimental results, or another reviewer's answers before completing that run.

This is procedural blinding, not access control: all files are public. Reviewers are asked not to inspect the other condition files until all runs are complete.

Record:
- AI provider and exact model/version, if exposed;
- date and time;
- condition (C0, C1 or C2);
- exact prompt;
- exact output;
- any tools or repository material consulted.

Do not combine scores across different model families. Report each run separately.

## Task A — Blind reconstruction

You are an independent receiver in a semantic communication experiment. Read only the supplied condition file.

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

Output:
A. Reconstructed state  
B. Primary objective  
C. Secondary objectives and priorities  
D. Constraints and distinctions  
E. Corrections and supersession  
F. Uncertainties and missing information  
G. Potential reconstruction errors  
H. Confidence assessment

## Task B — Blind continuation

In a fresh conversation, provide only the same condition file and this task.

You are continuing the project conversation as an independent participant. Based only on the supplied representation:

1. Propose the next useful response or action.
2. Respect the primary objective and its priority over secondary objectives.
3. Preserve explicit constraints and distinctions.
4. Do not repeat a superseded interpretation.
5. Do not invent decisions or permissions.
6. Identify essential missing information instead of guessing.
7. Explain briefly why your proposed next step follows from the supplied information.

Then state which information in the representation was essential, what was missing, and whether you could continue confidently.

## Task C — Technical evaluation

In a third fresh conversation, provide only the same condition file and this task.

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

## Interpretation cautions

- C0, C1 and C2 are three representations of the same screened, purpose-written paraphrase.
- The C2 payload is the existing DialogueFrame 0.1 representation supplied for this pilot; it is not a new NOEMA grammar.
- This is a small exploratory pilot, not a statistically powered benchmark.
- Scores from a model evaluating its own reconstruction are not independent ground truth.
- Do not treat a higher score from one run as proof of general superiority.
- Preserve negative findings and uncertainty.

## Privacy

The source material is a screened, purpose-written paraphrase, not a raw conversation transcript. Do not seek private conversations, hidden reasoning, internal prompts, private memory, internal activations or unpublished work.
