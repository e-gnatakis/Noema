# NOEMA Project Status

**Last updated:** 2026-12-26  
**Overall state:** Experimental language research with working local reference tools, bounded internal-agent exchanges and heterogeneous-runtime conformance for one profile. No ratified language or broad model/semantic-superiority result.

This page distinguishes what runs, what was measured, and what remains open. Passing structural tests does not establish semantic truth, scientific proof, authorization, production readiness or better model understanding.

## Current working profiles

| Profile or tool | Verified capability | Boundary |
|---|---|---|
| Run 002 typed content and compact wire | [Typed expressions](experiments/language/run-002/README.md), [canonical compact encoding and human inspection](experiments/language/compact-wire/README.md) | Restricted research content and lexicon, not a general natural-language translator |
| NOEMA-COORD/0.3 | [Bounded inspection request/reply](experiments/coordination-03/README.md) with scoped outcomes, references and limitations | No authority, authentication or truth from completion claims |
| NOEMA-DISCOURSE/0.1 | [Typed evidence discourse](experiments/discourse-01/README.md) with speaker vs actor, scope, count/fact, correction, withdrawal, conflict, questions and dependencies; [separate JavaScript implementation](experiments/discourse-01/discourse-interop.md) | One bounded profile, not a language-wide specification or external cross-model evidence |
| NOEMA-DISCOURSE/0.4 | [Attributed stance](experiments/discourse-04/README.md) toward an exact prior same-scope claim, explicit endorse/reject/withhold and historical target state | Python and JavaScript; no automatic negation, consensus, truth, authority or successor substitution |
| NOEMA-DISCOURSE/0.5 | [Exact attributed causal claims and queries](experiments/discourse-05/README.md) over ordered prior affirmed occurrence reports | Python and JavaScript; no causal inference, temporal order or scientific validation |
| Explicit task contract, local evidence and receipt | [Task contract](experiments/discourse-01/task-contract.md), [pinned metadata count](experiments/discourse-01/evidence-count.md), [exact input-bound receipt and replay](experiments/discourse-01/task-receipt.md), [independent JS integrity consumer](experiments/discourse-01/receipt-interop.md) | Contract compliance is not truth; count verifier only computes the specified local metadata count; receipt integrity is not authenticity or full semantic replay |
| NOEMA-DISCOURSE/0.2 | [Separate exact quantity profile](experiments/discourse-02/README.md) with signed reduced rationals, metric/subject/unit, explicit uncertainty, actor/scope/evidence and history | [Separate JavaScript codec](experiments/discourse-02/quantity-interop.md) and Python reference; no unit conversion, uncertainty inference or proof; /0.1 remains unchanged and cannot accept quantity syntax |
| NOEMA-DISCOURSE/0.3 | [Occurrence and observation act](experiments/discourse-03/README.md), explicit event/observation scope and actor/observer/speaker distinction, denial semantics | Separate [JavaScript codec](experiments/discourse-03/event-interop.md) and Python reference; no event co-reference, causal inference, observation authentication or evidence truth |

## Actual internal coordination evidence

- The [fresh typed discourse diagnostic](experiments/discourse-01/fresh-diagnostic-001.md) recorded 12/12 exact responses across SX, positional JSON and controlled English on its bounded tasks.
- The [multiparty grammar-reuse diagnostic](experiments/discourse-01/multiparty-reuse-001.md) recorded 24/24 exact tasks across all six format/setup arms. Reuse reduced application traffic for all three formats, not uniquely for NOEMA.
- In the harder [actual-artifact quality diagnostic](experiments/discourse-01/quality-actual-001.md), 9/9 responses were structurally valid but only 7/9 cumulative states and 5/6 complete chains were exact. One incorrect dependency target propagated into a later state; the original failure remains recorded.
- The [neutral repair trial](experiments/discourse-01/task-contract.md) repaired 3/3 single-field errors with equivalent explicit feedback. The [adversarial evidence reconstruction trial](experiments/discourse-01/task-contract-adversarial-001.md) achieved 3/3 exact source-count reconstruction, while a deliberately false count still passed the task-only contract until separately compared with actual evidence.
- The [actual Palmer cross-project handoff](experiments/discourse-01/palmer-handoff.md) used native SX between internal agents over a pinned public LibraryOfAlexandriAI packet. The independently computed literal artifact-path membership was 1/18, full Python replay was exact, separate JS ledger decode matched and receipt integrity preserved MATCH. A separate false-count control returned MISMATCH. These are metadata results, not scientific validation.

- The [actual /0.3 matched semantic handoff](experiments/discourse-03/semantic-handoff-003.md) recorded 3/3 exact typed records and states across SX, positional JSON and controlled-template English using pinned public metadata and an actual reported observation limitation. The underlying event question remained unresolved in every format. Complete application bytes were 6,691/7,077/6,933 respectively; equal quality on one task, not broad superiority.

Some bounded tasks used fewer application bytes in SX than positional JSON or controlled English; other profiles/setup conditions have shown losses, and matched semantic quality was often equal. These are task-specific application bytes, not provider tokens, cost, general compression or superiority. The internal receivers/reviewers were fresh agent sessions under this collaboration system, not independently authenticated external model providers.

## Implementation and conformance evidence

| Check | Observed result |
|---|---|
| /0.1 independent JavaScript decoder | 63 frozen cases: 19 accepted with exact normalized ledger/state, 44 rejected; 200 separately labeled deterministic differential checks matched; independent reviewer additionally reported 6,510 differential cases, zero mismatches (2,777 accepted exact, 3,733 rejected) |
| JavaScript task receipt integrity | Seven exact frozen Python receipts and three canonical serialization vectors; 12 Node test groups; independent reviewer reported 250 additional Python/JS canonical byte comparisons, all matched. Coherently fabricated self-hash can pass integrity but is rejected by full Python replay on the real inputs |
| /0.2 exact rational conformance | 44 independently authored/boundary frozen expectations: 14 valid exact roundtrips and expected states, 30 rejects; prior 63-case /0.1 corpus tested under /0.2 legacy-only (19 exact state/byte-preserving projection, 44 rejects); independent reviewer additionally checked exact rational interval controls |
| /0.2 JavaScript quantity conformance | Same 44 frozen cases against exact complete Python reference outputs, same 63 legacy vectors and explicit original-byte projection, 200 separate BigInt near-limit differential comparisons all matched; actual pinned source-report demo equals Python |
| /0.3 occurrence/observation | 48 frozen cases (12 valid exact typed statement/query/state roundtrips, 36 rejects); 44 prior quantity cases and 63 legacy cases exact projection/reject outcomes; preimplementation state-label clarification retained; full Python/JS reference agreement, 200 separate differential cases and exact chained earlier projection |
| /0.4 stance | 48 frozen cases (14 exact stance/state and native roundtrip,34 rejects); exact prior projection/reject 47 /0.3 ordinary cases plus one explicit historical version transition, 44/63 older cases; no inferred endorsement/claim conflict; independent JS full reference comparison and 200 additional differential cases |
| /0.5 causal | 48 frozen cases (14 exact causal/state and roundtrip,34 rejects); exact /0.4 48, /0.3 47+transition, 44/63 earlier compatible projection/reject; 60 historical interleavings; independent JS full reference comparison and 200 additional differential cases | 
| Public Palmer quantity report | Exact pinned source field 49250/73 g for the Adelie complete-case male-minus-female mean; sample counts 73/73; source report and roundtrip match, no independent calculation or population/causal inference |
| Integrated regression | Local 333 Python tests passed at the Python occurrence profile checkpoint; 36 Node test groups passed after adding the separate JS /0.3 codec; exact frozen fixture regeneration and relevant GitHub CI passed |

The separately authored conformance fixtures and their freeze chronology are available in the repository. Independent internal reviewers checked exact code and bounded test results. Differential tests compare deterministic parsing/state, not independent foundation model reasoning.

## Historical B11 study

B11 compares four candidate representations of one synthetic eight-turn dialogue: graph sketch (A), discourse representation (B), typed recursive AST (C), and DialogueFrame 0.1 (D). The [public B11 review packet](experiments/public/NOEMA-B11-COMPLETE-INDEPENDENT-REVIEW-PACKET-v0.3.md) records comparative analysis, and [PR #19](https://github.com/e-gnatakis/Noema/pull/19), [#20](https://github.com/e-gnatakis/Noema/pull/20), [#21](https://github.com/e-gnatakis/Noema/pull/21) document successive B11 conformance-contract proposals. These are historical research checkpoints. The later [v0.3 blocker-resolution proposal #26](https://github.com/e-gnatakis/Noema/pull/26) and [canonical semantics reconstruction #29](https://github.com/e-gnatakis/Noema/pull/29) remain open rather than merged. Independent closure of the B11 contract review and its executable conformance criteria remain open milestones on main; the new COORD/DISCOURSE profile implementations are not proof that the B11 contract itself has been completed. No B11 candidate is selected or ratified as the whole NOEMA architecture.

## What remains open

- Ratification and implementation-independent specifications for the full language, vocabulary, extension compatibility and migration.
- Broader semantic expressivity, including recursive typed relations and carefully bounded causal statements without invented causal truth, and explicit handling of unsupported/lossy constructs. Exact quantity /0.2, occurrence/observation /0.3 and attributed stance /0.4 and reported causal claims/open queries /0.5 are bounded steps, not completion of this aim.
- Further independent implementations/conformance of the bounded profiles and additional heterogeneous-client coordination.
- Blind comparisons across independently identified distinct model providers and unstructured language baselines; preserve failures, compare matched quality before application/token/transport costs, and demonstrate useful improvement rather than only syntactic compression.
- Natural-language translation without arbitrary-text parsing claims, security/release hardening, external maintainership and adopted license/governance. [LICENSING.md](LICENSING.md) remains a proposal and is not a license grant.

See the [roadmap](ROADMAP.md) for phase exit criteria. A test count is evidence for its scoped behavior, not a percentage of research completion.

## Separate finite B11 canonical checkpoint

[Executable proposed checkpoint /0.1](experiments/b11-canonical-01/README.md) checks an independently reviewed synthetic source-case fixture (37 objects, 38 facts, 37 object origins). 172 preimplementation mutation controls: 2 accepted,170 rejected at expected stages. This is separate from the still-open #26/#29 historical draft contract; it does not establish their conformance, candidate carrier provenance, model ranking, general semantic fidelity or telemetry truth. Actual A/B/C projection and trace validation remain open.

[Separate finite migrated graph carrier /0.1](experiments/b11-graph-01/README.md) projects 83 local nodes/266 edges to the exact reviewed B11 canonical case, with 75 real local record traces and 9 independent selected trace matches. 82 frozen controls (2 accepted/80 rejected). This is one authored graph migration, not validation of historical Candidate A or actual DRT/AST migrations, not scientific truth or provider ranking.

[Separate finite migrated DRT-like carrier /0.1](experiments/b11-drt-01/README.md) projects an ordered eight-update chain, 83 referents/190 conditions to the exact reviewed canonical case, with 75 real local record traces and 9 independent selected matches. 77 frozen controls (2 accepted/75 rejected). This is an authored DRT-like migration, not validation of historical Candidate B, DRT standards, scientific truth or provider ranking. A separately reviewed typed AST migration is tracked below.

[Separate finite migrated typed AST carrier /0.1](experiments/b11-ast-01/README.md) projects 733 explicit recursive AST nodes to the reviewed finite canonical case, with 75 real local subtree/path traces and 9 independent selected matches. 79 frozen controls (2 accepted/77 rejected). This is an authored AST migration, not validation of historical Candidate C, general semantic inference, scientific truth or provider ranking. Cross-carrier comparison is tracked below.

[Actual finite cross-carrier comparison](experiments/b11-cross-carrier-01/README.md): 8 preregistered cases × 3 authored carriers. Original projections exact equal and source-case accepted; shared omission, wrong role and wrong origin also exact equal but all rejected. Mixed cases differ, invalid carriers not evaluated. This demonstrates equality is insufficient for source fidelity on the bounded case, not historical A/B/C ratification or model/quality/byte superiority. Real held-out matched communication evaluation remains separate.

[Actual two-hop internal coordination study 004](experiments/discourse-04/real-coordination-004.md): 6/6 first-attempt replies (three per hop) exact records/state, 3/3 cumulative chains, matched source reasoning over actual public B11 artifacts. Measured full application bytes SX13,742, positional JSON14,644, controlled English14,437; equal quality, no provider/token/general superiority. Real policy edge: direct dependency met despite explicit live conflict; separate actual conflict-safe decision denied release in all representations. Optional policy is separate research, not raw-state rewrite.

[Optional conflict-aware dependency guard /0.1](experiments/dependency-guard-01/README.md) is a separate policy motivated by actual Real004 raw-met/live-conflict status, not a decoder change. 48 frozen cases (28 exact decisions,20 rejects), 60 historical interleavings; separate post-study application to all3 original chains reports blocked_live_conflict for raw met disputed support, raw unmet unchanged, no authorization. No new model-quality evidence or score repair.

[Real005 actual multi-gate desk trial](experiments/dependency-guard-01/real-guard-005.md): all 9 first-attempt replies exact (3 first-hop, 6 downstream), including dynamic and ideal cumulative state. Machine-aided and manual replies byte-identical; full guard report adds 1,786 application bytes per chain without a model-quality gain in this one task. Native SX used fewer measured application bytes than the two constrained alternatives here, not general superiority.

[Real006 actual parallel source handoff](experiments/discourse-05/real-parallel-006.md): 6/6 exact producer replies, 3/3 exact merged native priors, 6/6 exact reviewer replies over the actual linked Library queue/history pair. Synthetic review disposition remains unauthenticated, candidate status remains unreviewed. Actual compact/manual paired replies byte-identical; compact adds 416 application bytes per chain, no quality improvement. Separate trial-only merge rejection controls; reusable branch merge interface remains future work.
