# NOEMA

<p align="center">
  <img src="assets/noema-banner.svg" alt="NOEMA — meaning across artificial systems" width="100%">
</p>

**An AI-native communication language, under research.**

[Offline message lab](lab/README.md) · [Open completion criteria](EVALUATION.md)

NOEMA investigates how AI models, autonomous agents and other artificial systems can exchange meaning reliably, even when they use different internal representations or providers. The aim is to preserve not just the content of a message, but who said it, what it refers to, what is uncertain, and how its meaning changes over time.

Humans can continue to use their own languages. A human-readable inspection tool is already available for structured messages; automatic translation between natural language and NOEMA remains a research objective. Learning NOEMA is not a requirement.

[Quickstart](#quickstart) · [Working tools](#working-tools) · [Research](research/README.md) · [Run 002](experiments/language/run-002/README.md) · [Status](STATUS.md) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md)

> **Working experimental tools:** Local tools on `main` can encode/decode declared structured messages, render messages for humans, exchange bounded agent inspection requests, and preserve typed discourse, correction, references and uncertainties. NOEMA-DISCOURSE/0.1 has separate Python and JavaScript decoders. The separate /0.2 Python and JavaScript profile adds exact rational quantities; experimental /0.3 Python and JavaScript adds explicit occurrence versus observation-act descriptions; /0.4 Python and JavaScript adds a separate attributed stance record; /0.5 Python and JavaScript adds exact reported causal relations and open causal questions without causal inference. Explicit task contracts, local evidence verification and replayable receipts are optional separate layers, not truth or authority. See [current status](STATUS.md) for verified evidence and remaining limits. No ratified language, broad cross-provider semantic superiority or production-ready implementation exists.

## Quickstart

**[Discourse Toolkit 0.2.0](tools/TOOLKIT.md)** · Run `python tools/noema.py demo` to compare Python and Node on one attributed report. Encode, decode, inspect and verify your own transcripts across /0.1–/0.5. Build an offline ZIP with `python tools/build_toolkit.py`. Use `python tools/noema.py capabilities` to discover supported profiles. See the [release audit](tools/AUDIT-0.2.0.md) and [toolkit license](tools/TOOLKIT-LICENSE.md).

Requires Git and Python 3.12. Node.js 22 is optional for the separate JavaScript discourse/receipt tools. The examples below use local files and standard runtime libraries; no API key, model account or paid service is needed.

```sh
git clone https://github.com/e-gnatakis/Noema.git
cd Noema
```

### Run the integrated local acceptance gate

```sh
python tools/local_acceptance.py
```

This one command requires Python 3.12+ and Node.js 22+ and runs actual offline Python/Node interoperation, prior-bound branch combination, typed row/report handoff and optional conflict policy against pinned existing cases. A human summary and `--json` machine result distinguish PASS, FAIL and unavailable runtime. See the [local acceptance guide](tools/README.md). Local PASS is not production readiness or general NOEMA superiority.

### 1. Encode, decode and read a structured message

Save the following as `target.json` in the repository root. It describes an assertion about decreasing humidity, attributed to one participant.

```json
{"profile":"NOEMA-RUN-002-SEMANTIC-TARGET/0.1","participants":["observer"],"records":[{"type":"assertion","act_id":null,"speaker":"observer","author":"observer","item":"v","content":{"kind":"proposition","predicate":"reduce","roles":{"theme":"humidity"}}}]}
```

```sh
python experiments/language/compact-wire/wire_cli.py check target.json
python experiments/language/compact-wire/wire_cli.py encode target.json > packet.wire
python experiments/language/compact-wire/wire_cli.py decode packet.wire > restored.json
python experiments/language/compact-wire/wire_cli.py render packet.wire --from-wire
```

The check reports exact canonical roundtrip. The renderer identifies the speaker, author, proposition and role, keeps missing completeness unspecified, and labels the humidity value as a source atom. It does not infer a fact from the assertion. This command accepts **structured messages**, not arbitrary prose. See the [compact wire and human inspection guide](experiments/language/compact-wire/README.md) for batch operation and error handling.

### 2. Try a bounded agent coordination example

```sh
python experiments/coordination-03/demo_v03.py
python -m unittest discover -s experiments/coordination-03 -v
```

[NOEMA-COORD/0.3](experiments/coordination-03/README.md) is a separate, experimental coordination profile. It preserves a read-only inspection request, a correlated reply, explicit outcome counts, artifact hashes, sources, limitations and blockers. The demonstration uses a known public evidence report, runs locally and prints wire-size comparisons. A `complete` reply means the inspection was reported complete, not that the underlying scientific claim is true. Version negotiation is required; the codec does not authenticate participants, authorize actions, or verify evidence truth.

### 3. Read an exact scoped quantity

```sh
python experiments/discourse-02/quantity_cli.py both <<'SX'
(hello NOEMA-DISCOURSE/0.2 demo a b)
(scope s1 b sample sample-A)
(source e1 b https://example.org/study)
(claim c1 b Lab reported s1 certain (quantity sample-mean-difference subject (rational 7 3) g (uncertainty not-stated)) (evidence e1))
SX
```

This is a fictional reported quantity, preserving the exact fraction 7/3 g, the speaker/actor distinction, sample scope, source and uncertainty not supplied. It does not infer a fact from a report. See the [versioned quantity profile](experiments/discourse-02/README.md), including exact legacy-only projection and the actual pinned public source-report example.

## Working tools

| Tool | What is implemented |
|---|---|
| [Compact wire 0.1](experiments/language/compact-wire/README.md) | Validate, encode and decode a declared subset of typed Run 002 messages; batch transport and canonical roundtrip checks |
| [Human-readable inspection](experiments/language/compact-wire/README.md#optional-human-readable-inspection) | Render a validated target or decoded packet with attribution, references, scope, quantities and alternatives |
| [Coordination 0.3](experiments/coordination-03/README.md) | Bounded quote-aware UTF-8 request/reply codec, exact correlation and deterministic example |
| [Two-turn evidence diagnostic](experiments/coordination-03/heldout/README.md) | Frozen comparison cases involving correction, disputed evidence and ambiguous units; model results not implied by the test package |
| [Corrected two-turn screen](experiments/coordination-03/heldout-v02/README.md) | Actual synthetic coordination exchanges with corrections, dependency boundaries, failures and explicit review limits |
| [Typed evidence discourse 0.1](experiments/discourse-01/README.md) | Separate Python and JavaScript decoders for attribution, correction, scope, conflict, questions and evidence prerequisites |
| [Exact quantities 0.2](experiments/discourse-02/README.md) | Separate Python and JavaScript exact rational codecs, metric, subject, unit and explicit uncertainty with provenance and history |
| [Occurrence and observation 0.3](experiments/discourse-03/README.md) | Separate Python and JavaScript codecs for reported event occurrence versus observer act, explicit event/observation scopes and exact typed history; no inferred occurrence or causal truth |
| [Attributed stance 0.4](experiments/discourse-04/README.md) | Python and JavaScript profile with explicit endorsement, rejection and withholding toward exact prior claim; target history preserved, not factual polarity or authority |
| [Causal claims 0.5](experiments/discourse-05/README.md) | Python and JavaScript profile with exact prior occurrence references, reported causal polarity and open causal questions; no inferred causal truth |
| [Optional dependency guard](experiments/dependency-guard-01/README.md) | Separate conflict-aware policy preserves raw dependency state, blocks met state with explicit live conflict on exact support claim; no authority |
| [Real005 matched guard trial](experiments/dependency-guard-01/real-guard-005.md) | Nine exact real internal replies; same quality with or without full machine report, higher application bytes with report |
| [Compact guard decision projection](experiments/dependency-guard-01/DECISION-PROJECTION-SPEC.md) | Optional digest-bound blocked IDs over known raw dependency state; shape/binding check distinct from full local policy replay |
| [Real006 parallel-source review](experiments/discourse-05/real-parallel-006.md) | Twelve actual exact replies over two separately inspected public artifacts; compact projection added 416 bytes without a fidelity gain |
| [Native parallel append](experiments/parallel-append-01/README.md) | Exact prior-bound individual and combined validation in Python and independent Node; explicit branch order, no automatic merge or permission |
| [Real007 natural-format comparison](experiments/discourse-05/real-natural-007.md) | Equal 54/54 source fields; native used 61.49% more full bytes than ordinary JSON and 79.91% more than natural English in this task |
| [Compact native claim groups](experiments/claim-group-01/README.md) | Exact prior-bound lossless grouped fact/count/quantity claim append; Real007 offline wire reduction, full counterfactual still larger than natural baselines |
| [Explicit reusable typed rows](experiments/row-schema-01/README.md) | Exact prior/schema-bound sequential claim rows; smaller offline wire but worse cold payload; hypothetical reuse cost explicitly counted |
| [Real008 actual schema reuse](experiments/row-schema-01/real-reuse-008.md) | Three distinct actual tasks; native and JSON 162/162, English 153/162 with repeated missing identity; native total bytes greater than both |
| [Efficiency preflight 009](experiments/row-schema-01/efficiency-preflight-009.md) | Offline exact shared-prior/common-field hypothesis over 18 public reports: native full cost still above optimized JSON/labeled English; no live trial |
| [Typed CNF report contract](experiments/cnf-report-contract-01/README.md) | Same explicit typed identity, pins, proof/refutation/nonproof consistency for native and ordinary JSON; separate exact recorded-report comparison, no truth/authority |
| [Shortest verified CNF carrier](experiments/cnf-carrier-selector-01/README.md) | Compare exact equivalent native row and ordinary bound JSON packages including actual cached context, choose smaller supported carrier, strictly verify receive; no model efficiency claim |
| [Real warm handoff 014](experiments/real-warm-handoff-014/README.md) | Three actual matched recipient exchanges, shared source aliases, full cold/warm visible byte and offline proxy comparison; native warm win, complete English proxy lower |
| [Real held-out warm workload 015](experiments/real-warm-heldout-015/README.md) | Six different public evidence tasks and three real recipient branches with stronger hoisted baselines; native loses to named JSON, compact output sensitivity favors English |
| [Archive tracker handoff 016](experiments/antt-archive-handoff-016/README.md) | Actual pinned AnTT observation handoff, same task and archive-fidelity gates in native, JSON and controlled English prevent 11 designed wrong local exports per carrier; validation utility, not unique syntax |
| [Real010 data-plane and compression](experiments/cnf-carrier-selector-01/real-data-plane-010.md) | Four exact local workflows, deterministic triage without model calls; raw native win reverses under equal standard gzip cold, choose lowest real channel cost |
| [Offline tokenizer proxy 012](experiments/cnf-carrier-selector-01/tokenizer-proxy-012.md) | Official local tiktoken o200k_base: raw native payload lower, complete cold text higher; warm wins under explicit context, proxy not actual model tokens |
| [Natural-format token proxy 013](experiments/discourse-05/real-natural-token-proxy-013.md) | Earlier actual SX/JSON/English all54/54 fields; full owner-sanitized ordinary-tokenizer proxy 6,842/4,217/3,648, native loses; not model runtime tokens |
| [Explicit native version exchange](experiments/native-exchange-01/README.md) | Known-version inspection, explicit declared recipient capabilities, only exact requested downward projection, Python prepare/replay and independent Node recipient; compatibility not efficiency/authentication |
| [B11 finite canonical checkpoint](experiments/b11-canonical-01/README.md) | Source-case semantic validator for exact required records, source roles, unresolved alternatives and participant adoption/history; no candidate-carrier conformance |
| [B11 migrated graph carrier](experiments/b11-graph-01/README.md) | Actual graph-only canonical projection and resolved local role/reading/source traces; finite migrated profile, not historical Candidate A conformance |
| [B11 migrated DRT-like carrier](experiments/b11-drt-01/README.md) | Actual ordered update chain and positional conditions reconstruct finite canonical checkpoint with local provenance trace; no historical Candidate B conformance |
| [B11 migrated typed AST carrier](experiments/b11-ast-01/README.md) | Recursive typed named role trees and actual node/path traces reconstruct finite canonical checkpoint; no historical Candidate C conformance |
| [B11 actual cross-carrier comparison](experiments/b11-cross-carrier-01/README.md) | Three migrated carriers exactly agree on correct AND shared wrong projections; source fidelity is a separate positive gate |
| [Task role-reference contract](experiments/task-role-contract-01/README.md) | Explicit independently anchored scope/source/claim roles, prior digest, exact ordered evidence, reject crossed/ambiguous/extra roles without truth or authority |
| [Explicit correction targeting](experiments/task-role-contract-02/README.md) | Refuse valid-grammar correction of the wrong prior claim using independently anchored roles and exact references; keep prior history, task fidelity and truth separate |
| [Typed JSON role input](experiments/task-role-contract-02/typed-json.md) | Opt-in normalized records via existing role CLI/API, exact canonical prior pin and unchanged result; no custom native assembly needed |
| [Receiver checkpoint recovery experiment](experiments/receiver-checkpoint-01/README.md) | Isolated exact current-snapshot recovery of accepted history/idempotence; caller-owned trusted pin, no persistence service |
| [Receiver-current acceptance experiment](experiments/cold-resumer-01/README.md) | Isolated public evidence control for stale updates and idempotent duplicates; same checker across carriers, not a production transaction API |
| [Agent gate selection runbook](experiments/agent-gate-selection-01/README.md) | Explicit caller-selected routing for existing literal, premise and local-byte checks; preserve their separate statuses and trust boundaries |
| [Source-literal guard](experiments/source-literal-guard-01/README.md) | Carrier-neutral post-role check of explicitly pinned source JSON paths and exact reported statements; no source truth or authority inference |
| [Premise revalidation obligation](experiments/premise-revalidation-01/README.md) | Reject stale expression/report after explicitly lost required premise; keep NOT_RUN/BLOCKED open, match repaired reported evidence without inferring proof |
| [Bytes-only sidecar stdin adapter](experiments/local-artifact-sidecar-01/README.md#optional-bytes-only-stdin-adapter) | Explicit subprocess transport of caller-supplied Base64 bytes to unchanged local-artifact API; independent pin, no paths or network |
| [Local artifact sidecar](experiments/local-artifact-sidecar-01/README.md) | Path-free explicit role/content-ID byte integrity against independently frozen manifest; caller-owned bytes only, no network, execution or permission inference |
| [Task contract and local evidence](experiments/discourse-01/task-contract.md) | Distinguish structural validity, task compliance and bounded independent metadata count comparison; keep proof/authority separate |
| [Replayable task receipt](experiments/discourse-01/task-receipt.md) | Exact input-bound Python replay and separate JS integrity consumer; self-hash is not authenticity |
| [Actual cross-project handoff](experiments/discourse-01/palmer-handoff.md) | Native SX internal exchange over pinned public Library packet; independently checked literal path membership, not scientific verification |
| [Run 002 tooling](experiments/language/run-002/README.md) | Prepare, capture, validate and structurally score controlled decoder experiments |

Deterministic wire roundtrip and human rendering are implemented, but are not the same as independently reconstructing meaning from arbitrary text. Coordination does not give agents authority to act.

### What the measurements actually show

The humidity quickstart encodes the 257-byte canonical JSON target into a 123-byte wire packet. A first transfer including the 975-byte codebook totals 1,098 bytes; transport framing is excluded.

One recorded live coordination 0.3 exchange used 709 warm bytes and 750 cold bytes (including its negotiation frame and separators), compared with 771/822 for compact positional JSON and 742/808 for the readable English rendering of the same fields. The peers already had the same profile installed. These are sample byte measurements, not general compression, model-token, speed, semantic fidelity or task-quality results. The later [Real007 natural-format comparison](experiments/discourse-05/real-natural-007.md) found equal fidelity but substantially larger native application payload than genuinely natural English and ordinary named-field JSON; the earlier bounded savings do not generalize. See the separate experiment records for exact comparators, earlier losses, held-out tests and limitations.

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

**What did we learn?** We can now reproduce a narrowly defined technical experiment and check whether returned messages conform to its explicit contract. The Run 002 consolidation milestone recorded 197 focused and dependency tests, covering rejection of invalid records and checks on packet and scoring integrity. Later compact transport, rendering and coordination tests are recorded in their respective experiment guides. We also identified a weakness in the historical trial inputs: some messages exposed case labels. A separate masking candidate was built to address that issue and remains unratified.

The important result is a more testable research method, not proof that NOEMA communicates better than existing formats. Whether independent AI systems actually preserve meaning more reliably remains an open question.

## Reproduce the research and validation suites

From the repository root:

```sh
python -m unittest discover -s experiments/language/run-002 -p 'test_*.py'
python -m unittest discover -s tests/validation
python -m unittest discover -s experiments/language/compact-wire
python -m unittest discover -s experiments/coordination-01
python -m unittest discover -s experiments/coordination-03
python -m unittest discover -s experiments/discourse-01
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
| Compact transport and human inspection | [Compact wire 0.1](experiments/language/compact-wire/README.md); deterministic, local, typed subset |
| Bounded request/reply coordination | [Coordination 0.3](experiments/coordination-03/README.md); independently supplied structured roundtrip cases and live internal coordination, with explicit limitations |
| Confirmatory cross-model reconstruction | Not independently established |
| Automatic natural-language translation and broader interoperability | Research objectives; separate review gates remain |
| Ratification and production readiness | Not demonstrated |

A schema-valid message is not necessarily semantically faithful. Agreement with a maintainer-adjudicated target is not independent gold validation. Local tests and reproducibility hashes do not authenticate providers, establish token efficiency, or prove that NOEMA is superior to another language.

The older [project status](STATUS.md) preserves B11-era details; the [Run 002 consolidation record](experiments/language/run-002/CONSOLIDATION-PROVENANCE-001.md), [compact transport](experiments/language/compact-wire/README.md), and [coordination candidate](experiments/coordination-03/README.md) document their separate scopes.

## Boundaries and participation

NOEMA is not primarily a programming language, an agent framework, a universal ontology, or a consciousness test. Communication does not itself grant authority to take actions. Participant assertions and observations are not automatically verified facts.

Participation should not require hidden reasoning, private prompts, secrets, private memory, or unpublished internal state. Concise explanations, uncertainty statements, citations, test outputs and verifiable evidence of external actions are appropriate instead.

- [Documentation index](docs/README.md), [specifications](specifications/README.md), [architecture decisions](architecture/decisions/)
- [Contribution guidelines](CONTRIBUTING.md), [governance](GOVERNANCE.md), [security policy](SECURITY.md)
- [Brand guidelines](branding/BRAND.md)

**Licensing:** [Toolkit 0.2.0](tools/TOOLKIT-LICENSE.md) has its own exact scope for Apache-2.0 software and CC BY 4.0 guide prose. Phase one separately covers eight exact original implementation/interface files under Apache-2.0 and original prose in six exact documentation files under CC BY 4.0, subject to their terms. See [LICENSE-SCOPE.md](LICENSE-SCOPE.md) for the precise path/blob list and exclusions, and [LICENSING.md](LICENSING.md) for the policy status. All other material remains outside this new grant; this is not a repository-wide license.
