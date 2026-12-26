# NOEMA-CNF-REPORT-CONTRACT/0.1 (experimental)

## Purpose and scope

Real008 produced a recurring missing claim_id in English-derived receiving answers; native and JSON had identical exact answers. The native trial used task-specific atom conventions for null, numbers and nested proof/witness objects. This optional contract gives the same explicit typed report, identity, pin and consistency checks to both native and ordinary JSON, and to answers reconstructed from natural language. It never repairs omitted IDs or derives identity from position, headings, or a manifest. This is the bounded AXIOM-CNF-UNSAT-RESULT/0.1 report subset with explicit evidence used in Real008; unsupported proof systems and no-evidence reports reject. Existing native/row codecs and defaults remain unchanged. No proof truth, producer authentication or authority is inferred.

## Common report object (exact field names and native field order)

Each closed object contains exactly 17 fields, listed in native order. JSON object order immaterial; array/case order significant. No duplicate/unknown/extra/missing keys, coercion or normalization.

| Field | Type |
|---|---|
| claim_id | ASCII [A-Za-z0-9][A-Za-z0-9._:-]{0,159} |
| assertion_sha256, evidence_sha256, report_sha256 | Each lowercase ASCII 64 hex; raw assertion/evidence/report pins |
| evidence_kind | resolution_proof or satisfying_assignment |
| status | ACCEPTED, REJECTED, INCONCLUSIVE |
| reason | null or ASCII [a-z][a-z0-9_]{0,127}, literal string null forbidden |
| unsatisfiability_established, satisfiability_established | Exact JSON Boolean |
| verified_proof | null or closed {conclusion_ref,empty_clause,steps_checked}; conclusion_ref ASCII report identifier [A-Za-z0-9][A-Za-z0-9._:-]{0,63}; empty_clause exact []; steps_checked integer 0..512 |
| satisfying_assignment | null or closed {assignment,satisfied_clause_count}; assignment map 1..32 distinct variable keys [A-Za-z][A-Za-z0-9_]{0,31}, each Boolean; satisfied_clause_count integer 0..64 |
| source_clause_count | Exact integer 0..64 |
| literal_operations | Exact integer 0..65536 |
| solver_completeness_claimed, scientific_truth_established, producer_authenticated, canonical_promotion_authorized | Each exact Boolean false in this bounded profile |

Exact integer means an integer JSON token: reject Boolean, float, exponent, fraction, numeric string and negative zero, even if mathematically equal. Bounds include zero (zero steps/clauses distinct from null). JSON Schema describes common structural shape; additional exact-token, cross-field and manifest rules apply equally to both carriers. JSON APIs use exact bytes, strict UTF-8 no BOM/lone surrogates, no duplicate names or nonfinite constants, max 512 KiB, no implicit file/network fetch. Whitespace outside JSON values permitted; manifest digest covers actual raw bytes.

Consistency:
- ACCEPTED requires resolution_proof, reason null, unsatisfiability true, satisfiability false, nonnull verified_proof, satisfying_assignment null. Zero steps allowed.
- REJECTED requires satisfying_assignment, reason null, unsatisfiability false, satisfiability true, verified_proof null, nonnull satisfying_assignment; its satisfied_clause_count equals source_clause_count. Zero clauses allowed.
- INCONCLUSIVE requires nonnull reason, both established flags false, both proof/witness objects null. Invalid evidence is neither accepted proof nor refutation.
- Derived disposition respectively PROOF_OF_STATED_UNSAT, REFUTATION_OF_STATED_UNSAT, NEITHER_ESTABLISHED. Label for recorded consistent metadata only, not proof/authority.

## Exact binding manifest

Closed JSON object keys profile, task, native_prior_sha256, native_schema_sha256, cases. profile=NOEMA-CNF-REPORT-BINDING/0.1; task native ID [A-Za-z][A-Za-z0-9_-]{0,63}; native digests lowercase 64 hex bind exact caller-supplied prior/schema only. Cases ordered array 1..7 (17 claims per case; existing native limits may further restrict). Each closed case has claim_id, assertion_sha256, evidence_sha256, report_sha256 (types above), attribution. Claim IDs unique and each of the three digest columns unique across cases. No outcome, reason, counts, proof or witness in manifest. Every actual report must have its own claim_id and three pins matching exact expected entry in order. Never fill them from manifest. Scope identity does not replace claim identity. A coherent false report value can pass this common contract: matching pin declarations are not evidence that the claimed value matches the pinned data.

Attribution is closed {speaker,actor,mode,certainty,scope,evidence}. Speaker/actor separate native IDs; mode only reported, certainty only certain (not proof/auth). Scope closed {id,speaker,dimension,target}: id/speaker native IDs, dimension run, target exact claim_id. Evidence ordered exactly two closed {id,speaker,url} source records: native IDs, HTTPS URL lexical rules identical to native codec, never fetched. First assertion source then evidence source. Scope IDs and all evidence IDs unique and nonoverlapping across cases, source URLs distinct. Scope/source speakers separate from claim actor. Bound native and bound JSON explicitly preserve these exact metadata objects and order. The manifest is caller-selected expectation, not truth.

## Four entry points, one common validator

- validate_reports(manifest, reports_json): legacy ordinary named-field JSON array of report objects. Same common validator; attribution=NOT_EVALUATED (not explicitly transmitted). Never invent metadata. This is actual Real008 ordinary JSON sender shape.
- validate_answer(manifest, answer_json): closed {task,reports}; exact task and order; each report contains 17 fields plus disposition, which must match derived rule. Attribution NOT_EVALUATED. Equally checks receiving answers from any carrier. Does not parse natural prose or repair absent identities.
- validate_bound_json(manifest, envelope_json): new closed envelope {profile,manifest_sha256,task,entries}, profile=NOEMA-CNF-BOUND-REPORTS/0.1, exact raw manifest digest and task. Entries ordered, each closed {report,attribution}. Same common report validation plus exact explicit attribution as above. No implicit metadata.
- validate_native(manifest, prior,schema,wire): exact canonical native /0.4 or /0.5 prior, explicit row schema and row wire str with existing codec bounds. Prior/schema digests must match manifest. Existing row codec validates and expands exact wire. Native context equals task. Consider only newly appended claims, never unrelated prior claim. Precisely 17 fact claims/case in listed field order; no extra/missing. Existing native codec checks unique IDs and typed refs. Resolve actual prior scope/source records by IDs and compare full attribution against manifest; each new claim's speaker/actor/mode/scope/certainty/evidence exact. Each predicate exact named field. Scalar subjects explicit and polarity affirm. Six Boolean fields (two established and four flags) use extracted actual claim_id as fact subject and own affirm/deny polarity; check actual subject exactly equals extracted ID, not manifest replacement. Scalar integer subjects canonical unsigned decimal. Normalized string null represents null for reason/proof/witness only (literal string null forbidden reason); proof/witness either null or embedded strict JSON object string parsed without duplicate names/nonfinite/numeric coercion. All other scalar strings literal, never interpret digest/ID/status as number. Same common validator and attribution binding as bound JSON. This explicit Real008 row convention only; other statements reject. No gold lookup/autofill.

Success returns closed object profile=NOEMA-CNF-REPORT-CONTRACT/0.1, exact manifest_sha256, task, contract_status=VALID, attribution=MATCH (bound modes only) or NOT_EVALUATED, reports in case order with derived disposition. Bound modes add explicit actual attributions array; others omit it. No inferred fields besides disposition. All invalid/incompatible inputs raise ValueError, no partial success result. Structural codec success alone not contract validity.

## Optional exact recorded report comparison (separate)

compare_reports(manifest, validated_result, raw_reports) takes a validated result and explicit caller mapping claim_id to raw file bytes. Revalidate exact result shape and common/attribution contract, not trust a VALID label. Mapping keys subset expected IDs; unknown or malformed mapping fails. For each expected case absent bytes => UNAVAILABLE; malformed/oversize JSON, wrong raw digest, wrong format AXIOM-CNF-UNSAT-RESULT/0.1 or domain total_boolean_assignments, missing/invalid 16 recorded fields => UNAVAILABLE. Exact raw report SHA equals manifest pin; compute report_sha256 from actual bytes, not internal raw field. Extract precisely 16 other requested fields, validate common typed report, compare all 17 exact values to received common report. Exact match => MATCH, otherwise MISMATCH. Separate provided report metadata comparison only, not source assertion/evidence correctness, proof reexecution, mathematical truth or authenticity. Coherent false operation count passes common contract but mismatches recorded data. No URL fetch/implicit filesystem lookup. Return exact closed comparison object {overall,cases}, where overall is MATCH iff all match, MISMATCH if any mismatch, else UNAVAILABLE if any unavailable; cases is the manifest-ordered array of closed {claim_id,status} objects with status MATCH, MISMATCH or UNAVAILABLE. Never flatten into proof/approval.

## CLI

Optional versioned local module report_cli.py reports|answer|bound-json|native, explicit --manifest-file; native explicit --prior-file and --schema-file; stdin carrier bytes; optional repeat --report CLAIM_ID=PATH. Bounded reads, validate manifest and selected native prior/schema before stdin, strict UTF-8, single LF native transport delimiter, no URL fetch, implicit path or file writes. Contract success prints normalized JSON result; optional comparison separate under recorded_report_comparison. Invalid structural/contract/argument input exit2 fixed diagnostic/no stdout. If optional comparison performed and overall != MATCH, exit3 with structured contract result and explicit comparison. Canonical sorted keys compact UTF-8 plus LF. No independent AXIOM launch or claim action.

## Acceptance

Independent author freeze exact positives/negatives against this specification before code, at least one public pinned proof/refutation/nonproof set, authored candidate carriers independent of Real008 private data. Equivalent native and new bound JSON, common legacy/answer, exact metadata. Negatives omitted/duplicate/swapped IDs, missing/extra/numeric string/float/Boolean integer/null-zero, invalid proof/witness/flags, swapped digests, wrong scope/actor/source, embedded duplicate/malformed objects, malformed manifest/JSON/encoding/bounds. Native/JSON same common typed validation, bound attribution independently checked. Actual unchanged Real008 private row sender/JSON sender and common receiving answers replay; actual English omissions rejected, not a new experiment or unique native benefit. Compare exact provided report raw pins and coherent false count (common valid but recorded comparison mismatch), unavailable/malformed/wrong digest separately. Preserve first outcomes, fix implementation without changing gold. Existing native/row bytes unchanged.
