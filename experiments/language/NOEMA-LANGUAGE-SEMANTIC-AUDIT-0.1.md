# NOEMA Language Pilot: Semantic Audit 0.1

**Status:** Maintainer audit completed; independent external audit not yet performed.  
**Scope:** Eight paired cases in `NOEMA-LANGUAGE-PILOT/0.1`, controlled English, JSON input encoding, and `NOEMA-SEMANTIC-TARGET/0.1`.

## Method

Each NOEMA frame was compared field-by-field with its intended English and JSON meaning. The audit checked:
- speaker, recipient, authorship, and reporter attribution;
- speech-act type and item identity;
- predicate/relation names and argument roles;
- unknown, false, unverified, and not-asserted distinctions;
- alternatives and preference status;
- local state scope and preservation;
- request/reply correlation.

The audit does not establish that the examples are representative of real agent communication. It checks internal pairing consistency only.

## Findings and disposition

| Case | Semantic features checked | Finding |
|---|---|---|
| P01 | ASSERT, item authorship, predicate roles, scope | Corrected English to use opaque symbol `hf`; its expansion was not encoded in the frame. |
| P02 | Observed event versus causal relation; unknown causal value | Corrected English to remove the unsupported adjective “new” from the process description. `unknown` remains distinct from true and false. |
| P03 | Original author, reporter, endorsement, verification | Consistent: author remains `a`; reporter is `b`; endorsement is false; verification is unverified. |
| P04 | Status relation, two status values, two role maps, no preference | Corrected English to name the relation explicitly as `status`. Both role assignments remain present; preferred alternative is null. |
| P05 | Observation, separate experiment, incompleteness, unknown magnitude | Corrected English to remove “export”, which was not represented in the frame. Incompleteness belongs to the experiment item; unknown magnitude refers to the observed item. |
| P06 | Two authored items, local adoption, local supersession, retention | Consistent: `a` adopts `b`'s item locally; `a` locally supersedes `i1` with `i2` and retains `i1`. No shared consensus is encoded. |
| P07 | ASK/REPLY speaker, recipient, correlation, status | Consistent: reply by `b` to `a` references the earlier request `q1`; status is complete. |
| P08 | Report attribution, non-endorsement, verification, qualification direction and unknown fields | Consistent: qualification points from `qual` to `host`; type and attachment remain explicitly not asserted. |

## Corrected controlled-English encodings

- **P01:** “Participant a asserts that hf is reduced within scope stg.”
- **P02:** “Participant a observes hf reduction in scope r2. Whether process rp_new caused that reduction is unknown; the causal claim is not established as true or false.”
- **P04:** “Participant a opens item i1 with status alternatives pending_data and contested. The status relation between dispute and measuring r2 has two unresolved role assignments: dispute is the subject and measuring r2 is the object; or measuring r2 is the subject and dispute is the object. Neither reading is preferred.”
- **P05:** “Participant a asserts that hf was observed to decrease in scope r2. A separate experiment ran in r2 but is marked incomplete. The magnitude of the observed decrease is unknown; incompleteness of the experiment does not negate the observation.”

Other English encodings were retained.

## Representation-independent target

The former gold records were shaped like the JSON input baseline. This created a copy-through shortcut and invalidated a fair blind comparison. The target records are now normalized under `NOEMA-SEMANTIC-TARGET/0.1`:

- one stable top-level profile;
- a declared participant list;
- one ordered `records` sequence;
- explicit discriminated record types for assertions, open items, reports, local state transitions, requests, and replies.

The JSON input remains a separate typed encoding and is no longer structurally identical to the target. The target validator checks record shape, unique act/item identities, participant declarations, authorship preservation, report stance and verification, alternatives, local state operations, and request/reply participant correlation.

This removes the direct JSON copy-through shortcut. It does **not** make the three input conditions perfectly equivalent in cognitive difficulty: JSON still has explicit field names and types, and the target remains a hand-authored interpretation. Blind results must be reported with this residual limitation.

## Audit conclusion

- **Pairing status:** corrected and internally consistent under the stated target schema.
- **Unresolved semantic defects found in this pass:** none remaining among the eight cases.
- **External independent audit:** not performed.
- **Model decoding trials:** not performed.
- **Claim permitted:** the pilot is ready for a controlled internal blind-decoding dry run after CI validation.
- **Claims not permitted:** validated general-purpose language, cross-system interoperability, or semantic superiority over English/JSON.
