# Bounded task-role reference contract /0.1

This separate optional task-level checker addresses the documented restriction in NOEMA-TASK-CONTRACT/0.2: one rule per record type and at most one newly emitted source reference. The existing NOEMA-DISCOURSE/0.1 ledger can structurally accept two claims whose existing source references are crossed. The old task contract cannot express both source roles and both claim roles, and must not be described as accepting that complete wrong task. This version constrains only explicit task-supplied scope/source/claim roles and their reference relationships. No grammar, old codec, old contract or prior fixture changes.

## Exact contract

Input API `check_append(prior, append, contract)` uses exact native NOEMA-DISCOURSE/0.1 transcript and nonempty append strings. No implicit profile migration, normalization, source access, source truth, numerical/polarity assertion, repair, authorization or general graph search.

Contract exact JSON object:
- `profile`: "NOEMA-TASK-ROLE-CONTRACT/0.1"
- `speaker`: existing bounded discourse identifier, applies to all new roles.
- `prior_sha256`: exactly 64 lowercase hex characters, SHA-256 of exact prior UTF-8 bytes.
- `roles`: ordered list of 1..32 rules, at least one new role, unique logical role labels (existing identifier constraints). Record role labels are independent task names, not generated ledger IDs.

New rule exact fields `role, origin, type, equals, refs`, origin "new", type scope/source/claim only. Prior rule additionally has `id`, origin "prior", type scope/source only, explicit known existing ledger ID (unique among prior roles). Prior claims, arbitrary graph roles and other record kinds are not supported in this bounded contract.

Selectors are explicit, closed, and all mandatory:
- New scope `equals` exactly `{dimension,target}`, using existing atom constraints; source exactly `{url}` using existing atom/URL validation.
- Prior scope/source same selectors plus `speaker` (existing identifier). Matching includes exact declared prior record ID and type.
- New claim `equals` exactly `{actor,mode,certainty,statement}`; actor identifier, mode/certainty existing enums. Statement selector exactly `{kind:"fact",predicate,subject}` or `{kind:"count",metric,unit}` using existing atoms. Reported polarity, count, total and other computed observation values are expressly forbidden in selectors. Scope is bound by refs, not a generated ID literal.
- Scope/source (prior or new) `refs` exactly empty object.
- Claim `refs` exactly `{scope,evidence}`: scope is named role of type scope; evidence is ordered list of 1..16 distinct named roles of type source. May refer to prior and/or new roles. All roles must exist. Exact evidence list including order is required; no missing/extra source.

Malformed contract (unknown or duplicate fields, invalid profile/roles/types/selectors, duplicate role labels/prior physical IDs, invalid/absent/wrong-type role refs or other shape violations) raises ValueError. CLI returns exit 2 with no success object. Duplicate JSON object names rejected at CLI. Distinct new role selectors may overlap; this is never resolved by arbitrary matching, references or order.

## Exact checking and fail-closed precedence

Result closed object fields `prior_binding_match, structural_valid, contract_valid, errors, role_bindings, truth_verified, authorization_established`. The latter two always false. `role_bindings` is a role-name → actual ledger ID object on success only; empty on any failure. Errors are ordered as specified, disclose no computed count/polarity or arbitrary record body.

1. Validate contract first. Malformed prior value (non-string, invalid UTF-8, empty or over existing transcript byte limit) returns `prior_binding_match:null, structural_valid:false, contract_valid:false`, errors exactly `[{code:"STRUCTURAL_INVALID"}]`. A valid-byte prior whose exact SHA is different returns `prior_binding_match:false, structural_valid:null, contract_valid:false`, errors exactly `[{code:"PRIOR_MISMATCH"}]` without decoding. No automatic context substitution.
2. On matching prior digest, decode exact prior and combined prior + LF + proposed append using the existing /0.1 codec. Invalid/empty/non-string append, malformed prior transcript, unsupported profile, invalid combined ledger or size/encoding failure returns `prior_binding_match:true, structural_valid:false, contract_valid:false`, errors exactly `[{code:"STRUCTURAL_INVALID"}]`. Otherwise binding=true and structural=true.
3. In declared role order: find a prior role only by its explicit prior ID and verify type and exact selectors (including prior speaker); on missing/wrong type/field add `{code:"PRIOR_ROLE_MISMATCH",role}`. For each new role select **only** new records of exact type, common task speaker and matching explicit equals fields (statement shape only), never refs/order. Exactly one match required; otherwise add `{code:"ROLE_CARDINALITY_MISMATCH",role,expected:1,observed:n}`. Accumulate these role binding errors and if any return without collision, cover or reference checks.
4. Iterate matched new roles in declared role order. If a physical record ID is already bound to another new role, emit `{code:"ROLE_COLLISION",role,other_role}` where other_role is the first role assigned that ID. Accumulate collisions and return if any. This deliberately refuses ambiguity rather than solving a general assignment graph. Then count unassigned new records; any extra append record, including unsupported record kinds, causes exactly `{code:"UNEXPECTED_RECORDS",observed:n}` with count of unassigned new records and no refs check.
5. For each claim role in declared order, check scope then evidence exact equality to the actual bound role IDs. Mismatch yields `{code:"REFERENCE_MISMATCH",role,field:"scope"|"evidence",expected_roles:[name(s)],observed:id-or-list}`. Scope is single role/actual ID, evidence ordered list. Accumulate reference errors. No auto repair, latest-wins, or inference.
6. If none, result has `prior_binding_match:true,structural_valid:true,contract_valid:true,errors:[],role_bindings` exact prior and fresh new ID bindings and both authority/truth false. All structural-valid contract failures have binding=true, structural=true, contract=false, empty role_bindings.

CLI JSON stdin exact fields `prior,append,contract`, bounded input 2*existing MAX_TRANSCRIPT+65536 bytes, duplicate names rejected, malformed input/contract fixed error stderr/exit 2/no result. Valid check prints JSON result, exit0 on contract match or exit2 on refusal. All URL and transcript operations are lexical/local; no network/file lookup or model calls.

## Independent preimplementation acceptance

Use the actual public AXIOM #78 sign-report sources and public evidence design document. Explicit task instructions: create two independently anchored case-scoped report claims with distinct subjects `pearson-positive-sign` and `pearson-negative-sign`, actor AXIOM, mode reported, certainty certain, predicate `formal-assertion-established`, each evidence exactly common known prior source followed by its respective new sign-report source. Task contract constrains the requested report shape and source correspondence, not the truth/polarity of either claim or mathematical result. Source URLs refer to exact stable AXIOM revision f1cb8f3c49a111b9a2a037c9af8c3fca1598ef1e: `docs/PEARSON_NORMAL_ROUNDING_EVIDENCE.md` and `examples/pearson-normal-rounding/pearson-{positive|negative}-sign-report.json`. No source contents required by checker. Use two different case scopes so wrong scope can be structurally valid but contract-invalid.

Independent fixture/oracle frozen before implementation, covering exact fresh-ID change and legitimate reorder respecting backward ledger references; changed observed polarity/count remains contract shape match and no truth claim; prior+new ordered evidence, missing/stale prior, wrong prior ID/type/literal, structurally valid evidence/scope cross/wrong actor, merged/omitted/duplicate/extra/ambiguous claims, source/scope duplicate/undefined references structural negatives, role collision/overlap, malformed contract and exact error precedence. Preserve old /0.2 outcomes and codec bytes. No external model or semantic superiority inference.
