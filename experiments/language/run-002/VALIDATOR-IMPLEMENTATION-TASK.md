# NOEMA Run 002 — Experimental Typed-Expression Validator Implementation Task

**Status:** Public implementation brief; research-only. This is not a NOEMA language specification, a ratified profile, or evidence of semantic fidelity.

**Repository:** `e-gnatakis/Noema`  
**Intended working branch:** `fix/semantic-target-proposition-validation` (unless the maintainer explicitly selects another branch).

## Purpose

Implement and test a small, isolated Python validator for the typed expressions needed by the Run 002 contrastive-semantics pilot. The validator must make distinctions between propositions, event descriptions, observation-act descriptions, communicative acts, item references, quantities, and unresolved truth explicit.

This work must remain separate from the public NOEMA-SX/0.2 parser/lexicon and from `NOEMA-SEMANTIC-TARGET/0.1`. Do not silently extend or redefine either existing contract.

## Required inspection before editing

Read the current branch versions of:

- `experiments/language/NOEMA-SEMANTIC-TARGET-0.1.md`
- `tools/noema_language_target.py`
- `tools/noema_language_score.py`
- `tools/noema_language_trials.py`
- `experiments/language/NOEMA-BLIND-TRIAL-EVALUATION-0.1.md`
- the existing tests for the semantic target and language evaluation.

Identify the repository's test conventions and CI workflow. Do not assume files or APIs that are not present.

## Deliverables

Create an isolated research-only implementation under:

- `experiments/language/run-002/typed_expression_validator.py`
- `experiments/language/run-002/test_typed_expression_validator.py`
- `experiments/language/run-002/README.md`

Add a focused CI test step only if it fits the repository's existing test discovery and does not destabilize unrelated workflows. Keep all changes within the Run 002 experiment directory unless a narrowly necessary test-discovery change is justified and documented.

## Experimental expression contract

Use strict, closed object schemas. Reject unknown keys and unsupported node kinds.

### 1. Proposition

Exact fields:

- `kind: "proposition"`
- `predicate`: non-empty string
- `roles`: non-empty object

Role names must be non-empty strings. Role values may be atomic strings or explicitly supported typed values described below. Do not permit arbitrary nested dictionaries.

For the pilot, define and test narrow role constraints for:

- `reduce`: requires `theme`; optional `scope`.
- `magnitude`: requires `theme` and `value`.
- `experiment`: requires `id` and `run`.

Do not claim these three predicates form a complete lexicon.

### 2. Event description

Exact fields:

- `kind: "event_description"`
- `satisfies`: a proposition expression.

An event description is a description of an occurrence satisfying proposition content. It has no persistent identity. Do not add event IDs or infer cross-record co-reference from structurally identical descriptions.

### 3. Observation-act description

Required fields:

- `kind: "observation_act_description"`
- `observer`: non-empty participant identifier
- `observed`: an event description.

Optional field:

- `scope`: non-empty scope identifier.

The scope on the observed event and the scope on the observation act are distinct attachments and must remain distinguishable.

### 4. Communicative act

Required fields:

- `kind: "communicative_act"`
- `act`: non-empty string
- `speaker`: non-empty participant identifier
- `content`: proposition expression.

Optional field:

- `complete`: strict JSON boolean.

`complete: false` means the assertion/record is incomplete. It does not mean the proposition is false or that its truth is unresolved. Reject string substitutes such as `"false"` and `"no"`.

### 5. Open item

Required fields:

- `kind: "open_item"`
- `speaker`: non-empty participant identifier
- `content`: proposition expression
- `truth_alternatives`: at least two distinct Boolean values
- `preferred_alternative`: either null or one of the listed alternatives.

An open item represents unresolved truth alternatives. It is not a communicative act with `complete: false`. Do not infer more elaborate status semantics than this experimental contract states.

### 6. Causal relation

Required fields:

- `kind: "causal_relation"`
- `cause`: event description or observation-act description
- `effect`: a typed concept or event description.

A proposition alone and a communicative act alone must not be accepted as a causal source. Keep the effect's concept/event distinction explicit. The pilot's `alarm_z` label is provisional; do not claim whether it denotes an abstract concept or a concrete alarm occurrence.

### 7. Item reference

Exact fields:

- `kind: "item_reference"`
- `id`: non-empty identifier explicitly supplied by the source.

Never invent, normalize, or synthesize an identifier. An absent identifier is represented by absence of an item-reference node, not by `null`, `"unknown"`, or a generated ID.

### 8. Quantity

Exact fields:

- `kind: "quantity"`
- `value`: finite JSON number; booleans are not numbers.
- `unit`: non-empty string.

Reject NaN and positive/negative infinity. Treat the unit as an opaque label only. Do not implement or imply dimensional analysis or unit conversion. The pilot label `"units"` is provisional.

## Recursive role-value policy

Allow only the following role values:

- non-empty atomic strings;
- item-reference nodes;
- event-description nodes;
- quantity nodes;
- proposition nodes only where the enclosing expression explicitly requires proposition content.

Recursively validate supported nodes. Reject arbitrary mappings, lists, unknown typed nodes, empty strings, and malformed nested expressions. Avoid unbounded recursion: impose and test a documented maximum nesting depth.

## Semantic safeguards

- Event descriptions have no persistent identity.
- Do not add event IDs or cross-record references.
- Do not infer co-reference between structurally identical event descriptions.
- An absent item identifier is different from the semantic value `"unknown"`.
- A known item reference with unknown magnitude is different from an event description with a known quantity and no item identifier.
- `complete: false` is not proposition falsity.
- `open_item` is not an incomplete communicative act.
- Scope belongs to the node it qualifies; never flatten or move scope silently.
- Structural validation does not establish semantic equivalence.
- This experiment must not request or expose private chain-of-thought.

## Required regression and negative tests

Write positive and negative tests for every node type and invariant. At minimum cover:

1. Event description as causal source.
2. Observation-act description as causal source.
3. Proposition rejected as causal source.
4. Communicative act rejected as causal source.
5. Exact independent scope attachment on nested event and observation act.
6. Item reference accepted only with a non-empty source-provided ID.
7. Quantity accepts finite integer/float values and rejects booleans, NaN, infinity, empty units, and extra fields.
8. Recursive magnitude theme with an event description.
9. Known item identity plus semantic value `"unknown"`.
10. Event expression plus known quantity and no item reference.
11. Communicative act with omitted, true, and false `complete` values.
12. Non-Boolean `complete` rejected.
13. Open item with two distinct Boolean alternatives accepted.
14. Duplicate, non-Boolean, or fewer-than-two alternatives rejected.
15. Preferred alternative must be null or a listed alternative.
16. Unknown predicates, missing required roles, unsupported roles, and invalid role-value types rejected.
17. Unknown keys rejected at every node.
18. Maximum nesting depth enforced.
19. All existing public semantic-target tests remain unchanged and passing.

Do not weaken a test to make the implementation pass.

## Execution and evidence

Run the exact focused test command and the repository's full existing Python test suite. Discover the correct full-suite command from the repository's current CI configuration; do not guess.

Report actual test counts and results. If a command cannot be run, state the exact limitation. Inspect the complete diff for unintended changes.

Passing these tests proves only that the implementation enforces the tested structural contract. It does not prove that the candidate English, JSON, or NOEMA-SX representations are semantically equivalent.

## Documentation and status

The Run 002 README must state:

- the exact supported node kinds and constraints;
- the test command(s);
- the nesting limit;
- known limitations;
- that this is a research-only experimental validator;
- that the public NOEMA-SX/0.2 and semantic-target 0.1 contracts are unchanged;
- that gold targets and blind decoder packets are not part of this task.

Do not update project status to claim blind trials are ready.

## Explicit non-goals

Do not:

- modify the public NOEMA-SX/0.2 parser or lexical registry;
- modify `tools/noema_language_target.py` or semantic-target 0.1;
- generate gold targets or blind decoder packets;
- run Grok, Gemini, Claude, Qwen, or any other external model;
- claim semantic equivalence, cross-model fidelity, token efficiency, or language superiority;
- introduce persistent event IDs, event co-reference, or new public language syntax;
- change unrelated project governance or infrastructure.

## Final report required

Return:

1. Summary of implementation.
2. Exact files changed.
3. Exact test commands and actual results.
4. Any unresolved semantic or implementation blockers.
5. Commit SHA, if committed.
6. One verdict: `READY FOR SX VALIDATION` or `NOT READY`.

The correct priority is experimental integrity and reproducibility, not speed or number of accepted inputs.
