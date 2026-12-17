# Run 002 — internal semantic adjudication 001

**Status:** Maintainer-authored working adjudication. Not independent review, not frozen gold, and not approval for blind trials.

## Established for this pilot

### 1. Event description is not proposition content

The experimental target distinguishes:
- `proposition`: truth-apt content;
- `event_description`: an occurrence description satisfying proposition content;
- `observation_act_description`: an observer and an observed event description, with an independent optional scope.

The SX pilot expresses these distinctions using experimental constructors:
- `event(content=...)`;
- `participant(id=...)`;
- `observe(observer=..., event=..., scope=...)`.

These are only in `run002_experimental_lexicon.json`. They do not modify public SX/0.2 or `net_ops_02`.

### 2. A1/A2 causal contrast

A1's causal source is an event description. A2's causal source is an observation-act description. The observer is explicit in A2. The effect is an `event_description` satisfying `alarm(type=alarm_z)`: `alarm_z` names the alarm category, while the effect itself is an event description without a persistent event ID. A1 and A2 share this exact effect.

### 3. B1/B2 scope contrast

The reduction-event scope belongs inside the event description. The observation scope belongs to the observation-act description. They must not be flattened or exchanged.

### 4. C1/C2 identity contrast

C1's magnitude theme is the explicitly supplied item reference `i1`. C2's magnitude theme is an event description with no item ID. The revised English avoids “that decrease” and does not assert cross-record co-reference. Identical event descriptions are not treated as guaranteed same-event references.

### 5. D1/D2 epistemic and identity contrast

D1 and D2 use the same source-provided item reference `i1` to the same `rp_new` decrease. D1 assigns magnitude `unknown`; D2 assigns a finite quantity of 3 with opaque unit label `units`. Only the value changes. The unit is not standardized and no dimensional inference is allowed.

### 6. E1/E2 record-state contrast

E1 is an assertion with `complete: false`: the record is incomplete while its proposition is asserted. E2 is a separate open item with both Boolean truth alternatives and no preferred alternative. Both carry the exact same proposition, `ran(experiment=e, run=r2)`; the contrast is the communicative/item state, not the underlying proposition. The Run 002 SX form uses the `OPEN` operation and experimental `open_truth` relation. It encodes both truth alternatives with `(alt true false)` and explicitly encodes no preferred alternative with `preferred not_asserted`.

## Identifier discipline

- The revised English cases explicitly supply every semantic item ID used by SX (`i1`, `i2`).
- These item IDs identify assertion/open-item records, not event occurrences.
- Event descriptions never receive synthetic IDs.
- The SX frame syntax requires local act labels such as `a1`; these are serialization handles only. Since the source did not supply act IDs, the semantic target preserves `act_id: null`.

## Candidate target status

Ten candidate targets are in `gold-target-candidates-draft.json`, validated by the isolated `NOEMA-RUN-002-SEMANTIC-TARGET/0.1` validator. The file remains explicitly marked `draft_not_frozen`.

This versioned target is intentionally separate from `NOEMA-SEMANTIC-TARGET/0.1`, whose current schema does not preserve every Run 002 distinction. No public target schema, scorer, parser, or lexicon has been modified.

## Remaining questions before gold freeze

1. **E2 semantics:** the current working interpretation is that `OPEN` creates an unresolved item and `open_truth(subject, value=(alt true false), preferred=not_asserted)` annotates the truth alternatives of its proposition. This is metadata about the open item's epistemic state, not a second asserted proposition. The interpretation still needs adversarial internal review.
2. **Alarm type ontology:** `alarm_z` is currently an opaque category label. The pilot does not define the internal taxonomy or physical realization of that category.
3. **Quantity vocabulary:** `units` remains an opaque placeholder. The pilot measures semantic distinction, not physical dimensionality.
4. **Event ontology:** the experiment intentionally leaves event token identity unresolved. It does not claim that a predicate extension is a metaphysical event theory.

## A-pair effect correction

The initial A1/A2 target treated `alarm_z` itself as the causal effect, although the controlled English describes an alarm occurrence of that type. A1/A2 now use the same event description `event(alarm(type=alarm_z))` as the effect. The `alarm_z` label is the event's category, not the event token; no event ID is fabricated. A regression test checks that both SX fixtures encode the same alarm event effect.

## D-pair confound correction

The initial D2 draft changed both the magnitude value and the theme's identity form, confounding the intended comparison. D1/D2 now keep the same prior item reference `i1` and the same base proposition (`reduce(theme=rp_new)`); only the magnitude changes from `unknown` to `quantity(3, units)`. C1/C2 remains the separate item-reference-versus-event-description contrast.

## E-case predicate correction

The earlier `experiment(id, run)` expression named the experiment and run but did not explicitly predicate that the experiment ran. E1 and E2 now use the same explicit proposition `ran(experiment=e, run=r2)`. The SX fixture uses `(pred ran (experiment e) (run r2))`, and the target validator requires the `ran` predicate with both roles. A regression test compares E1's asserted proposition with E2's `open_truth.subject` for exact structural identity.

## Gate

Do not freeze gold targets, generate blind packets, or run external decoders until the remaining questions are resolved and the target mappings are independently checked against the revised source cases. Structural and lexical CI success is necessary but not sufficient.
