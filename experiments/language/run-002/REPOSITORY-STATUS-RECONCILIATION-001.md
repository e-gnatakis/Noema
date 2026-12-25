# NOEMA Run 002 — Repository Status Reconciliation 001

**Date:** 2026-12-17  
**Scope:** Public repository branch `fix/semantic-target-proposition-validation`, private research repository `e-gnatakis/Noema-private`, and the Run 002 conversation decisions.  
**Status:** Internal reconciliation record; no external evaluator involved.

## 1. Authoritative repository state

The current public Run 002 work is on `e-gnatakis/Noema`, branch `fix/semantic-target-proposition-validation`.

- PR #30 is open, draft, and unmerged.
- PR head at audit time: `12b509e4b069a3e51434fbb58a88abbe9eaa5f18`.
- The private repository contains the earlier design/validator history through 2026-12-16. The later Run 002 corpus, adjudication, scorer, and packet-generator work is recorded in the public branch.
- No PR merge, default-branch update, external decoder execution, or response capture is recorded.

## 2. Verified validation evidence

For the audited PR head, GitHub Actions reported successful completed runs:

- Run 002 candidate validation: run `50111580134`, job `run002-tests`, all steps successful.
- NOEMA-SX/0.2 candidate validation: run `50111595671`, job `validator-tests`, all steps successful.

The committed Run 002 validation record reports 79 focused tests and 238 existing validation tests. The SX workflow includes parser/frame/experimental-lexicon checks, representation-size measurement, and cross-language participant-authentication vectors.

These checks establish implementation and structural/lexical acceptance only. They do not establish semantic equivalence, cross-model fidelity, token efficiency, or language superiority.

## 3. Gold status reconciliation

The authoritative freeze decision is `GOLD-ADJUDICATION-001.md`, together with `gold-targets-0.1.json`.

- Ten targets A1–E2 are frozen for this specific Run 002 experiment by internal maintainer adjudication.
- The frozen file declares `status: frozen_maintainer_adjudication`.
- `gold-target-candidates-draft.json` is retained as pre-freeze history.
- The freeze is not an external audit, public standard, or proof of semantic equivalence.
- Any future change to a frozen target requires a new versioned adjudication record; do not silently modify gold after decoder outputs are observed.

Earlier documents `SEMANTIC-ADJUDICATION-001.md`, `SOURCE-CASES-REVISION-001.md`, and `SX-CANDIDATE-VALIDATION-001.md` contain pre-freeze wording such as “not frozen”, “do not generate gold”, or “target mappings remain draft”. Those statements describe earlier checkpoints and are superseded by `GOLD-ADJUDICATION-001.md` and this reconciliation record. They are retained as historical records, not silently rewritten.

## 4. Frozen contrast definitions

- **A:** Same alarm event effect; causal source differs between a decrease event and an observation act of that event.
- **B:** Same observer and proposition; event scope and observation scope attach to opposite intervals.
- **C:** Magnitude theme differs between an explicit source item reference and a nested event description without event identity.
- **D:** Same source item reference; magnitude differs between `unknown` and quantity 3 with opaque unit `units`.
- **E:** Exact same `ran(experiment=e, run=r2)` proposition; incomplete assertion versus unresolved open item with both Boolean alternatives and no preferred alternative.

E2's `open_truth` interpretation is a declared, experiment-specific epistemic annotation: it describes the unresolved state of an OPEN item, not a second assertion. This is a maintainer decision for the pilot, not a universal semantic claim.

## 5. Packet-generation and execution status

The generator `run002_trials.py` is implemented and its regression coverage is included in the successful Run 002 test suite.

The planned command is:

```bash
python experiments/language/run-002/run002_trials.py \
  --repeats 1 \
  --seed 20261217 \
  --output-dir /tmp/noema-run-002
```

Expected output:

- `decoder_packets.jsonl`: 30 packets, containing only trial ID, common instruction, and one message.
- `answer_key.json`: separate private mapping of trial IDs to case, representation, and frozen gold.
- `trial_metadata.json`: seed and SHA-256 reproducibility metadata.

The generator creates files; it does not call models. At one repetition, the planned four-decoder comparison (Grok, Gemini, Claude, Qwen) requires 30 attempts per decoder, 120 total. Every packet must be run in a fresh independent conversation. The answer key, gold, case IDs, representation labels, and alternate encodings must never be shown to decoders.

**At the time of this audit, packet generation has not been executed and no external model responses have been collected or scored.** Do not describe the 120 attempts as completed.

## 6. Next internal actions

1. Reconcile documentation references against this record without rewriting historical adjudication artifacts.
2. Execute the packet generator in a controlled environment and verify the three output files, packet count, exact trial-ID uniqueness, answer-key separation, and SHA-256 metadata.
3. Independently inspect a sample of generated packets to confirm that case IDs, representation labels, and gold are absent from decoder-facing packets.
4. Only then begin manual decoder execution under `BLIND-DECODER-PROTOCOL-001.md`, preserving raw outputs and actual provider/model metadata.
5. Freeze each decoder's raw JSONL file and its SHA-256 before scoring.
6. Do not merge PR #30 without explicit user approval.

## 7. Research constraints

- Work internally; no external evaluator is required at this stage.
- Keep the public SX/0.2 parser, `net_ops_02`, and Semantic Target 0.1 unchanged.
- Keep Run 002's experimental schema and lexicon isolated.
- No paid APIs or infrastructure.
- Do not request private chain-of-thought.
- Passing CI is not evidence that NOEMA is already a validated language.
