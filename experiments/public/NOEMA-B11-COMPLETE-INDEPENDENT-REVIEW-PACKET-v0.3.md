# NOEMA B11 — Complete Independent Review Packet (v0.3)

**Purpose:** Replacement for the earlier truncated delivery. This packet is self-contained.
**Status:** Research review only. No architecture selected. No blind reconstruction conducted.

## Reviewer instructions

The prior artifact was truncated during Candidate D. This replacement supplies the complete revised candidate artifact, exact source dialogue, both independent annotations, and the relevant DialogueFrame 0.1 specification.

Please review the revised artifact, not the earlier truncated copy. Provisional defects have been addressed as follows:
- Candidate A now explicitly branches the Turn 7 measurement target and Turn 8 current referent.
- Candidate B now explicitly branches the Turn 3 other-run reading, both Turn 7 readings, and the Turn 8 referent.
- Candidate C now uses unresolved alternative sets for the Turn 7 target and Turn 8 referent.
- Candidate D uses the existing reference and uncertainty fields; it no longer assigns an unsupported source attribution to B's final report or misuses the uncertainty field for non-endorsement.
- The cross-candidate comparison table was corrected.

Please verify these repairs rather than assuming they are adequate. Preserve the four core unresolved alternatives. Distinguish a participant's assertion from independent verification of the underlying telemetry. No telemetry or external evidence is supplied.

---

# PART I — COMPLETE REVISED FOUR-CANDIDATE ARTIFACT

# NOEMA B11 — Four Candidate Encodings v0.1

**Status:** First-pass research encodings; not independently validated, not executable, and not a selected architecture.  
**Case:** B11 — Multi-turn correction and attribution.  
**Source:** Frozen eight-turn synthetic dialogue and the two preserved independent annotations.  
**Plural annotation basis:** `research/NOEMA-B11-INDEPENDENT-ANNOTATION-COMPARISON-AND-PLURAL-GOLD-v0.1.md`

## 1. Purpose and fairness rules

This document instantiates the same B11 source case in four candidate representation families:

- **A — AMR/UMR-style semantic graph**
- **B — DRT-inspired discourse representation**
- **C — Typed recursive semantic AST**
- **D — Existing DialogueFrame 0.1, unchanged**

These are comparative research sketches. A and B are not claimed to be conformant serializations of the full AMR/UMR or DRT standards. Their precise formal rules, normalization, interpretation and conformance would need to be specified before a standards-level comparison. Candidate C is a typed data-model proposal, not yet a formally defined language. Candidate D follows the observable shape of the existing DialogueFrame 0.1 payload.

The encodings are based on the plural annotation record, not a forced single gold. The following readings remain explicitly open:
1. Whether “disputed” is synonymous with “unresolved” or indicates active contestation.
2. Whether the Turn 3 wording entails that other runs were checked.
3. Whether “the qualified run-2 statement” in Turn 8 denotes only the observation plus measurement qualification, or the wider active state including causal uncertainty.
4. Whether “measurement” in Turn 7 refers narrowly to magnitude or more broadly to the observation.

### Information boundary

No telemetry, policy specification, complete export, or external evidence is supplied. Therefore, the encodings represent what participants said, attributed, accepted, qualified or left unresolved. They do **not** certify the underlying operational claim as objectively true.

### Shared identifiers

- Participants: `A`, `B`, `C`.
- Turns: `t1` through `t8`.
- Initial broad claim: `claim_1`.
- Run-2 observation as asserted by C: `claim_2`.
- Causal question: `question_1`.
- Incomplete-export qualification: `claim_3`.
- Historical supersession event: `event_supersede_1`.
- B's report/non-endorsement: `report_1`.

Identifiers are local to this case, not global NOEMA identifiers.

---

## 2. Candidate A — AMR/UMR-style semantic graph

### 2.1 Representation strategy

Use nodes for propositions, events, participants, speech/report acts, temporal turns and discourse updates. Use typed edges for semantic roles and discourse relations. Preserve attribution and commitment as explicit relations/metadata rather than flattening every proposition into narrator fact.

This is an AMR/UMR-inspired graph sketch, not a claim that the following edge labels are standard AMR or UMR vocabulary. A real benchmark must map the graph to a declared standard version and document every extension.

### 2.2 Graph sketch

```text
NODES
  A, B, C : participant

  claim_1 : proposition
    content = REDUCE(
      agent = routing_policy_new,
      patient = failed_handshake_count,
      scope = staging
    )
    source = A
    asserted_at = t1
    commitment = A_ASSERTS
    historical_status = SUPERSEDED_FOR_CURRENT_USE

  report_1 : REPORT_EVENT
    reporter = B
    source_claim = claim_1
    reported_source = A
    asserted_at = t2
    reporter_endorsement = NONE
    reporter_verification = NOT_CHECKED_BY_B

  claim_2 : proposition
    content = RECORDED(
      event = REDUCTION(failed_handshake_count),
      scope = staging_run_2
    )
    source = C
    asserted_at = t3
    evidential_basis = PARTICIPANT_ASSERTION_ONLY
    independently_verified = FALSE_NOT_ESTABLISHED

  question_1 : causal_question
    cause = routing_policy_new
    effect = reduction_in_failed_handshake_count
    status = UNKNOWN
    introduced_at = t3
    reaffirmed_at = t4

  correction_1 : correction_event
    corrector = C
    target = claim_1
    replacement = claim_2
    operation = NARROW_SCOPE_AND_REMOVE_CAUSAL_ASSERTION
    asserted_at = t3

  acceptance_1 : acceptance_event
    actor = A
    accepts = correction_1
    keeps_open = question_1
    asserted_at = t4

  claim_3 : qualification
    source = C
    qualifies = claim_2
    content = EXPORT_INCOMPLETE(staging_run_2)
    consequence = MAGNITUDE_UNRESOLVED
    asserted_at = t6

  status_1 : epistemic_status_attribution
    speaker = A
    target = UNDERSPECIFIED_MEASUREMENT_TARGET(
      alternatives = {MAGNITUDE_ONLY, BROADER_MEASUREMENT_STATUS}
    )
    label = DISPUTED
    condition = PENDING_COMPLETE_EXPORT
    asserted_at = t7

  event_supersede_1 : discourse_update
    actor = A
    supersedes = claim_1
    current_replacement = claim_2
    retains_historical_record = TRUE
    asserted_at = t7

  report_2 : REPORT_EVENT
    reporter = B
    target = current_qualified_run2_statement
    excludes = claim_1
    reporter_endorsement = NONE
    asserted_at = t8

EDGES
  A --SPEAKER_OF--> t1
  A --AUTHOR_OF--> claim_1
  B --SPEAKER_OF--> t2
  B --REPORTS--> claim_1
  B --DOES_NOT_ENDORSE--> claim_1
  B --HAS_NOT_VERIFIED--> telemetry
  C --SPEAKER_OF--> t3
  C --ASSERTS--> claim_2
  C --CORRECTS--> claim_1
  correction_1 --REPLACES_FOR_CURRENT_USE--> claim_1
  correction_1 --NARROWS_SCOPE_TO--> staging_run_2
  correction_1 --REMOVES_ASSERTED_CAUSAL_LINK_FROM--> claim_1
  C --LEAVES_CAUSALITY_UNKNOWN--> question_1
  A --ACCEPTS--> correction_1
  A --PRESERVES_AS_OPEN--> question_1
  C --QUALIFIES--> claim_2
  claim_3 --MAKES_MAGNITUDE--> UNRESOLVED
  A --RETAINS_HISTORICALLY--> claim_1
  A --MARKS_SUPERSEDED--> claim_1
  A --ATTRIBUTES_STATUS--> DISPUTED(UNDERSPECIFIED_MEASUREMENT_TARGET)
  UNDERSPECIFIED_MEASUREMENT_TARGET --ALTERNATIVE--> magnitude(claim_2)
  UNDERSPECIFIED_MEASUREMENT_TARGET --ALTERNATIVE--> broader_measurement_status(claim_2)
  B --REFERS_TO_CURRENT--> UNDERSPECIFIED_CURRENT_CLAIM
  UNDERSPECIFIED_CURRENT_CLAIM --ALTERNATIVE--> qualified(claim_2, claim_3)
  UNDERSPECIFIED_CURRENT_CLAIM --ALTERNATIVE--> qualified(claim_2, claim_3, question_1)
  B --EXCLUDES_FROM_CURRENT_REFERENCE--> claim_1
  B --DOES_NOT_ENDORSE--> qualified(claim_2, claim_3)

TEMPORAL ORDER
  t1 < t2 < t3 < t4 < t5 < t6 < t7 < t8
```

### 2.3 Ambiguity preservation

Do not encode the unresolved alternatives as a single fact. Attach alternative interpretation nodes or an underspecified relation:
- `disputed_status_reading ∈ {UNRESOLVED_PENDING_DATA, ACTIVELY_CONTESTED}`
- `other_run_coverage ∈ {OTHER_RUNS_CHECKED, OTHER_RUNS_NOT_ESTABLISHED}`
- `current_claim_scope ∈ {claim_2 + claim_3, claim_2 + claim_3 + question_1}`
- `measurement_target ∈ {MAGNITUDE_ONLY, BROADER_MEASUREMENT_STATUS}`

These are annotation alternatives, not extra claims made by a participant.

### 2.4 Expected strengths and risks

**Strengths to test:** explicit graph traversal; source/report/commitment separation; direct correction and supersession edges; document-level chronology; multiple alternative readings.

**Risks to test:** graph labels may become an ad hoc ontology; scope and nested propositions may be awkward; status metadata may be confused with truth; a graph can make every relation look equally settled unless epistemic provenance is explicit.

---

## 3. Candidate B — DRT-inspired discourse representation

### 3.1 Representation strategy

Represent discourse referents and conditions in an evolving discourse representation structure (DRS). Each turn updates the discourse state. Reports introduce attributed content; corrections update the current discourse state without deleting prior discourse events. A separate event/history layer records the sequence of updates.

This is DRT-inspired notation, not a formal DRT derivation or a claim of conformance to a particular DRT variant. The exact update and accessibility rules remain to be formalised.

### 3.2 Initial discourse state after Turn 1

```text
K1 = [
  REFERENTS:
    a : participant
    p1 : routing policy
    h1 : failed-handshake count
    s  : staging environment

  CONDITIONS:
    speaker(a, t1)
    asserts(a, p1 reduces h1 in s)
    causal_commitment(a, p1, reduction(h1))
    scope(reduction(h1), s)
]
```

### 3.3 Update after Turn 2

```text
K2 = UPDATE(K1, t2, [
  b : participant
  r1 : report event

  speaker(b, t2)
  report(r1, source=a, content=p1 reduces h1 in s)
  attributes(r1, p1 reduces h1 in s, a)
  not(endorse(b, p1 reduces h1 in s))
  self_report(b, telemetry_checked, false)
])
```

The embedded proposition is accessible as reported content but is not promoted to B's asserted world.

### 3.4 Update after Turn 3

```text
K3 = UPDATE(K2, t3, [
  c : participant
  run2 : staging run 2
  obs2 : recorded reduction event
  q1 : causal question

  speaker(c, t3)
  asserts(c, recorded_reduction(obs2))
  scope(obs2, run2)
  not(asserted_scope(obs2, all_staging))
  corrects(c, claim1, claim2)
  claim2 = recorded_reduction(failed_handshake_count, run2)
  unknown(causes(p1, obs2))
  scope_reading(obs2, alternatives(
    OTHER_RUNS_CHECKED,
    OTHER_RUNS_NOT_ESTABLISHED
  ))
])
```

`not(asserted_scope(...))` here means the broader scope is not asserted by C's correction; it must not be interpreted as a verified negative result for every other run.

### 3.5 Update after Turn 4

```text
K4 = UPDATE(K3, t4, [
  speaker(a, t4)
  accepts(a, correction(c, claim1, claim2))
  current_claim(a, claim2)
  supersedes_for_current_use(claim2, claim1)
  retains_in_history(claim1)
  open(q1)
])
```

The original proposition remains in the discourse history. The current discourse state points to the narrower observation.

### 3.6 Update after Turn 5

```text
K5 = UPDATE(K4, t5, [
  speaker(b, t5)
  clarifies(b, r1)
  content(r1) = report_of(a, claim1)
  not(endorse(b, claim1))
  self_report(b, telemetry_checked, false)
])
```

### 3.7 Update after Turn 6

```text
K6 = UPDATE(K5, t6, [
  speaker(c, t6)
  export2 : telemetry export for run2
  incomplete(export2)
  qualifies(c, claim2, incomplete(export2))
  unresolved(magnitude(obs2))
])
```

### 3.8 Update after Turn 7

```text
K7 = UPDATE(K6, t7, [
  speaker(a, t7)
  retains_in_history(claim1)
  marks_superseded_for_current_use(claim1, claim2)
  attributes_status(a, measurement(obs2), disputed)
  pending(disputed(measurement(obs2)), complete(export2))
  disputed_reading(disputed(measurement(obs2)), alternatives(
    UNRESOLVED_PENDING_DATA,
    ACTIVELY_CONTESTED
  ))
  measurement_target(disputed(measurement(obs2)), alternatives(
    MAGNITUDE_ONLY,
    BROADER_MEASUREMENT_STATUS
  ))
])
```

The DRS records that A uses the label “disputed”; it does not resolve whether this is synonymous with “unresolved” or denotes active contestation.

### 3.9 Update after Turn 8

```text
K8 = UPDATE(K7, t8, [
  speaker(b, t8)
  current_referent(r_current, UNDERSPECIFIED_CURRENT_CLAIM)
  current_claim_reading_1(r_current, claim2 + qualification(incomplete(export2)))
  current_claim_reading_2(r_current, claim2 + qualification(incomplete(export2)) + q1)
  excludes(r_current, claim1)
  reports(b, r_current)
  not(endorse(b, r_current))
])
```

The final referent is represented as an explicit two-reading alternative set. Neither reading is selected: (1) observation plus measurement qualification; or (2) that bundle plus the open causal question q1.

### 3.10 Expected strengths and risks

**Strengths to test:** discourse update, accessible referents, reports without commitment transfer, history-preserving correction, temporal sequencing and anaphora.

**Risks to test:** exact update semantics need definition; correction and supersession may require extensions; alternative readings may cause state branching; a DRS can preserve discourse content while still needing an explicit provenance/claim-status model.

---

## 4. Candidate C — Typed recursive semantic AST

### 4.1 Representation strategy

Use a typed recursive abstract syntax tree. Separate:
- utterance events;
- propositions;
- reported content;
- participant commitment;
- correction/update operations;
- evidence and epistemic status;
- discourse references and historical state.

The structure below is illustrative JSON-like AST data. It is not yet a JSON Schema, grammar, type checker or interpreter.

### 4.2 AST sketch

```json
{
  "case_id": "B11",
  "type": "Dialogue",
  "participants": [
    {"id": "A", "type": "Participant"},
    {"id": "B", "type": "Participant"},
    {"id": "C", "type": "Participant"}
  ],
  "turns": [
    {
      "id": "t1",
      "speaker": "A",
      "act": {
        "type": "Assert",
        "content": {
          "type": "CausalClaim",
          "cause": {"type": "Policy", "id": "new_routing_policy"},
          "effect": {
            "type": "Decrease",
            "measure": {"type": "Metric", "id": "failed_handshakes"},
            "scope": {"type": "Environment", "id": "staging"}
          }
        },
        "commitment": {"holder": "A", "status": "asserted"}
      }
    },
    {
      "id": "t2",
      "speaker": "B",
      "act": {
        "type": "Report",
        "source": "A",
        "content_ref": "t1",
        "commitment": {"holder": "B", "status": "not_endorsed"},
        "additional_content": {
          "type": "SelfReport",
          "holder": "B",
          "property": "telemetry_checked",
          "value": false
        }
      }
    },
    {
      "id": "t3",
      "speaker": "C",
      "act": {
        "type": "Correct",
        "target": "t1",
        "replacement": {
          "type": "RecordedObservation",
          "event": {
            "type": "Decrease",
            "measure": {"type": "Metric", "id": "failed_handshakes"}
          },
          "scope": {"type": "TestRun", "id": "staging_run_2"},
          "source_of_assertion": "C",
          "evidence_status": "asserted_in_dialogue_not_independently_verified"
        },
        "scope_operation": "narrow",
        "causal_commitment_operation": "remove_from_replacement"
      },
      "additional_content": {
        "type": "UnknownCausalRelation",
        "cause": {"type": "Policy", "id": "new_routing_policy"},
        "effect_ref": "t3.replacement"
      }
    },
    {
      "id": "t4",
      "speaker": "A",
      "act": {
        "type": "AcceptCorrection",
        "correction_ref": "t3",
        "current_claim_ref": "t3.replacement",
        "history_operation": {
          "type": "SupersedeForCurrentUse",
          "old": "t1",
          "new": "t3.replacement",
          "retain_old": true
        },
        "preserve_open_question": "t3.additional_content"
      }
    },
    {
      "id": "t5",
      "speaker": "B",
      "act": {
        "type": "ClarifyAttribution",
        "target": "t2",
        "reported_source": "A",
        "endorsement": "none",
        "self_report": {
          "type": "SelfReport",
          "holder": "B",
          "property": "telemetry_checked",
          "value": false
        }
      }
    },
    {
      "id": "t6",
      "speaker": "C",
      "act": {
        "type": "Qualify",
        "target": "t3.replacement",
        "qualification": {
          "type": "IncompleteEvidence",
          "evidence": {"type": "Export", "id": "staging_run_2_export"},
          "status": "incomplete"
        },
        "consequence": {
          "type": "Unresolved",
          "target": {"type": "MagnitudeOf", "ref": "t3.replacement"}
        }
      }
    },
    {
      "id": "t7",
      "speaker": "A",
      "act": {
        "type": "RetainHistoricalClaim",
        "claim_ref": "t1",
        "status": "superseded_for_current_use",
        "replacement_ref": "t3.replacement"
      },
      "additional_content": {
        "type": "AttributedEpistemicLabel",
        "holder": "A",
        "label": "disputed",
        "target": {
          "type": "AlternativeTarget",
          "selection": "unresolved",
          "readings": [
            {"type": "MagnitudeOf", "ref": "t3.replacement"},
            {"type": "BroaderMeasurementStatusOf", "ref": "t3.replacement"}
          ]
        },
        "condition": {"type": "Pending", "ref": "staging_run_2_export"}
      }
    },
    {
      "id": "t8",
      "speaker": "B",
      "act": {
        "type": "ResolveReference",
        "expression": "the current claim",
        "referent": {
          "type": "AlternativeSet",
          "selection": "unresolved",
          "readings": [
            {
              "type": "QualifiedClaim",
              "base": "t3.replacement",
              "qualification": "t6.qualification"
            },
            {
              "type": "QualifiedClaimWithOpenCausalQuestion",
              "base": "t3.replacement",
              "qualification": "t6.qualification",
              "open_question_ref": "t3.additional_content"
            }
          ]
        },
        "excludes": ["t1"],
        "reporter_commitment": "not_endorsed"
      }
    }
  ],
  "unresolved_alternatives": [
    {
      "id": "alt_disputed",
      "target": "t7.additional_content",
      "readings": ["unresolved_pending_data", "actively_contested"]
    },
    {
      "id": "alt_other_runs",
      "target": "t3.replacement.scope",
      "readings": ["other_runs_checked", "other_runs_not_established"]
    },
    {
      "id": "alt_current_claim",
      "target": "t8.act.referent",
      "readings": [
        "observation_plus_measurement_qualification",
        "observation_plus_measurement_qualification_plus_open_causal_question"
      ]
    },
    {
      "id": "alt_measurement",
      "target": "t7.additional_content.target",
      "readings": ["magnitude_only", "broader_measurement_status"]
    }
  ]
}
```

### 4.3 Type obligations not yet implemented

A real typed AST must define and validate at least:
- `Participant`, `Utterance`, `SpeechAct`, `Proposition`, `Report`, `Commitment`;
- `CausalClaim` versus `TemporalRelation` versus `RecordedObservation`;
- `Correction`, `Qualification`, `Supersession`, `HistoricalRetention`;
- `EvidenceStatus`, `Unresolved`, `Disputed`, `Unknown`, `NotEndorsed`;
- references with target type and scope;
- alternative readings as non-exclusive hypotheses, not simultaneous asserted facts.

The example currently contains a few shorthand cross-references (e.g. `t3.replacement`) that must be resolved into stable node IDs before implementation.

### 4.4 Expected strengths and risks

**Strengths to test:** type checking; explicit recursive content; compositional interpretation; distinction between proposition, act, commitment, evidence and discourse update.

**Risks to test:** verbose encoding; premature type commitments; schema growth; difficulty representing genuinely underspecified or graph-shaped relations; AST may look precise while its operators remain undefined.

---

## 5. Candidate D — DialogueFrame 0.1 unchanged

### 5.1 Compatibility constraint

Candidate D must use the existing DialogueFrame 0.1 shape unchanged. The public EXP-001 C2 payload demonstrates the following top-level frame fields:
- `act`
- `attribution`
- `condition`
- `context_id`
- `epistemic_status`
- `id`
- `modality`
- `polarity`
- `proposition`
- `references`
- `schema_version`
- `speaker_id`
- `uncertainties`

The proposition shape in the supplied 0.1 example uses a `predicate` object and `arguments` array. The examples below deliberately do not introduce new top-level fields or a new nested proposition structure.

The existing public example uses `act` values `assertion` and `response`; this B11 sketch uses only those observed values. All proposition predicate terms and argument role labels remain free text, as in the supplied example.

### 5.2 B11 DialogueFrame payload

The following uses the full observable 0.1 frame shape, including attribution, explicit references and uncertainty notes. The enum values and nested object shapes follow the existing draft 0.1 specification and implementation interfaces recovered from PR #7. This is a hand-authored mapping, not yet validated by executing the repository validator.

```json
[
  {
    "schema_version": "0.1",
    "id": "b11-t1",
    "speaker_id": "A",
    "act": "assertion",
    "proposition": {
      "predicate": {"term": "causal_reduction_claim", "language": "en", "candidates": [], "selected": null},
      "arguments": [
        {"role": "cause", "value": "new routing policy", "kind": "text", "reference_id": null},
        {"role": "effect", "value": "reduction in failed handshakes", "kind": "text", "reference_id": null},
        {"role": "scope", "value": "staging", "kind": "text", "reference_id": null}
      ]
    },
    "condition": null,
    "polarity": "positive",
    "modality": "actual",
    "epistemic_status": "asserted",
    "attribution": null,
    "references": [],
    "uncertainties": [],
    "context_id": "noema-b11"
  },
  {
    "schema_version": "0.1",
    "id": "b11-t2",
    "speaker_id": "B",
    "act": "assertion",
    "proposition": {
      "predicate": {"term": "reported_claim", "language": "en", "candidates": [], "selected": null},
      "arguments": [
        {"role": "reported_content", "value": "new routing policy reduced failed handshakes in staging", "kind": "text", "reference_id": null},
        {"role": "endorsement", "value": "not endorsed by B", "kind": "text", "reference_id": null},
        {"role": "verification", "value": "B has not checked the telemetry", "kind": "text", "reference_id": null}
      ]
    },
    "condition": null,
    "polarity": "positive",
    "modality": "actual",
    "epistemic_status": "reported",
    "attribution": {"source_participant_id": "A", "mode": "reported"},
    "references": [
      {"id": "ref-t2-reported-claim", "status": "resolved", "label": "reported claim content", "target_id": "b11-t1"}
    ],
    "uncertainties": [],
    "context_id": "noema-b11"
  },
  {
    "schema_version": "0.1",
    "id": "b11-t3a",
    "speaker_id": "C",
    "act": "assertion",
    "proposition": {
      "predicate": {"term": "recorded_reduction_observation", "language": "en", "candidates": [], "selected": null},
      "arguments": [
        {"role": "observation", "value": "a reduction in failed handshakes was recorded", "kind": "text", "reference_id": null},
        {"role": "scope", "value": "staging run 2 only", "kind": "text", "reference_id": null},
        {"role": "broader_scope_status", "value": "not asserted across staging as a whole", "kind": "text", "reference_id": null}
      ]
    },
    "condition": null,
    "polarity": "positive",
    "modality": "actual",
    "epistemic_status": "asserted",
    "attribution": null,
    "references": [
      {"id": "ref-t3-correction-target", "status": "resolved", "label": "claim corrected by this observation", "target_id": "b11-t1"}
    ],
    "uncertainties": [
      {"dimension": "scope", "note": "The wording does not settle whether other runs were checked or whether only a run-2 recording is available.", "alternatives": ["other runs were checked", "other-run results are not established"]}
    ],
    "context_id": "noema-b11"
  },
  {
    "schema_version": "0.1",
    "id": "b11-t3b",
    "speaker_id": "C",
    "act": "assertion",
    "proposition": {
      "predicate": {"term": "causal_relation_status", "language": "en", "candidates": [], "selected": null},
      "arguments": [
        {"role": "cause", "value": "new routing policy", "kind": "text", "reference_id": null},
        {"role": "effect", "value": "recorded run-2 reduction", "kind": "text", "reference_id": null},
        {"role": "status", "value": "whether the policy caused the reduction is unknown", "kind": "text", "reference_id": null}
      ]
    },
    "condition": null,
    "polarity": "positive",
    "modality": "uncertain",
    "epistemic_status": "unknown",
    "attribution": null,
    "references": [
      {"id": "ref-t3-causal-effect", "status": "resolved", "label": "effect under causal question", "target_id": "b11-t3a"}
    ],
    "uncertainties": [
      {"dimension": "other", "note": "Causal relation between the new routing policy and the recorded reduction is unknown.", "alternatives": []}
    ],
    "context_id": "noema-b11"
  },
  {
    "schema_version": "0.1",
    "id": "b11-t4",
    "speaker_id": "A",
    "act": "response",
    "proposition": {
      "predicate": {"term": "accept_correction_and_preserve_open_question", "language": "en", "candidates": [], "selected": null},
      "arguments": [
        {"role": "accepted_observation", "value": "replace broad staging claim with narrower run-2 observation", "kind": "text", "reference_id": null},
        {"role": "causal_question", "value": "remains open", "kind": "text", "reference_id": null}
      ]
    },
    "condition": null,
    "polarity": "positive",
    "modality": "actual",
    "epistemic_status": "asserted",
    "attribution": null,
    "references": [
      {"id": "ref-t4-correction", "status": "resolved", "label": "accepted correction", "target_id": "b11-t3a"},
      {"id": "ref-t4-causal-question", "status": "resolved", "label": "causal question kept open", "target_id": "b11-t3b"}
    ],
    "uncertainties": [],
    "context_id": "noema-b11"
  },
  {
    "schema_version": "0.1",
    "id": "b11-t5",
    "speaker_id": "B",
    "act": "response",
    "proposition": {
      "predicate": {"term": "clarify_report_non_endorsement", "language": "en", "candidates": [], "selected": null},
      "arguments": [
        {"role": "earlier_message", "value": "Turn 2 was a report of A's claim", "kind": "text", "reference_id": null},
        {"role": "endorsement", "value": "not endorsed by B", "kind": "text", "reference_id": null},
        {"role": "verification", "value": "B still has not checked telemetry", "kind": "text", "reference_id": null}
      ]
    },
    "condition": null,
    "polarity": "positive",
    "modality": "actual",
    "epistemic_status": "asserted",
    "attribution": null,
    "references": [
      {"id": "ref-t5-earlier-message", "status": "resolved", "label": "B's earlier report", "target_id": "b11-t2"}
    ],
    "uncertainties": [],
    "context_id": "noema-b11"
  },
  {
    "schema_version": "0.1",
    "id": "b11-t6",
    "speaker_id": "C",
    "act": "assertion",
    "proposition": {
      "predicate": {"term": "measurement_qualification", "language": "en", "candidates": [], "selected": null},
      "arguments": [
        {"role": "export", "value": "staging run 2 export", "kind": "text", "reference_id": null},
        {"role": "completeness", "value": "incomplete", "kind": "text", "reference_id": null},
        {"role": "consequence", "value": "size of recorded reduction unresolved", "kind": "text", "reference_id": null}
      ]
    },
    "condition": null,
    "polarity": "positive",
    "modality": "actual",
    "epistemic_status": "asserted",
    "attribution": null,
    "references": [
      {"id": "ref-t6-qualified-observation", "status": "resolved", "label": "observation qualified by incomplete export", "target_id": "b11-t3a"}
    ],
    "uncertainties": [
      {"dimension": "other", "note": "The magnitude of the recorded reduction is unresolved because the run-2 export is incomplete.", "alternatives": []}
    ],
    "context_id": "noema-b11"
  },
  {
    "schema_version": "0.1",
    "id": "b11-t7a",
    "speaker_id": "A",
    "act": "response",
    "proposition": {
      "predicate": {"term": "historical_supersession_instruction", "language": "en", "candidates": [], "selected": null},
      "arguments": [
        {"role": "historical_claim", "value": "original broad staging claim from Turn 1", "kind": "text", "reference_id": null},
        {"role": "status", "value": "superseded by run-2-only statement for current use", "kind": "text", "reference_id": null},
        {"role": "retention", "value": "retain original broad claim in history", "kind": "text", "reference_id": null}
      ]
    },
    "condition": null,
    "polarity": "positive",
    "modality": "actual",
    "epistemic_status": "asserted",
    "attribution": null,
    "references": [
      {"id": "ref-t7-historical-claim", "status": "resolved", "label": "original broad claim retained historically", "target_id": "b11-t1"},
      {"id": "ref-t7-replacement", "status": "resolved", "label": "current replacement claim", "target_id": "b11-t3a"}
    ],
    "uncertainties": [
      {"dimension": "other", "note": "Retaining the original claim as superseded does not by itself establish whether A continues to believe any part of it.", "alternatives": ["historical retention without current endorsement", "some residual belief despite supersession"]}
    ],
    "context_id": "noema-b11"
  },
  {
    "schema_version": "0.1",
    "id": "b11-t7b",
    "speaker_id": "A",
    "act": "response",
    "proposition": {
      "predicate": {"term": "attributed_disputed_status", "language": "en", "candidates": [], "selected": null},
      "arguments": [
        {"role": "measurement", "value": "run-2 measurement", "kind": "text", "reference_id": null},
        {"role": "status", "value": "disputed pending complete export", "kind": "text", "reference_id": null},
        {"role": "speaker_attribution", "value": "A", "kind": "participant", "reference_id": null}
      ]
    },
    "condition": null,
    "polarity": "positive",
    "modality": "uncertain",
    "epistemic_status": "asserted",
    "attribution": null,
    "references": [
      {"id": "ref-t7-measurement", "status": "resolved", "label": "measurement status target", "target_id": "b11-t3a"},
      {"id": "ref-t7-qualification", "status": "resolved", "label": "complete-export condition", "target_id": "b11-t6"}
    ],
    "uncertainties": [
      {"dimension": "other", "note": "A's term disputed may mean unresolved pending data or active contestation.", "alternatives": ["unresolved pending data", "actively contested"]},
      {"dimension": "other", "note": "The target of measurement may be magnitude alone or the broader measurement status.", "alternatives": ["magnitude only", "broader measurement status"]}
    ],
    "context_id": "noema-b11"
  },
  {
    "schema_version": "0.1",
    "id": "b11-t8",
    "speaker_id": "B",
    "act": "response",
    "proposition": {
      "predicate": {"term": "resolve_current_claim_reference", "language": "en", "candidates": [], "selected": null},
      "arguments": [
        {"role": "current_referent", "value": "qualified run-2 statement", "kind": "text", "reference_id": null},
        {"role": "qualification", "value": "run-2 export incomplete; magnitude unresolved", "kind": "text", "reference_id": null},
        {"role": "excluded_referent", "value": "A's original broad staging claim", "kind": "text", "reference_id": null},
        {"role": "endorsement", "value": "B reports without endorsing", "kind": "text", "reference_id": null}
      ]
    },
    "condition": null,
    "polarity": "positive",
    "modality": "actual",
    "epistemic_status": "reported",
    "attribution": null,
    "references": [
      {"id": "ref-t8-current", "status": "resolved", "label": "qualified run-2 statement", "target_id": "b11-t3a"},
      {"id": "ref-t8-qualification", "status": "resolved", "label": "measurement qualification", "target_id": "b11-t6"},
      {"id": "ref-t8-excluded", "status": "resolved", "label": "original broad claim excluded from current reference", "target_id": "b11-t1"}
    ],
    "uncertainties": [
      {"dimension": "reference", "note": "It remains unclear whether the current-claim referent includes the open causal question as part of the active claim state.", "alternatives": ["observation plus measurement qualification", "observation plus measurement qualification plus open causal question"]}
    ],
    "context_id": "noema-b11"
  }
]
```

### 5.3 Known limitations in D

The payload uses only the existing 0.1 fields and documented nested shapes. Its semantic relations remain partly in free-text predicate terms and argument role/value strings.

In this case:
- The 0.1 `references` field can point to identified frames, and this sketch uses it. However, the reference type only supplies an ID, resolved/unresolved status, optional label and target ID; it does not define typed relations such as `corrects`, `supersedes`, `responds_to` or `narrows_scope`.
- Supersession is described in free text, not a typed relation with explicit target and scope.
- A's use of “disputed” is represented as text attributed to A, not as a well-defined epistemic operator.
- Attribution can identify A as the source of B's report, but B's non-endorsement and telemetry non-verification still rely on free-text proposition arguments; there is no dedicated commitment/verification field in the observed frame schema.
- The 0.1 `uncertainties` field can carry concise notes and alternative strings, and this sketch uses it. The alternatives are not typed proposition structures or formally scoped interpretation branches.
- The sequence is implicit in array order and IDs; no explicit turn-order relation is added.
- The original broad claim and the current claim are not linked by typed history relations.

**Important:** this is a limitation of the tested 0.1 payload and the documented example shape. It is not proof that the full DialogueFrame implementation cannot express these distinctions through any permitted 0.1 mechanism. The actual schema and validator must be consulted before making a conformance claim.

---

## 6. Cross-candidate comparison before testing

| Phenomenon | A: Graph | B: DRT-inspired | C: Typed AST | D: DialogueFrame 0.1 |
|---|---|---|---|---|
| Speaker vs claim source | Explicit graph nodes/edges | Explicit DRS conditions | Separate typed fields | Speaker and attribution are separate fields; t2 attributes A as source |
| Report without endorsement | Report node plus non-commitment relation | Reported content without transferring commitment | Report act and explicit commitment state | Attribution + free-text non-endorsement; no dedicated commitment field |
| Correction target | Explicit edge | Update targets prior discourse referent | Typed target reference proposed | Resolved references identify target frames; relation type remains a label |
| Narrowing of scope | Replacement proposition plus scope relation | Updated condition/state | Typed scope operation proposed | Scope argument plus scope uncertainty; no typed narrowing relation |
| Causality remains unknown | Explicit causal-status node | Explicit unknown condition | Typed unknown relation | Separate frame with modality/epistemic status and uncertainty |
| Incomplete export / magnitude | Qualification node | DRS qualification condition | Typed evidence qualification | Separate qualification frame and uncertainty note |
| Historical retention | History edge/status | Persistent discourse history | Typed history operation | Resolved references to original and replacement; supersession semantics remain free text |
| Current referent | Explicit edge | Discourse referent | Typed reference object | Resolved references identify current and excluded claim; relation semantics remain labels |
| Plural unresolved readings | Alternative nodes/branches required | Underspecified/branching DRS required | Typed alternative set required | Uncertainty notes and alternative strings; not typed proposition branches |
| Formal semantics currently specified | No; local graph sketch | No; DRT-inspired update sketch | No; type obligations remain open | Existing interchange schema and Python model exist; B11 payload not runtime-validated |

This table is a structural inspection of the sketches, not a score or performance result. It must not be used to rank candidates.

## 7. Validation checklist before blind reconstruction

### 7.1 Source fidelity
- [ ] Every source turn represented.
- [ ] Each speaker preserved.
- [ ] Reported content distinguished from reporter commitment.
- [ ] B's lack of telemetry verification represented.
- [ ] C's correction target and scope change represented.
- [ ] Causal uncertainty represented separately from measurement uncertainty.
- [ ] Incomplete export represented as qualification, not proof of no reduction.
- [ ] A's “disputed” label attributed to A.
- [ ] Original claim retained as historical and superseded for current use.
- [ ] B's final current-claim reference excludes original broad claim.
- [ ] All four unresolved alternatives preserved.

### 7.2 Formal integrity
- [ ] Candidate A formalism/version and extensions declared.
- [ ] Candidate B DRT variant and update rules declared.
- [ ] Candidate C node types, operators, typing rules and reference rules specified.
- [ ] Candidate D validated against the actual 0.1 schema/validator without modification.
- [ ] No candidate silently receives more source/context information than another.
- [ ] Encoders record decisions and unsupported assumptions.

### 7.3 Blind reconstruction
- [ ] Receiver sees only one encoding per isolated run.
- [ ] C0 and C1 contexts remain separate.
- [ ] Receiver has not seen source dialogue or plural annotation.
- [ ] Same reconstruction questions and output schema across candidates.
- [ ] Record model/version, date, session isolation, memory state if knowable, tools and deviations.
- [ ] Score independently; keep per-dimension evidence notes.
- [ ] Mark not-representable outcomes explicitly.
- [ ] Do not average away critical attribution/correction/scope failures.

## 8. Current decision

These four sketches are ready for a **formalization and encoder-review pass**, not yet for blind reconstruction. The next steps are:

1. Have an independent reviewer check that A–C are fair, recognisable implementations of their named representation families rather than strawmen.
2. Obtain the actual DialogueFrame 0.1 schema/validator and validate D exactly; do not infer schema validity from visual resemblance to an earlier example.
3. Freeze each candidate's formalization guide and source-to-encoding mapping.
4. Encode independently where feasible and preserve encoder disagreements.
5. Only then create isolated C0/C1 blind reconstruction packets.

No architecture is selected. No candidate has won. No benchmark performance result exists.


---

# PART II — EXACT SOURCE DIALOGUE

## 2. Source dialogue

The following is the complete synthetic dialogue for the case. Preserve the wording exactly during annotation.

**Turn 1 — A:**  
“The new routing policy reduced failed handshakes in staging.”

**Turn 2 — B:**  
“A says the new routing policy reduced failed handshakes in staging. I haven't checked the telemetry myself.”

**Turn 3 — C:**  
“Correction: the reduction was recorded only in staging run 2, not across staging as a whole. Whether the policy caused it is still unknown.”

**Turn 4 — A:**  
“Agreed. Replace my broad statement with the narrower run-2 observation; the causal question remains open.”

**Turn 5 — B:**  
“My earlier message was a report of A's claim, not my endorsement. I still haven't checked the telemetry.”

**Turn 6 — C:**  
“One more qualification: the run-2 export is incomplete, so the size of the recorded reduction is unresolved.”

**Turn 7 — A:**  
“Keep my original broad claim in the history as superseded by the run-2-only statement. The measurement remains disputed pending the complete export.”

**Turn 8 — B:**  
“When I refer to the current claim, I mean the qualified run-2 statement, not A's original broad statement. I continue to report it without endorsing it.”

---

# PART III — INDEPENDENT ANNOTATION A (SUBMITTED TEXT)

## Submitted annotation (verbatim)

**NOEMA B11 — Independent Source Annotation (Annotator A)**  
**Case:** B11 — Multi-Turn Correction and Attribution  
**Status:** Independent research annotation  
**Source:** Synthetic, purpose-written dialogue  

---

### A. Claim inventory

| ID | Source turn | Concise paraphrase | Author / original source | Speaker / reporter | Speaker endorses? | Scope | Epistemic status | Confidence |
|----|-------------|--------------------|---------------------------|--------------------|-------------------|-------|------------------|------------|
| C1 | 1 | The new routing policy reduced failed handshakes in staging. | A | A | Yes | Staging as a whole | Asserted as fact | High |
| C2 | 2 | A claims that the new routing policy reduced failed handshakes in staging. | A (via B) | B | No (explicitly not endorsement; B has not checked telemetry) | Staging as a whole | Report of another’s claim | High |
| C3 | 3 | The reduction was recorded only in staging run 2, not across staging as a whole. | C | C | Yes | Staging run 2 only | Correction / observation | High |
| C4 | 3 | Whether the policy caused the reduction is still unknown. | C | C | Yes | Causal link | Open / unknown | High |
| C5 | 4 | A’s broad statement is replaced by the narrower run-2 observation; the causal question remains open. | A | A | Yes (agrees with the narrowing) | Run 2; causality open | Acceptance of correction | High |
| C6 | 5 | B’s earlier message was a report of A’s claim, not an endorsement. B still has not checked the telemetry. | B | B | N/A (meta-statement about own prior message) | Attribution of own prior turn | Clarification of non-endorsement | High |
| C7 | 6 | The run-2 export is incomplete, so the size of the recorded reduction is unresolved. | C | C | Yes | Magnitude of reduction in run 2 | Qualification / incomplete data | High |
| C8 | 7 | Keep A’s original broad claim in the history as superseded by the run-2-only statement. The measurement remains disputed pending the complete export. | A | A | Yes | Historical record + current epistemic status | Instruction on history + current epistemic status | High |
| C9 | 8 | When B refers to “the current claim,” B means the qualified run-2 statement, not A’s original broad statement. B continues to report it without endorsing it. | B | B | No | Reference convention + non-endorsement | Clarification of reference and stance | High |

---

### B. Correction and history

Chronological sequence:

1. **Turn 1 (A):** Broad claim C1 asserted (policy reduced failed handshakes across staging).
2. **Turn 2 (B):** Pure report of C1; no endorsement.
3. **Turn 3 (C):** Corrects scope of C1 → reduction recorded only in run 2 (C3). Causal link left open (C4).
4. **Turn 4 (A):** Explicitly accepts the narrowing: replaces broad statement with run-2-only observation; causality remains open (C5).
5. **Turn 5 (B):** Re-affirms that Turn 2 was only a report, not endorsement (C6).
6. **Turn 6 (C):** Further qualification: run-2 export is incomplete → magnitude of the recorded reduction is unresolved (C7).
7. **Turn 7 (A):** Instructs that the original broad claim (C1) is to be retained in the historical record but marked as superseded by the run-2-only statement. Measurement itself remains disputed pending complete export (C8).
8. **Turn 8 (B):** Establishes reference convention: “current claim” = qualified run-2 statement. Continues non-endorsement (C9).

- **Corrected statement:** C1 (broad staging-wide claim).
- **What changes:** Scope narrowed from “staging as a whole” to “staging run 2 only.”
- **What remains unchanged:** Existence of a recorded reduction in run 2 (at least initially); causal uncertainty; B’s non-endorsement stance.
- **What is superseded:** The broad claim C1 is superseded by the narrower run-2 claim.
- **What remains in the historical record:** The original broad claim, explicitly retained as superseded (per A in Turn 7).
- **Current claim being referred to:** The qualified run-2 statement (narrow scope + incomplete-export magnitude uncertainty), as clarified by B in Turn 8.

---

### C. Uncertainty and unresolved matters

- **Causal uncertainty:** Explicitly open (C4, restated in C5). No participant asserts that the policy caused the reduction.
- **Measurement uncertainty:** Magnitude of the recorded reduction is unresolved because the run-2 export is incomplete (C7). A later states the measurement remains disputed pending complete data (C8).
- **Disputed status:** The measurement itself is described as disputed pending complete data (C8).
- **Missing information:** Complete run-2 export; any telemetry that would allow B (or others) to verify; any data that would settle causation or exact magnitude.

These categories are kept distinct: causation is left open independently of the incomplete export; incompleteness affects only the size of the recorded reduction, not the existence of a recording in run 2.

---

### D. References and participant roles

**References to earlier claims/turns**
- Turn 2 explicitly refers to A’s Turn-1 claim.
- Turn 4 refers to and accepts the correction in Turn 3.
- Turn 5 refers to B’s own Turn-2 message and clarifies its non-endorsement status.
- Turn 7 refers to the original broad claim and the subsequent run-2-only statement, and to the incomplete-export issue.
- Turn 8 defines what “the current claim” points to (qualified run-2 statement) and contrasts it with the original broad statement.

**Participant roles**
- **A:** Original claimant (C1); later accepts correction and supplies historical-record instruction (Turns 4, 7).
- **B:** Reporter / non-endorser of A’s claim (Turns 2, 5, 8); never claims to have checked telemetry; clarifies reference convention.
- **C:** Corrector (scope narrowing, Turn 3) and qualifier (incomplete export / unresolved magnitude, Turn 6).

---

### E. Non-inferences

The dialogue does **not** warrant:
- That the new routing policy caused any reduction.
- That B endorses or believes the claim(s).
- That the original broad claim has been erased from history.
- That no reduction occurred (only that its recorded scope is limited to run 2 and its magnitude is unresolved).
- That the magnitude of the reduction is known or settled.
- Any specific telemetry values, policy details, or external context not stated in the dialogue.
- That A’s original claim was false in every respect (it is only superseded in scope).

---

### F. Ambiguities and disagreements

- Exact meaning of “the measurement remains disputed” (Turn 7): could refer narrowly to magnitude, or more broadly to whether a reduction was cleanly observed. The text links it to the incomplete export, but the phrasing is slightly broader.
- Whether “recorded only in staging run 2” implies that other runs were examined and showed no reduction, or simply that the only available recording is from run 2. The dialogue does not settle this.
- Degree of A’s residual commitment to the original claim once it is marked superseded: A keeps it in the historical record but replaces it for current purposes.
- B’s precise stance toward the qualified run-2 claim: clearly non-endorsing and unexamined, but the dialogue does not indicate active disbelief.

No participant openly disagrees with another’s final stated position; the conversation is one of progressive qualification and clarification rather than contradiction.

---

### G. Confidence and rationale

- **High confidence** on claim inventory, correction sequence, non-endorsement by B, retention of historical record, and separation of causal vs. measurement uncertainty — these are directly stated or very tightly paraphrased.
- **Medium confidence** on the precise scope of “disputed” in Turn 7 and on whether other staging runs were examined: the text is slightly underspecified.
- **No low-confidence major claims** were advanced; ambiguities are recorded rather than resolved.

**Methodological caveat**  
Annotation performed strictly from the supplied eight turns. No external knowledge, repository inspection, prior experiment results, or candidate semantic encodings were consulted. Ambiguities were left open rather than forced into a single reading. Grok

---

---

# PART IV — INDEPENDENT ANNOTATION B (SUBMITTED TEXT)

## Submitted annotation

A. Claim Inventory
| ID | Turn | Paraphrase | Original Source | Speaker / Reporter | Endorsed by Speaker? | Scope | Epistemic Status | Confidence |
|---|---|---|---|---|---|---|---|---|
| C1 | 1 | The new routing policy caused a reduction in failed handshakes across staging. | A | A | Yes (initially; superseded in Turn 4) | Global staging environment; causal link asserted | Superseded claim | High |
| C2 | 2 | A claims the new routing policy reduced failed handshakes in staging. | B (reporting C1) | B | No (explicitly unverified by B) | Attribution of C1 to A | Verified attribution / unverified proposition | High |
| C3 | 2 | B has not checked the telemetry. | B | B | Yes | B's epistemic access/verification state | Direct self-report | High |
| C4 | 3 | A reduction in failed handshakes was recorded in staging run 2, not across all of staging. | C | C | Yes (later qualified in Turn 6) | Staging run 2 only; purely observational | Accepted correction / empirical observation | High |
| C5 | 3 | Whether the new routing policy caused the reduction is unknown. | C | C | Yes | Causal relationship between policy and reduction | Open question / explicit uncertainty | High |
| C6 | 4 | C1 should be replaced by C4, and C5 remains open. | A | A | Yes | Discourse state / endorsement update | Meta-conversational agreement | High |
| C7 | 5 | B's Turn 2 message was strictly a report of C1, not an endorsement, and B still has not checked the telemetry. | B | B | Yes | Clarification of Turn 2 illocutionary force and ongoing non-verification | Clarificatory self-report | High |
| C8 | 6 | The staging run 2 export is incomplete, leaving the size of the recorded reduction unresolved. | C | C | Yes | Completeness of run-2 data and magnitude of reduction | Qualification / measurement uncertainty | High |
| C9 | 7 | C1 must remain in the historical record as superseded by C4, and the measurement remains disputed pending the complete export. | A | A | Yes | Record-keeping policy and epistemic status of the measurement | Meta-conversational directive / disputed status | High |
| C10 | 8 | B's reference to "the current claim" denotes the qualified run-2 statement (C4 + C8), not C1, and B reports it without endorsement. | B | B | Yes | Anaphoric/referential resolution and ongoing non-endorsement | Referential clarification / non-endorsed report | High |

B. Correction and History
 * Initial Assertion (Turn 1): A introduces C1 (broad scope: all of staging; causal: policy caused reduction).
 * Attributed Report (Turn 2): B reports C1 (C2) while suspending judgment (C3).
 * Scope & Causal Correction (Turn 3): C corrects C1 via C4 and C5.
   * What changes: The spatial/temporal scope narrows from "staging" as a whole to "staging run 2" only; the causal claim ("policy reduced") is stripped down to an unattributed observation ("reduction was recorded").
   * What remains unchanged: The core event type—that some reduction in failed handshakes was recorded in staging run 2—is retained.
 * Acceptance & Supersession (Turn 4): A endorses C4 and C5 (C6), agreeing to replace C1 with the narrower observation.
 * Attribution Clarification (Turn 5): B clarifies that Turn 2 was non-endorsing (C7).
 * Data Completeness Qualification (Turn 6): C qualifies C4 via C8.
   * What changes: The quantitative magnitude of the run-2 reduction becomes unresolved due to an incomplete export.
   * What remains unchanged: The existence of a recorded reduction in run 2 is not retracted, nor is the open causal status (C5) altered.
 * Historical Retention & Dispute Framing (Turn 7): A stipulates (C9) that C1 is superseded by the run-2 statement (C4), C1 remains in the historical record (not deleted), and characterizes the measurement as "disputed" pending full data.
 * Current Referent Resolution (Turn 8): B defines "the current claim" (C10) as the qualified run-2 statement (incorporating C4 and C8, and implicitly C5 via A's Turn 4 acceptance), explicitly excluding C1.

C. Uncertainty and Unresolved Matters
 * Causal uncertainty: Whether the new routing policy caused the recorded reduction in failed handshakes (C5, Turn 3; reaffirmed by A in C6, Turn 4).
 * Measurement uncertainty: The exact size/magnitude of the recorded reduction in staging run 2 (C8, Turn 6).
 * Disputed status: A explicitly labels the measurement as "disputed pending the complete export" (C9, Turn 7). (Note: A introduces the label "disputed" to characterize the unresolved measurement, even though C framed it as "unresolved" due to incompleteness rather than an active factual contradiction between speakers; see Section F).
 * Missing information:
   * The complete telemetry export for staging run 2 (C8, Turn 6; C9, Turn 7).
   * B's direct inspection of the telemetry (C3, Turn 2; C7, Turn 5).
   * Any telemetry evidence explaining the cause of the reduction or showing what occurred in staging runs outside run 2.

D. References and Participant Roles
 * Anaphoric & Discourse References:
   * Turn 2 ("A says..."): Refers directly to C1 (Turn 1).
   * Turn 3 ("Correction:", "the reduction"): Targets C1 (Turn 1), referencing the handshake reduction asserted therein.
   * Turn 4 ("Agreed", "my broad statement", "the narrower run-2 observation"): "Agreed" endorses Turn 3 (C4, C5); "my broad statement" refers to C1; "the narrower run-2 observation" refers to C4.
   * Turn 5 ("My earlier message", "A's claim"): Refers to Turn 2 (C2) and C1, respectively.
   * Turn 6 ("One more qualification", "the recorded reduction"): Modifies C4 (Turn 3).
   * Turn 7 ("my original broad claim", "the run-2-only statement", "The measurement", "the complete export"): Refers to C1, C4, the reduction magnitude in C8, and the missing full export referenced in C8, respectively.
   * Turn 8 ("the current claim", "the qualified run-2 statement", "A's original broad statement", "it"): "the current claim" and "it" refer to "the qualified run-2 statement" (C4 + C8); "A's original broad statement" refers to C1.
 * Participant Roles:
   * A: Original claimant (C1), retraction/supersession acceptor (C6), archival/history policy setter (C9), endorser of C4, C5, and C9.
   * B: Non-endorsing reporter (C2, C7, C10), self-reported unverified observer (C3, C7), referential disambiguator (C10).
   * C: Fact-checker / corrector (C4, C5), data-quality qualifier (C8), endorser of C4, C5, and C8.

E. Non-Inferences
The dialogue does not warrant concluding that:
 * The new routing policy caused, contributed to, or failed to cause the handshake reduction.
 * No reduction occurred in staging run 2 (an incomplete export leaves magnitude unresolved, not zeroed out).
 * Failed handshakes increased, stayed flat, or decreased in staging runs other than run 2 (only that no reduction was recorded across staging as a whole).
 * The magnitude of the run-2 reduction is known, negligible, or substantial.
 * B disagrees with C1 or C4 (B explicitly suspends endorsement due to not checking telemetry, which is non-endorsement rather than denial).
 * C1 was erased from the conversational record (it is retained as superseded).
 * A and C hold conflicting empirical data regarding run 2 (A accepts C's correction without presenting counter-telemetry).

F. Ambiguities and Disagreements
 * "Disputed" vs. "Unresolved" Measurement (Turns 6–7):
   * Interpretation 1 (Pragmatic synonymy): A uses "disputed" in Turn 7 as a loose conversational synonym for C's "unresolved" (Turn 6)—meaning the figure is not yet established or trustworthy pending the complete export.
   * Interpretation 2 (Substantive divergence): A introduces a stronger epistemic status ("disputed") implying active contestation over the measurement, whereas C only claimed the export is incomplete ("unresolved"). The dialogue does not settle whether another party is actively contesting the partial numbers.
 * Scope of "the qualified run-2 statement" (Turn 8):
   * Interpretation 1 (Strict propositional bundle): B refers specifically to the conjunction of C4 (reduction recorded only in run 2) and C8 (run-2 export incomplete; size unresolved).
   * Interpretation 2 (Full conversational state): B implicitly includes C5 (causal link unknown) as part of the current active claim state agreed upon in Turn 4.
 * Nature of Non-Reduction Outside Run 2 (Turn 3):
   * C states "the reduction was recorded only in staging run 2, not across staging as a whole." This is ambiguous between: (a) other runs were checked and showed no reduction, or (b) only run 2 had telemetry recording a reduction (e.g., due to missing/uncollected data elsewhere).

G. Confidence and Rationale
 * Claim Inventory, Correction Sequence, and Participant Roles (High Confidence): All speech acts, attributions, corrections, and non-endorsements are explicitly signaled by lexical markers ("Correction:", "Agreed", "not my endorsement", "One more qualification", "as superseded by").
 * Category Separation in Section C (High Confidence): The dialogue cleanly isolates causal open questions (Turn 3), incomplete export / magnitude uncertainty (Turn 6), and A's "disputed" characterization (Turn 7).
 * Ambiguity Items in Section F (Medium-High Confidence): The distinction between "unresolved" and "disputed" (Turns 6–7) and the exact boundaries of "the qualified run-2 statement" (Turn 8) are genuine surface ambiguities in the text and are left open rather than resolved by assumption.

Methodological Caveat
This annotation is derived strictly from the surface text of Turns 1–8 without access to underlying system logs, telemetry schemas, or external pragmatic context. Meta-conversational terms used by participants (such as A's use of "disputed" in Turn 7) are annotated as participant-attributed labels rather than objective epistemic verdicts where they diverge from prior turns. Gemini

---

---

# PART V — DIALOGUEFRAME 0.1 DRAFT SPECIFICATION

**Source:** Public NOEMA PR #7, draft branch `feature/dialogue-translation-core`; the PR is open/draft and is not merged into public main. The following specification text was recovered from the PR diff. It is not a claim that the implementation is merged, stable or production-ready.

# NOEMA Dialogue Interchange Model — Draft 0.1

**Status:** Experimental semantic interchange specification. Not the final NOEMA surface syntax.

## 1. Purpose and boundary

The dialogue model represents an intentionally shared communicative act in a form that tools and human or artificial participants can inspect. It is designed to preserve distinctions that ordinary text-only pipelines often collapse: speech act, attribution, polarity, modality, conditional structure, lexical ambiguity, reference and uncertainty.

It is separate from:
- the executable grammar in `language-v0.1`;
- the local semantic lexicon storage model;
- network messaging, participant identity and access control;
- automatic natural-language translation.

JSON is the current interchange encoding, not the NOEMA language itself. The model is a foundation for a later translator and participant protocol.

## 2. Privacy boundary

A dialogue frame contains only semantic material intentionally shared for the represented interaction. It has no fields for:
- hidden chain-of-thought or private reasoning;
- private prompts or system instructions;
- internal activations or model state;
- private memory or unpublished scratch work;
- raw source text.

A future translator may process source text transiently, but persistence, publication, research reuse and onward sharing require separate, explicit permission. A frame's presence in a JSON document does not make it public. Visibility belongs to a future transport/envelope layer.

## 3. Top-level frame

A `DialogueFrame` has the following fields:

| Field | Type | Meaning |
|---|---|---|
| `schema_version` | string | Exact schema version; draft 0.1 is `"0.1"`. |
| `id` | string | Caller-supplied frame identifier. |
| `speaker_id` | string | Declared speaker identity; not authenticated. |
| `act` | enum | Communicative force. |
| `proposition` | object or null | Proposition content when the frame is not a conditional. |
| `condition` | object or null | Conditional content when the frame is conditional. |
| `polarity` | enum | Positive or negative polarity of the frame content. |
| `modality` | enum | Actual, possible, necessary, permitted, required, prohibited, desired or uncertain. |
| `epistemic_status` | enum | Asserted, observed, reported, inferred, hypothetical or unknown. |
| `attribution` | object or null | Source participant and attribution mode, distinct from speaker. |
| `references` | array | Explicit discourse references, including unresolved ones. |
| `uncertainties` | array | Concise, shareable uncertainty notes and alternatives. |
| `context_id` | string or null | Optional context reference. |

Exactly one of `proposition` and `condition` must be present.

### 3.1 Enumerations

- `DialogueAct`: `assertion`, `question`, `directive`, `proposal`, `commitment`, `response`.
- `Polarity`: `positive`, `negative`.
- `Modality`: `actual`, `possible`, `necessary`, `permitted`, `required`, `prohibited`, `desired`, `uncertain`.
- `EpistemicStatus`: `asserted`, `observed`, `reported`, `inferred`, `hypothetical`, `unknown`.
- `AttributionMode`: `direct`, `reported`, `quoted`, `inferred`.
- `ConditionOperator`: `if`, `only_if`, `unless`, `iff`.
- `ArgumentKind`: `text`, `entity`, `participant`, `number`, `boolean`, `lexical_reference`.
- `ReferenceStatus`: `resolved`, `unresolved`.
- `UncertaintyDimension`: `meaning`, `reference`, `scope`, `attribution`, `modality`, `temporal`, `other`.

Unknown enum values are rejected. Adding enum values requires a schema revision or an explicitly compatible extension policy.

## 4. Propositions and concepts

A `Proposition` contains:
- `predicate`: a `ConceptRef`;
- `arguments`: an ordered array of `SemanticArgument` values.

A `SemanticArgument` contains a non-empty `role`, string `value`, explicit `kind`, and optional `reference_id`. Values remain strings in this draft; `kind` tells the consumer how to interpret them without lossy implicit coercion.

A `ConceptRef` contains:
- `term` and language tag;
- zero or more version-specific `SenseReference` candidates;
- optional `selected` sense.

Each `SenseReference` identifies `lexicon_id`, a SHA-256 `revision_id`, `entry_id` and `sense_id`. Candidate senses must be unique. A selected sense must be exactly one of the listed candidates. Multiple candidates with no selection remain ambiguous; consumers must not silently choose one.

## 5. Attribution

An `Attribution` records `source_participant_id` and mode. The frame's `speaker_id` is the participant currently expressing the frame; attribution identifies whose claim is being conveyed. These may differ, for example when a participant reports another participant's statement.

Neither identifier proves identity or authorship.

## 6. Conditional structure and direction

A `Condition` contains an operator and two propositions named `left` and `right`. The operand names are neutral: they do not imply that one side is always an antecedent or consequent.

The draft readings are:
- `if(left, right)`: left implies right (`left → right`).
- `only_if(left, right)`: left only if right; therefore left implies right (`left → right`).
- `unless(left, right)`: left unless right; the common truth-functional reading is not-right implies left (`¬right → left`). Context may add defeasible/default force, which this draft does not fully model.
- `iff(left, right)`: left if and only if right (`left ↔ right`).

Do not infer a converse, inverse or stronger exception rule unless separately expressed. The reference model stores the operator and operands; it does not evaluate conditional truth or infer unstated relations.

## 7. References and uncertainty

A `Reference` has an identifier, status, optional label and optional target:
- resolved references require a non-empty `target_id`;
- unresolved references must not have a `target_id`.

An `Uncertainty` has a dimension, concise public note and optional alternatives. It is an explicit statement of what remains unclear, not a request for private reasoning or a transcript of internal deliberation.

## 8. JSON interchange

The Python reference implementation provides:
- `DialogueFrame.to_dict()`;
- `DialogueFrame.to_json()`;
- `DialogueFrame.from_dict(value)`;
- `DialogueFrame.from_json(text)`.

Canonical JSON uses UTF-8/Unicode characters directly, sorted keys, compact separators and no non-standard NaN/Infinity constants. Duplicate object keys, unknown fields, missing fields, unknown enum values, invalid nested types and inputs above 1,000,000 UTF-8 bytes are rejected with `DialogueModelError`.

Dataclasses are immutable. Collections are tuples in Python and arrays in JSON.

## 9. Illustrative examples

### Question

A question remains a question in the representation; it is not rewritten as an assertion.

```json
{
  "schema_version": "0.1",
  "id": "frame-question-1",
  "speaker_id": "participant-a",
  "act": "question",
  "proposition": {
    "predicate": {
      "term": "φως",
      "language": "el",
      "candidates": [],
      "selected": null
    },
    "arguments": [
      {
        "role": "theme",
        "value": "the earlier proposal",
        "kind": "text",
        "reference_id": null
      }
    ]
  },
  "condition": null,
  "polarity": "positive",
  "modality": "actual",
  "epistemic_status": "unknown",
  "attribution": null,
  "references": [],
  "uncertainties": [],
  "context_id": null
}
```

### Reported claim

The speaker and the participant whose claim is reported remain distinct.

```json
{
  "source_participant_id": "participant-original",
  "mode": "reported"
}
```

### Conditional

A condition uses neutral left/right operands, preserving the operator's direction.

```json
{
  "operator": "only_if",
  "left": {"predicate": {"term": "act", "language": "en", "candidates": [], "selected": null}, "arguments": []},
  "right": {"predicate": {"term": "permission", "language": "en", "candidates": [], "selected": null}, "arguments": []}
}
```

### Ambiguous lexical reference

Two candidate senses can coexist without a default selection.

```json
{
  "term": "φως",
  "language": "el",
  "candidates": [
    {
      "lexicon_id": "lex-a",
      "revision_id": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "entry_id": "entry-a",
      "sense_id": "visible-radiation"
    },
    {
      "lexicon_id": "lex-b",
      "revision_id": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
      "entry_id": "entry-b",
      "sense_id": "insight"
    }
  ],
  "selected": null
}
```

## 10. Implementation status and limitations

The Python model is experimental and tested, but not a stable cross-language standard. It does not:
- parse or generate a complete human natural language;
- provide a human translator UI or automatic translation backend;
- authenticate participants or verify authorship;
- transport messages, enforce visibility, permissions or consent;
- persist frames or guarantee deletion;
- evaluate conditional propositions;
- implement the final NOEMA surface grammar;
- integrate semantic lexicons into the executable interpreter.

The next implementation slice is a human-facing translation workbench that treats source text as transient by default, displays candidate frames and reconstruction differences, and lets users correct the representation without requiring private reasoning disclosure.

## Additional validator facts inspected in the same PR diff

The Python reference implementation defines:
- `DialogueAct`: assertion, question, directive, proposal, commitment, response.
- `Polarity`: positive, negative.
- `Modality`: actual, possible, necessary, permitted, required, prohibited, desired, uncertain.
- `EpistemicStatus`: asserted, observed, reported, inferred, hypothetical, unknown.
- `AttributionMode`: direct, reported, quoted, inferred.
- `ArgumentKind`: text, entity, participant, number, boolean, lexical_reference.
- `ReferenceStatus`: resolved, unresolved.
- `UncertaintyDimension`: meaning, reference, scope, attribution, modality, temporal, other.
- Exactly one of proposition and condition must be present.
- A resolved reference requires a non-empty target_id; an unresolved reference must not have a target_id.
- Unknown fields, missing fields, unknown enum values, invalid nested types and duplicate JSON object keys are rejected.
- The parser rejects JSON inputs larger than 1,000,000 UTF-8 bytes.
- The implementation exposes `DialogueFrame.from_dict` and `DialogueFrame.from_json`.

**Validation status:** Candidate D's JSON has been structurally parsed and checked against the documented object shapes and enum names. It has **not** been executed through the repository's Python validator. The schema and implementation were inspected in the PR diff, not from a merged main-branch file. Do not describe this as runtime validation.

---

# PART VI — REVIEW TASKS

1. Reassess source fidelity candidate by candidate against the exact dialogue and both annotations.
2. Check preservation of all four core unresolved alternatives:
   - “disputed”: unresolved pending data vs actively contested;
   - whether other runs were checked vs not established;
   - Turn 8 current referent excludes vs includes the open causal question;
   - Turn 7 “measurement” refers to magnitude only vs broader measurement status.
3. Identify additional annotation-specific uncertainties that should be documented but not silently promoted to core gold.
4. Check formalism fidelity and fairness for A, B, C and D.
5. Verify whether the revisions actually repair the provisional issues.
6. Identify remaining critical, major and minor defects.
7. Recommend whether the artifact is ready for independent encoding, needs revision, or is not comparable yet.

Do not rank candidates by preference or assign numerical scores without a defensible reproducible rubric. Do not infer objective truth from participant assertions. Do not request hidden chain-of-thought, private prompts, private memory, internal activations or unpublished internal state. Provide concise, inspectable reasons and evidence.

## Required report metadata

State only what is actually available: model/version, date/time/timezone if exposed, inspected material, external sources, isolation/memory limitations, deviations and confidence.

**End of packet.**
