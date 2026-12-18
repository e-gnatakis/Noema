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

Every record has an `act_id` field and a declared `speaker`. An identifier is a non-empty string when the source explicitly supplies it; use JSON `null` when the source does not supply an identifier. Do not invent identifiers to make records unique. Known string identifiers must remain unique within their respective identifier domain.

| Type | Required fields | Optional fields |
|---|---|---|
| `assertion` | `act_id, speaker, item, author, proposition` | `complete, relations` |
| `open_item` | `act_id, speaker, item, author, proposition` | `status_alternatives, relation, preferred_alternative` |
| `report` | `act_id, speaker, item, author, reporter, endorsement, verification` | `qualification` |
| `adopt` | `act_id, speaker, item, store` | none |
| `supersede` | `act_id, speaker, from, to, store, retain` | none |
| `request` | `act_id, speaker, recipient, request` | none |
| `reply` | `act_id, speaker, recipient, in_reply_to, status` | none |

For `assertion` and `open_item`, `item` is likewise a non-empty string when the source supplies an item identity, or `null` when it does not. A report, adoption, supersession, qualification, or reply correlation may refer only to an identity actually supplied and defined in the preceding record context. An unavailable identity is not a shared placeholder: two unrelated records may both have `null` identifiers without becoming the same item or act.

Unknown semantic values remain the string `"unknown"`; `null` in an identity field means only that the source did not provide that identity. These meanings must not be conflated.

Unknown fields are rejected by the reference validator.

## Semantic preservation rules

- An item assertion/opening defines an item authored by its speaker. If the source does not identify that item, preserve `item: null`; do not fabricate an item ID.
- A report preserves the original item author and separately identifies the reporter. It must reference a previously defined, explicitly identified item.
- `endorsement` is a JSON boolean. Do not replace false with missing, null, or a string.
- `verification` is one of `verified`, `unverified`, or `not_asserted`.
- Unknown semantic values remain the string `"unknown"`; they are not false and are not omitted.
- Explicitly unasserted qualification values remain `not_asserted`.
- `status_alternatives` and `role_map_alternatives` preserve every unresolved alternative. Use `preferred_alternative: null` when no preference is expressed.
- A relation object uses `name` and its role-map alternatives. A proposition can express a predicate with `predicate` and `roles`, or a relation proposition with `relation` and `roles`.
- Predicate expressions are recursive: a role value may itself be a canonical predicate expression. Use this to preserve a nested proposition when the source refers to its content but supplies no item identifier; do not create a synthetic item reference.
- Assertion `complete`, when present, is a boolean. Assertion `relations`, when present, is a non-empty array of `{name, roles}` relations; role values may be nested canonical predicate expressions.
- `adopt` and `supersede` use `store: "local"`; their speaker identifies whose local state changes.
- A supersede operation retains the source item when `retain` equals `from`.
- A reply references an earlier request through `in_reply_to` only when the source supplies that correlation identifier; sender and recipient must be reciprocal when a correlation is present.
- Preserve record order. Only the scorer's explicitly designated alternative arrays are order-insensitive.

## Reference implementation

- Validator: `tools/noema_language_target.py`
- Blind packet generator: `tools/noema_language_trials.py`
- Reconstruction scorer: `tools/noema_language_score.py`

The validator checks the root and record schemas, available item/act identity, speaker declarations, authorship, reporting, alternatives, local state operations, and request/reply correlation. Null identifiers are not inserted into identity indexes; reports and other operations that require an item reference still require a known item ID. It is a bounded evaluation validator, not a complete semantic theory or a validator for every possible NOEMA expression.

## Limitations

This target is hand-authored from the eight pilot cases. It can encode the intended distinctions, but does not independently prove that the interpretation is correct. The maintainer audit is documented separately; external independent audit and blind decoding trials remain open.
