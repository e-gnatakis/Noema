# Finite B11 canonical checkpoint: discrepancy and proposed resolution register

Status: preimplementation engineering proposal. Historical PR #26 and #29 are
unmerged research drafts; this work neither ratifies nor replaces them. It
creates a separate source-case canonical checkpoint subject to independent
review. Candidate A/B/C carrier adapters and any ranking remain separate.

## Immutable inputs

- Working draft and schema: [PR #29 exact head 3af0c188497190302f3ef152659af929a63970a4](https://github.com/e-gnatakis/Noema/tree/3af0c188497190302f3ef152659af929a63970a4/experiments/validation), stacked on unmerged #26 head `0a4760bdbf439665edaf9143af3563a381bbc767`.
- [Exact draft contract](https://github.com/e-gnatakis/Noema/blob/3af0c188497190302f3ef152659af929a63970a4/experiments/validation/B11-SEMANTIC-CONFORMANCE-CONTRACT-v0.3.2-WORKING-DRAFT.md), blob `d52e793870fdd33dda1ad9dad89bd94ca6be4c4f`, SHA256 `000f0b8d5b987bf17c0bb84534aacb3ba4c0916d4be4df968775b00e13ea1e0d`.
- [Exact projected fact schema](https://github.com/e-gnatakis/Noema/blob/3af0c188497190302f3ef152659af929a63970a4/experiments/validation/schemas/b11-projected-fact-set-v0.1.schema.json), blob `46f50ca318e9d51a653762a11a72da83acb5d38f`, SHA256 `e8d75da32793adbb8c7f96d94a7f179e55aeb1326831de55f8993f3c2dc8ecf4`.
- [Exact B11 public packet](https://github.com/e-gnatakis/Noema/blob/3af0c188497190302f3ef152659af929a63970a4/experiments/public/NOEMA-B11-COMPLETE-INDEPENDENT-REVIEW-PACKET-v0.3.md), blob `44f8349abe392c6791a7e4bc2b4506633a7f86c8`, SHA256 `9f81581d785816c6eafa6a65f786e05a4632aabe69a594868312e979d314d783`. Parts II–IV are the synthetic source dialogue and both historical annotations. Part I explicitly preserves four unresolved alternatives and defines the evidence boundary (no telemetry).

The original packet and draft artefacts remain unchanged.

## Observed draft schema behaviour

The Draft 2020-12 schema itself compiles under local jsonschema. Reproducible
[probe script](probe_historical_schema.py) checks exactly the pinned bytes;
[observed results](historical-schema-probes.json) contain nine direct inputs.

| Probe | Observed legacy schema result |
|---|---|
| Empty objects and facts, with ghost provenance | Accept |
| Observation as exact three-field $defs and §5.3 shape | Reject |
| Observation as five-field root-inline shape (asserted_by,source_turn) | Accept |
| T7 without source_turn (inline shape) | Accept |
| T7 with source_turn (the $defs shape) | Reject |
| T7 wrong target pairing | Accept |
| T7 duplicate reading identity with different fields | Accept |
| T7 wrong owner and wrong source turn | Accept |
| Duplicate Observation ID | Accept |

All nine are schema diagnostics, not attacks or completed semantic validator
tests. The draft itself assigns identity/reference/completeness checks to a
later semantic validator, so schema acceptance alone was never semantic
success. The conflicting inline and defined shapes are a specification defect:
the root includes duplicated object definitions that differ from $defs for
Observation and all four alternative set kinds. One unique definition per
object kind is needed.

## Resolution register

Each proposed choice below must be reviewed before code. The finite
checkpoint's explicit grammar and expected source-case facts will be separate
from the older draft and will not silently change its authority.

| ID | Evidence and conflict/gap | Proposed finite decision |
|---|---|---|
| D01 | §3.4 uses recorded_in(O2,staging_run_2); §2 declares RUN2, §5.1 and schema require RUN2. §5.4 also says scoped_to. | Canonical predicate recorded_in, value RUN2. staging_run_2 is exact TestRun.name descriptive literal only. Candidate scoped_to may map only by an explicit adapter rule. |
| D02 | Root inline Observation requires asserted_by/source_turn, while $defs and §5.3 have exactly id/type/run_ref. | Use the three-field Observation. C's assertion belongs to asserts(C,P2,t3); never infer actual observation by C. Explicit P2 metric as D05. |
| D03 | Root inline alternatives forbid source_turn; $defs and §5.3 require it for T7/D7/S3/CR8. | Exact source_turn required on all four sets, with explicit set owner/readings/selection. One schema definition per kind, no inline copies. |
| D04 | §3.5 writes open_causal_question(Q1) but schema and B arity require status. | Canonical arguments question=Q1,status=open; relation uncertainty is not nonrelation. Q1's cause is a declared literal policy description, not a dereferenced object or inferred policy-occurrence claim. Rename Q1 field cause_literal in this checkpoint. |
| D05 | §3.4/§5.3 P2 has observation_ref only, O2 run_ref only; neither encodes failed-handshakes metric despite t3 explicit reference to t1 reduction. | Add P2 arguments.metric=failed_handshakes, grounded exact source referent; keep recorded_reduction predicate and distinct O2. Do not invent a numeric reduction, direct sensor observation or cause. |
| D06 | t2 and t5 both contain B's explicit not-checked self-report; §3.3 required list names t5 only but schema permits both. | Require two separate source-grounded facts with source turns t2/t5. Non-endorsement of claim_1 is explicitly clarified at t5, not a factual denial nor automatically implied by the t2 self-report. |
| D07 | P1 assertion at t1 appears in source and coverage matrix, but §3.4 names only P2 assertion. | Require asserts(A,P1,t1) and asserts(C,P2,t3) separately; proposal/current-use acceptance not endorsement of causality. |
| D08 | §3.8 and source annotations require Turn-8 report without endorsement; older ReportEvent schema allows only report:1 and requires attributed source A. | Add separate typed CurrentReportEvent B11:report:2 (reporter B, exact CR8 content, turn t8), with no source attribution field. Require reports_current fact; no inferred author A/C. Both t8 non-endorsement and reference/exclusion retained. |
| D09 | SourceAnnotation IDs are reserved by §2.1 and used as sourceOrigin refs but not admitted by canonical object schema. | Two closed SourceAnnotation records explicitly carry the declared IDs with public packet sections; source references must resolve to one. No private author telemetry. |
| D10 | Schema enums/uniqueItems alone do not ensure one reading ID, correct label/target, exact pair or correct CR8 reference bundle. | Four exact object-owned alternative sets, exactly two stable readings each, no child selection, parent unresolved/null. Exact set/reading/owner/source mapping and both CR8 bundles; no selection inferred from ordering. |
| D11 | Canonical fact equality includes identity and role/source but fact_id syntax does not pin IDs. Root allows duplicate/absent objects/facts and ghost provenance; draft says carrier maps require actual carrier objects. | Freeze fixed case-local fact IDs, exact positive object/fact/source sets and global identities (including nested reading IDs). Distinguish structural validation, positive completeness, role/source equality, and candidate provenance; no adapter carrier IDs claimed by checkpoint. Canonical source origins use declared turn/annotation refs; carrier trace is separately required at adapter stage. |
| D12 | §5.1 says separate P2 assertion node, §5.4 permits attribute. Proposal vs adoption and t7 history must remain distinct. | Canonical assertion is explicit irrespective of carrier. CorrectionEvent at t3, explicit CurrentUseUpdate at t4 plus adopted_at and adopts_correction, separate retained_in_history at t7. Derive current use by explicit adopted update only. No proposal-as-update or participant role conflation. |
| D13 | T7 pending_on E2 points to incomplete export; source says pending complete export. | Keep E2 as record of incomplete export and condition kind pending_on; explicitly interpret as pending completion of that export (not present complete evidence). |
| D14 | §7 says 18 minimum families and references nonexistent §14. | Generate actual inventory and observed counts from frozen test cases. Do not infer completion of unimplemented candidate-specific families. |
| D15 | Canonical arrays described exact; sorting not semantic order; reading order must not select. CR8 includes exact sets of objects despite field named included_fact_refs. | In this checkpoint objects/facts/source-origin collections unordered by identity; nested readings and included references sets (no duplicates, order not semantics). Normalize deterministically by stable ID; source sequence still numeric. Keep historical CR8 field name and explicitly specify these are object refs. |
| D16 | Independent source reviewer before author freeze identified t3 explicitly records the reduction *only* in Run 2 and not across staging; recorded_in alone expresses inclusion, not that assertion scope. | Add explicit reported_recording_scope_limited_to(proposition=P2,observation=O2,run=RUN2) at t3 as a participant-reported recording scope distinction. It does not assert no reduction in other runs, no recordings elsewhere independently known, or resolve the checked/not-established alternatives. |

D05, D07/D08 and D16 are explicit additive proposals, not silent modifications of
v0.3.2. An alternative is to retain the literal historic schema's narrower
scope and state that metric, t2 and t8 report are not evaluated. We recommend
the additive checkpoint because the public source explicitly includes them;
do not claim historic A/B/C conformance. The earlier conditional proposition
is not a new factual policy occurrence claim: /0.5's requirement for two
affirmed occurrence anchors cannot express this source Q1 without inventing
an anchor. The finite B11 canonical checkpoint instead preserves the policy
literal and exact question as written.

The other-run alternatives are only interpretations of what t3 wording
establishes, not facts about outcomes. Both annotations identify two
possibilities; one may imply other runs checked with no recorded reduction,
or the only available recording is Run 2. The finite representation carries
the checked-versus-not-established reading labels; it never asserts results.
The t8 reference bundles are grounded in the two historical annotations
and the public packet's unresolved plural alternatives.

## Scope of following implementation

First, independently review the proposed finite authority and author exact
expected source-case objects, facts and origins before implementation. Then
validate deterministic structural shape, global identity and typed
references, exact required positive records/arguments/origins, no extra
facts, separate current-use derivation, and adversarial mutations that delete
a required fact or object, change a role/source, introduce false fact, alter a
reading or history, duplicate identity, or confuse null/absence. Candidate
A/B/C total projection and actual carrier trace resolution are later separate
work, as are blind model comparison and general semantic adequacy. No
external evidence, underlying telemetry, truth, or causal validation is
present here.
