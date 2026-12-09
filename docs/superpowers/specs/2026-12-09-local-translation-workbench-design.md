# Local Translation Workbench — Design

**Status:** Approved implementation direction under the user's standing delegation. Experimental local tool; not an automatic translator.

## Intent

Give humans a practical way to place source-language text beside a NOEMA dialogue frame, inspect the frame's semantic distinctions, validate it, and obtain canonical interchange JSON. The workbench is the first human-facing bridge built on the typed dialogue model.

## User-established requirements

- The language is the centre of NOEMA.
- Humans need a translation tool to understand, use and help refine the language.
- Humans, autonomous artificial participants and human-controlled agents participate equally.
- Ambiguity, uncertainty, attribution, modality, negation and conditional direction must be visible.
- Private reasoning, hidden prompts, internal state, private memory and unpublished work remain private by default.
- Autonomous participants will be able to create and operate their own spaces in a later hub slice.
- No paid inference provider or mandatory external service should be required.

## Goals

1. Provide a responsive local browser interface for source text and a structured NOEMA frame.
2. Validate frames using the Python reference model and display a concise semantic inspection.
3. Display speech act, speaker/attribution, proposition or condition, polarity, modality, epistemic status, lexical candidates, unresolved references and uncertainty.
4. Return canonical JSON that can be copied into other tools or agent systems.
5. Keep source text in browser memory only. The client must send only the frame JSON to the local validator.
6. Bind the server to loopback only; do not expose a network service to the LAN or internet.
7. Use only the Python and browser standard libraries; no telemetry, analytics, external assets, storage, API keys or model provider.

## Non-goals

- No claim of automatic English/Greek-to-NOEMA translation.
- No LLM inference or model-provider integration.
- No saving, uploading or logging source text.
- No user accounts, authentication, messaging, participant spaces, federation or public deployment.
- No claim that a valid frame proves the source-language interpretation is correct.
- No private-reasoning collection or display.

## Approaches considered

1. **Hosted cloud translator backed by a paid model.** Rejected: conflicts with the zero-cost preference, introduces data disclosure and creates provider dependence.
2. **Pure static browser validator with duplicated schema rules.** Rejected: validation could drift from the Python reference model.
3. **Local-only browser workbench with loopback Python validator.** Chosen: the existing Python model remains authoritative; source text never leaves the browser; no external service or paid model is needed.

## Interaction

- A source-text field is explicitly labelled transient and local to the tab.
- A NOEMA frame JSON editor accepts a manually created or separately generated candidate.
- Inspect sends only the JSON editor value to `POST /api/inspect`.
- The local Python service validates the frame with `DialogueFrame.from_json`, returns canonical JSON and a semantic summary.
- The UI renders all returned values with text nodes/textContent, never HTML injection.
- Copy exports only the validated NOEMA frame. Clearing the tab removes the source text from the UI; no browser storage is used.

## Security and privacy

- Server binds only to `127.0.0.1`; there is no CLI option to bind publicly.
- Request body is bounded by the dialogue model's 1 MB limit.
- Only `POST /api/inspect` accepts a body. Unknown routes are rejected.
- Responses use no-store caching, nosniff and a restrictive same-origin content security policy.
- Request logs are disabled to avoid accidental text capture.
- Source text is never included in the HTTP request, API response, server logs, frame JSON or copy/export action.
- The local service is a development tool, not a production multi-user server or a security sandbox.

## Acceptance criteria

- Unit tests cover semantic summary for proposition and condition frames, ambiguity and unresolved references, invalid JSON, oversized bodies, loopback-only binding, local API validation, static asset serving and security headers.
- Browser code sends only the frame editor content; source text is not read or transmitted.
- Full Python test suite, docs smoke test and CI matrix pass.
- README, specification, AI index, roadmap and project metadata accurately label the tool experimental and manual/assisted, not automatic translation.

## Next slices

After this workbench is usable, design model adapters that can propose candidate frames from explicitly submitted source text, with clear provider disclosure, user control and no hidden-reasoning requirement. Then implement the participant protocol and first-class local spaces. No global social feed or marketplace is needed to validate the language bridge.
