# Preimplementation finite checkpoint test plan

The expected source-case fixture must be independently authored from the
reviewed proposal and exact public packet, before validation code. This plan
defines separate validation stages and a finite mutation inventory; the
generator freezes actual input and expected stage verdicts before code.
No external models or private prompts. This is not a candidate A/B/C
projection test.

Stages:

1. `structural`: input bytes/depth/duplicates/JSON profile/closed records and
   primitive shape; single reusable shape per object/reading/fact type.
2. `identity`: unique object, turn, nested reading, fact and object-origin
   keys, case namespace, no duplicate set members. Turn numeric sequences
   unique; positive completeness checks the required turns.
3. `references`: typed references resolve to actual declared objects,
   including source turn and annotation references and all origin keys.
   Literal policy, metric, status and other labels are not references.
4. `positive_completeness`: exactly the frozen required object and fact
   identities and object-origin keys; omissions/extra IDs fail even if no
   forbidden predicate emitted.
5. `roles`: exact expected object values, nested reading pair/owner/bundle,
   fact predicate/role values (source compared separately). No defaults or
   inferred fact. Order permutations of defined sets have same meaning.
6. `source_origins`: exact expected source origins on every canonical
   object/fact. This checks only source-reference claims in the canonical
   checkpoint, not a reconstruction from a candidate carrier.
7. `current_use`: independent bounded replay of explicit adoption, preserving
   prior/replacement role/proposal order and history. Report timeline only on
   acceptance, no claim truth or authorization.

Report pass/fail/not evaluated for each stage; malformed unsupported input
must never be reported as a successful semantic operation. Later stages may
be skipped where preconditions fail, never silently passed. Unknown/forbidden
facts fail closed; not emitting a forbidden predicate is not proof of
non-entailment. Carrier-trace assessment remains NOT_EVALUATED.

Freeze required positive control, permutation controls, and negatives
covering removal of every required object/fact/origin; one or more valid
shape but wrong roles for each phenomenon, wrong source on a legitimate
fact, wrong typed ref, duplicate detection at all identity levels, invented
denial/cause/other-run result, status condition identity mismatch, magnitude
value injection, wrong alternative owner and reading pairing, selected-child
and selected-parent controls, D7 null-versus-absent target, wrong CR8 bundle,
t4 proposal/adoption/actor/prior and t7 retained history, report source
invention, original t2 and t5 omission separately, source origin missing or
unbound, and explicit recorded-scope-limit omission/mutation. Every mutant
is generated from a pinned independent author fixture; no runtime output
is used as gold. Record exact count and labels only after freeze.

Separate parser tests verify UTF-8/duplicate object names, recursion and byte
limits, nonfinite number and unexpected nested shapes. Use deterministic
canonical display of accepted representation. A second candidate may be
compared at checkpoint stage only by exact finite source-case membership;
no source carrier projection/authenticity is asserted.

This preimplementation plan does not itself execute or claim validation.
