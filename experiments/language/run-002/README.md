# Run 002 — Experimental Typed-Expression Validator

**Status:** Research-only experimental validator. This is not a public NOEMA standard, a ratified profile, or proof of semantic equivalence.

**Blind packet review.** Freeze 001 embeds case labels inside the ten SX messages. See [Masked candidate 001](MASKED-CANDIDATE-001.md) for a separate, tested option before new collection.

## Purpose

This isolated validator provides a strict structural contract for the contrastive-semantics Run 002 pilot. It does not modify the public NOEMA-SX/0.2 parser or lexical registry, or `NOEMA-SEMANTIC-TARGET/0.1`.

## Supported node kinds

- `proposition`: pilot predicates `reduce(theme[, scope])`, `magnitude(theme, value)`, and `ran(experiment, run)`; unknown predicates and roles are rejected.
- `event_description`: a proposition that an occurrence satisfies. It has no persistent event ID.
- `observation_act_description`: a non-empty observer, an observed event description, and optional independent scope.
- `communicative_act`: act, speaker, proposition content, and optional strict Boolean `complete`.
- `open_item`: speaker, proposition content, distinct Boolean truth alternatives, and a null or listed preferred alternative.
- `causal_relation`: cause must be an event or observation-act description; effect must be a typed `concept` node or event description.
- `concept`: a non-empty opaque concept label, currently used for `alarm_z` as an opaque event-type label in the pilot.
- `item_reference`: a non-empty source-provided ID. No ID is synthesized.
- `quantity`: finite JSON number and non-empty opaque unit label; no dimensional analysis or conversion.

Role values are limited to non-empty strings and explicitly supported typed nodes. Arbitrary objects, arrays, unknown fields, and unsupported typed nodes are rejected.

## Nesting

Maximum nesting depth: `12` (root depth is zero). The validator rejects expressions that exceed this limit.

## Tests

Run from the repository root:

```sh
python -m unittest discover -s experiments/language/run-002 -p 'test_*.py' -v
```

## Limitations and safeguards

- The predicate and role set is deliberately narrow and does not constitute a complete lexicon.
- `alarm_z` is represented provisionally as a typed `concept` value. This validator does not decide whether the source term denotes an abstract concept or a concrete alarm occurrence.
- Quantity units are opaque labels.
- `complete: false` means an incomplete communicative record, not a false proposition.
- An `open_item` records unresolved truth alternatives; it is not an incomplete communicative act.
- Event descriptions have no persistent identity, and structurally identical descriptions do not establish co-reference.
- Structural validation does not establish semantic equivalence, cross-model fidelity, token efficiency, or language superiority.
- No private chain-of-thought is requested or represented.

## SX candidate validation

Ten A1–E2 candidate frames and an isolated experimental lexical registry are provided under `fixtures/` and `run002_experimental_lexicon.json`. The dedicated workflow checks parsing, frame validation, and lexical validation against both the unchanged `net_ops_02` registry and the isolated Run 002 registry. The experimental registry adds explicit `event(content=...)`, `participant(id=...)`, and `observe(observer=..., event=..., scope=...)` constructors, the explicit `ran(experiment, scope)` predicate, plus `open_truth` with an explicit `not_asserted` preferred-alternative marker and the narrow roles needed for the contrast pairs. See [SX-CANDIDATE-VALIDATION-001.md](SX-CANDIDATE-VALIDATION-001.md) for exact mappings and limitations. These constructors are experimental vocabulary, not additions to the public SX/0.2 lexicon.

E1 and E2 now use the exact same `ran(experiment=e, run=r2)` proposition; only the assertion/open-item state differs. The SX regression suite checks that identity explicitly.

A separate versioned semantic-target profile is implemented in `run002_semantic_target.py`. It validates source-provided item references against prior records and rejects forward or invented references. Ten candidate mappings are stored in `gold-target-candidates-draft.json` with status `draft_not_frozen`. The structural scorer is `run002_score.py`; it treats only `truth_alternatives` as order-insensitive and preserves record order. This schema distinguishes event descriptions, observation acts, source item references, quantities, incomplete assertions, and unresolved truth. It does not modify or reuse `NOEMA-SEMANTIC-TARGET/0.1`; these candidate targets are not frozen gold and no blind packets have been generated.

The candidate mappings were internally adjudicated and frozen for Run 002 in `gold-targets-0.1.json`; see [GOLD-ADJUDICATION-001.md](GOLD-ADJUDICATION-001.md). The pre-freeze candidate file remains preserved as `gold-target-candidates-draft.json`.

Paired controlled-English and compact-JSON inputs are stored in `representations-0.1.json`. Generate the isolated blind packets with:

```sh
python experiments/language/run-002/run002_trials.py --repeats 1 --seed 20261217 --output-dir /tmp/noema-run-002
```

Ten cases × three representations produce 30 packets per decoder. The generator creates `decoder_packets.jsonl`, a separate private `answer_key.json`, and `trial_metadata.json` with SHA-256 reproducibility hashes. Never provide the answer key or frozen gold to a decoder. Follow [BLIND-DECODER-PROTOCOL-001.md](BLIND-DECODER-PROTOCOL-001.md) for trial execution and raw response capture, and [CONTEXT-ISOLATION-ADDENDUM-001.md](CONTEXT-ISOLATION-ADDENDUM-001.md) for provider/account-level context controls. The generator prepares files only. Exploratory manual decoder outputs have since been collected for some early packets, but they are not yet formal JSONL captures and have not been officially scored. The current decoder set is Claude, Gemini, and Grok; Qwen is excluded by operator choice. The three-decoder design requires 90 response attempts for complete one-repetition coverage.


## Raw response capture validation

After collecting responses, keep one unmodified JSONL file per decoder. Validate and fingerprint each file before scoring:

```bash
python experiments/language/run-002/run002_capture.py \
  --packets /path/to/decoder_packets.jsonl \
  --metadata /path/to/trial_metadata.json \
  --responses /path/to/responses-grok.jsonl \
  --report /path/to/responses-grok.capture-report.json
```

The validator checks the exact response schema, known and unique trial IDs, a single consistent model ID, observed model version (including null) and canonical decoding settings, instruction version/hash, the canonical hash of the complete generated packet set and each trial packet, UTC timestamps, and raw-output string preservation. Capture checks the packet-set hash against supplied metadata; this is a consistency check, not an independent freeze admission. JSON parsing rejects duplicate object members at any depth, non-finite values and invalid UTF-8 before interpreting capture metadata. The batch scorer independently checks the frozen inputs. It hashes and validates the same raw byte snapshot; it never edits or scores it. The report output must be a new path; existing files, hardlinks and symlinks are never overwritten. By default, an incomplete capture fails validation. Use `--allow-partial` only when intentionally freezing a partial capture, and retain the explicit missing-trial list in the report. Repeat with the corresponding response file for each decoder.

Do not expose the private answer key during capture. Score only after all intended captures have been validated and their raw files frozen. The validator and tests are included in the focused Run 002 CI suite.

## Batch scoring and failure accounting

After capture, run the structural batch scorer against the exact packet file, matching trial metadata, private answer key, and raw response JSONL:

```bash
python experiments/language/run-002/run002_batch_score.py \
  --packets /path/to/decoder_packets.jsonl \
  --metadata /path/to/trial_metadata.json \
  --answer-key /private/path/to/answer_key.json \
  --frozen-gold experiments/language/run-002/gold-targets-0.1.json \
  --responses /path/to/responses-grok.jsonl \
  --output /private/path/to/responses-grok.scores.json
```

The scorer revalidates capture integrity, verifies that the answer-key metadata exactly matches the generated trial metadata, and checks the frozen-gold file and checked-out representation corpus against the separately pinned Freeze 001 hashes, not merely metadata supplied alongside the inputs. Each answer-key target must match the corresponding case in that hash-verified frozen-gold file. The scorer also regenerates the exact packet set and answer-key mapping from the versioned representation corpus (or Masked Candidate 001), verifying that each trial ID is bound to the correct case, representation and repetition. Row ordering within the answer key is immaterial; swapped assignments fail before scoring. Only the exact Packet Freeze 001 (seed 20261217, one repetition) or its distinct Masked Candidate 001 are admitted for scoring. Other seeds/repetitions generated by the exploratory harness are not official score inputs. Scope is recorded explicitly; the masked candidate remains unratified. This is a pinned reproducibility check, not independent gold adjudication. Duplicate members in the supplied answer key/gold fail admission; duplicates in embedded decoder JSON are retained as malformed outcomes. It emits one result for every expected trial, with status `scored`, `malformed_json`, `invalid_target`, or `missing`; malformed and invalid outputs are retained as failures, not silently discarded. Partial captures are rejected unless `--allow-partial` is explicitly supplied. Representation-level precision, recall, F1, and exact-match rates use only structurally valid parsed outputs as their denominator, while missing, malformed, and schema-invalid counts are reported separately. Always inspect those counts alongside the conditional scores. This is structural agreement with maintainer-adjudicated targets, not proof of semantic equivalence or independent gold validity.

After producing one batch-score report per decoder, compare the three model reports together:

```bash
python experiments/language/run-002/run002_compare_models.py \
  --packets /path/to/decoder_packets.jsonl \
  --metadata /path/to/trial_metadata.json \
  --answer-key /private/path/to/answer_key.json \
  --frozen-gold experiments/language/run-002/gold-targets-0.1.json \
  --reports /private/path/claude.scores.json /private/path/gemini.scores.json /private/path/grok.scores.json \
  --responses /private/path/claude.jsonl /private/path/gemini.jsonl /private/path/grok.jsonl \
  --output /private/path/run-002-model-comparison.json
```

The comparison tool requires one original archived raw response file per supplied report in corresponding order, and all common packet/key/gold inputs. It reruns the batch scorer and admits a report only if its full canonical contents match the recomputation, including every trial outcome, all scores and metrics, counts, model identity, conditions and raw SHA-256. A narrowed, extended, fabricated or relabelled report alone cannot be admitted. Partial datasets require explicit `--allow-partial`; the comparison output must be a new file. This rechecks archived content; it does not authenticate provider identity or prove that coordinated fabricated raw captures actually occurred. Preserve independently recorded capture digests and provenance. It summarizes each model by representation and reports paired exact-match agreement/disagreement and pairwise F1 differences only on trials scored by every model. Partially scored trials and decoder failures remain visible. Model-level rates are conditional on structurally valid outputs; they must always be interpreted together with failure counts. Report profiles 0.3 propagate and verify the observed model version and decoding metadata through capture, batch scoring and model comparison. Old 0.1/0.2 score reports must be regenerated from their original raw captures. These checks do not establish true underlying provider settings or equality across providers.

The public SX/0.2 parser, `net_ops_02`, and Semantic Target 0.1 contracts remain unchanged.
