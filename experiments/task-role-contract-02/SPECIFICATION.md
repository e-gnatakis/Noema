# Explicit correction targeting: role contract /0.2

This version uses the unchanged NOEMA-DISCOURSE/0.1 ledger. A structurally valid correction can still supersede the wrong prior claim when two current claims share actor, scope and statement signature but have different source histories. Task contract /0.1 cannot express a prior claim or a new correction. This optional extension preserves /0.1 and never infers a correction target, authorizes a correction, or verifies claim truth.

## Exact changes relative to /0.1

Profile `NOEMA-TASK-ROLE-CONTRACT/0.2`. A contract has the same root fields, limits, prior SHA-256 binding, common new speaker, closed selectors, role limits, fail-closed stage order, exact result fields and CLI input/output as [/0.1](../task-role-contract-01/SPECIFICATION.md). With this profile substitution, every previously supported /0.1 case has exactly the same outcome. Additional roles:

- Prior `claim`: exact prior ID with explicit `{speaker,actor,mode,certainty,statement}` selector (fact/count shape only; no polarity, count or total). Its `refs` is exactly `{}`. Prior digest binds the complete prior transcript and explicit ID designates the old claim. Neither digest nor selector implies truth.
- New `correct`: exact `equals:{actor}`; `refs:{old,new,evidence}`. `old` must name a **prior** `claim` role; `new` must name a **new** `claim` role; `evidence` is a nonempty ordered list of 1..16 distinct source roles (prior and/or new). Prior `correct` roles unsupported. Multiple corrections with the same independent actor selector are refused as ambiguous; no record order or reference matching to resolve them.

Existing new `claim` still requires `{scope,evidence}`. Each role is bound independently as before. After role cardinality, collision and complete new record coverage checks, check reference equality in declared role order: new claim `scope`, then `evidence`; new correction `old`, then `new`, then `evidence`. Each mismatch emits exactly `{code:"REFERENCE_MISMATCH",role,field,expected_roles:[name(s)],observed:id-or-list}`. No partial result on refusal. Corrections still must satisfy the unchanged codec's actor/scope/signature, active state, non-redundancy and backward-reference rules; structural rejection takes precedence over contract reference failures. This extension neither withdraws nor edits ledger state; it checks the exact candidate append before callers decide to use it.

No new language grammar, external tools or claims of efficiency. The bounded semantic gain is detecting wrong correction targets that structural validity alone cannot detect; full-conversation costs and model effects remain unmeasured.
