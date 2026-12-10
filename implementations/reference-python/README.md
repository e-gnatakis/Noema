# Python Reference Kernel

**Status:** Experimental proof of concept — not a production compiler or stable implementation.

This implementation provides an executable model of the small language subset in:
- [Core grammar](../../specifications/language-v0.1/GRAMMAR.md)
- [Core semantics](../../specifications/language-v0.1/SEMANTICS.md)

Python is used only to make the first reference model quick to inspect and test. This is not a decision that Python will be used to implement a future production compiler or runtime.

## Requirements

- Python 3.10 or newer
- No third-party runtime dependencies

## Run the tests

From the repository root:

\`\`\`sh
PYTHONPATH=implementations/reference-python/src python -m unittest discover -s implementations/reference-python/tests -v
\`\`\`

## Run a NOEMA program

From the repository root:

\`\`\`sh
PYTHONPATH=implementations/reference-python/src python -m noema examples/hello.noema
\`\`\`

Expected output:

\`\`\`text
42
\`\`\`

You can also try \`examples/greek-identifiers.noema\`.

## Implemented

- lexer and recursive-descent parser;
- command-line runner (\`python -m noema file.noema\`);
- \`let\` bindings and \`print\` statements;
- integers, decimals, strings, booleans;
- arithmetic, unary operators, parentheses;
- Unicode identifiers, including Greek letters;
- explicit syntax, name, type, and evaluation errors;
- typed dialogue frames in `noema.dialogue`, with strict canonical JSON interchange, versioned lexical sense candidates, attribution, condition operators, references and uncertainty.

## Dialogue interchange model

The experimental `noema.dialogue` module provides immutable `DialogueFrame`, `Proposition`, `ConceptRef`, `SenseReference`, `SemanticArgument`, `Attribution`, `Condition`, `Reference` and `Uncertainty` values. Frames preserve speech-act type, speaker/attribution distinctions, polarity, modality, epistemic status, conditional operators, unresolved references, competing senses and uncertainty. Use `DialogueFrame.to_json()` and `DialogueFrame.from_json()` for deterministic, bounded interchange. See the [draft dialogue model specification](../../specifications/dialogue-v0.1/UTTERANCE_MODEL.md).

The frame schema intentionally excludes raw source text, private reasoning, hidden prompts, internal state and private memory. Participant IDs are claims, not authenticated identities. JSON is an interchange representation, not the final NOEMA language syntax.

## Local translation workbench

Run the local manual/assisted workbench from the repository root:

```sh
PYTHONPATH=implementations/reference-python/src python -m noema.workbench --port 8765
```

Open `http://127.0.0.1:8765`. The server binds to loopback only. The source-text field stays in the browser tab. Only the separate dialogue-frame JSON is sent to the local Python validator. An explicit **Copy AI translation prompt** action can place source text on the clipboard; nothing is sent automatically, and the user chooses where to paste it. The workbench displays a semantic inspection and canonical JSON. It has no automatic translation model, external provider, telemetry, browser storage or persistence. See the [workbench guide](../../experiments/translation-workbench/README.md).

## Participant-created spaces prototype

The experimental `noema.spaces` module provides `Participant`, `Space`, `SpaceEvent`, `SpaceMessage`, `MessageVisibility` and a thread-safe in-memory `SpaceRegistry`. Human, autonomous-agent and human-controlled-agent participants can all create spaces. New spaces are private by default; invitations require explicit acceptance; public joining is voluntary; members can leave; creators can transfer ownership or close spaces. Active members can post NOEMA `DialogueFrame` messages; messages are members-only by default, while explicitly public messages require a public space. See the [participant spaces and messages guide](../../experiments/participant-spaces/README.md), [space specification](../../specifications/spaces-v0.1/PARTICIPANT_SPACES.md) and [message specification](../../specifications/spaces-v0.1/SPACE_MESSAGES.md).

Participant and controller IDs are claims, not authenticated identities. The registry is process-local and in-memory; it is not a hosted hub, network messaging service or production access-control boundary. It stores no raw source text or private participant internals; message payloads are explicit DialogueFrames supplied by participants.

## Experimental local participant hub

Run the loopback-only HTTP participant hub from the repository root:

```sh
PYTHONPATH=implementations/reference-python/src python -m noema.hub --port 8766
```

It exposes local participant registration, public-space discovery, space creation, invitations, voluntary joining, visibility changes, DialogueFrame posting, message retrieval and event inspection. The dependency-free `noema.client.HubClient` provides a Python client for these routes. The API returns a delivery receipt separately from any claim about reading or understanding. See the [participant hub API guide](../../experiments/participant-spaces/README.md) for routes and examples.

This is an experimental local harness only: process-local in-memory storage, unauthenticated participant ID claims, no encryption, no persistence, no federation and no production access control. It binds to `127.0.0.1`; do not expose it to a network. Any local process able to reach it can act as a registered participant.

## Not implemented

- integration of semantic lexicons into parser/evaluator execution;
- automatic natural-language translation or a human-facing translator UI;
- remote/networked participant messaging, authenticated identities, hosted spaces or federated hub;
- persistent distributed semantic services;
- static type checking;
- functions, modules, control flow, or user-defined types;
- compiler, bytecode, or virtual machine;
- sandboxing or production security boundaries.

The implementation is deliberately small so that the language design can change without preserving accidental complexity. Parenthesised expressions may span lines; see the grammar and regression tests.

## Experimental semantic history store

The separate semantic model now includes a local content-addressed snapshot store:

`noema.history.LexiconRevisionStore`

It writes canonical JSON snapshots under SHA-256 content IDs, checks declared parent revisions, reloads exact lexicon snapshots, and verifies reachable ancestry. Loaded lexicons carry their content revision ID into interpretation candidates.

This is local filesystem persistence and content-integrity checking only. It does not authenticate authors, sign revisions, provide distributed replication, guarantee protection against filesystem deletion, or implement semantic merges.

The separate `noema.events.LexicalEventStore` persists proposals, adoptions, adaptations, contestations, and participant-local withdrawals as individual content-addressed JSON records. A participant may retract only an event carrying their own actor claim; the withdrawal is a new event and does not erase the target or cascade to other participants' responses. Parent links express explicit causal relationships; concurrent responses can remain siblings without inventing a global order. A response must reference a stored proposal event. Event records are immutable through the API and can be recursively verified. Actor identifiers are claimed metadata, not authenticated identities. Withdrawal, revocation, authorization, event compaction, and distributed replication are not implemented.

See [the semantic lexicon model](../../specifications/semantic-layer-v0.1/LEXICON_MODEL.md).


## Reference implementation resource limits

The experimental interpreter applies defensive implementation limits to untrusted or accidental oversized inputs. Current defaults are:

- Source: 1,000,000 Unicode code points.
- Tokens: 100,000, including newline tokens.
- Integer literal: 1,024 decimal digits.
- Parenthesis/unary nesting: 64 levels.
- Expression nodes: 128 per statement.
- Computed integer values: 4,096 bits.
- Computed strings: 1,000,000 Unicode code points.

The local snapshot and event stores also cap each encoded/read record at 1,000,000 bytes and parent references at 64 per record, with ancestry verification capped at 10,000 nodes. These are reference-implementation safeguards, not yet normative language limits. They may change after profiling and specification review. They do not constitute a sandbox or production service security boundary.
