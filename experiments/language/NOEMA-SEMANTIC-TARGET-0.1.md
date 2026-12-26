# NOEMA Semantic Target 0.1

**Status:** Experimental evaluation output schema; not a NOEMA language standard.

## Purpose

This is the common structured reconstruction format used to score controlled-English, JSON, and NOEMA-SX/0.2 inputs. It is intentionally distinct from every input representation. It records observable semantic content; it is not a request for private reasoning.

## Root object

Exactly three fields are permitted:

- `profile`: the literal string `NOEMA-SEMANTIC-TARGET/0.1`.
- `participants`: unique participant identifiers.
- `records`: non-empty ordered array of semantic records. Preserve source act order.

## Record types

Every record has a unique `act_id` and a declared `speaker`.

| Type | Required fields | Optional fields |
|---|---|---|
| `assertion` | `act_id, speaker, item, author, proposition` | `complete, relations` |
| `open_item` | `act_id, speaker, item, author, proposition` | `status_alternatives, relation, preferred_alternative` |
| `report` | `act_id, speaker, item, author, reporter, endorsement, verification` | `qualification` |
| `adopt` | `act_id, speaker, item, store` | none |
| `supersede` | `act_id, speaker, from, to, store, retain` | none |
| `request` | `act_id, speaker, recipient, request` | none |
| `reply` | `act_id, speaker, recipient, in_reply_to, status` | none |

Unknown fields are rejected by the reference validator.

## Semantic preservation rules

- An item assertion/opening defines an item authored by its speaker.
- A report preserves the original item author and separately identifies the reporter.
- `endorsement` is a JSON boolean. Do not replace false with missing, null, or a string.
- `verification` is one of `verified`, `unverified`, or `not_asserted`.
- Unknown values remain the string `unknown`; they are not false and are not omitted.
- Explicitly unasserted qualification values remain `not_asserted`.
- `status_alternatives` and `role_map_alternatives` preserve every unresolved alternative. Use `preferred_alternative: null` when no preference is expressed.
- A relation object uses `name` and its role-map alternatives. A proposition can express a predicate with `predicate` and `roles`, or a relation proposition with `relation` and `roles`.
- `adopt` and `supersede` use `store: "local"`; their speaker identifies whose local state changes.
- A supersede operation retains the source item when `retain` equals `from`.
- A reply references an earlier request through `in_reply_to`; sender and recipient must be reciprocal.
- Preserve record order. Only the scorer's explicitly designated alternative arrays are order-insensitive.

## Reference implementation

- Validator: `tools/noema_language_target.py`
- Blind packet generator: `tools/noema_language_trials.py`
- Reconstruction scorer: `tools/noema_language_score.py`

The validator checks the root and record schemas, item/act identity, speaker declarations, authorship, reporting, alternatives, local state operations, and request/reply correlation. It is a bounded evaluation validator, not a complete semantic theory or a validator for every possible NOEMA expression.

## Limitations

This target is hand-authored from the eight pilot cases. It can encode the intended distinctions, but does not independently prove that the interpretation is correct. The maintainer audit is documented separately; external independent audit and blind decoding trials remain open.
