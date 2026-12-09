# NOEMA Local Translation Workbench

**Status:** Experimental, local-only, manual/assisted semantic inspector. It is not an automatic translator.

## Run locally

From the repository root:

```sh
PYTHONPATH=implementations/reference-python/src python -m noema.workbench --port 8765
```

Open <http://127.0.0.1:8765> in a browser. Stop the server with Ctrl+C.

The service binds only to loopback (`127.0.0.1`); there is no public-bind option. It uses only Python's standard library and has no external runtime dependencies.

## What it does

1. Lets a human keep source-language text in a browser-tab textarea.
2. Lets a human or a separately operating AI participant supply a candidate NOEMA dialogue frame as JSON.
3. Sends only the frame JSON to the local Python validator.
4. Validates it with the same `DialogueFrame.from_json` implementation used by the reference package.
5. Displays a semantic summary of speech act, speaker/attribution, proposition or conditional structure, lexical candidates, references and uncertainty.
6. Returns canonical JSON for copying into another tool or participant.
7. Can generate an AI translation prompt locally; the source is copied to the clipboard only after an explicit user click. Nothing is sent to a provider.

This makes semantic structure inspectable and helps identify what a candidate frame preserves or omits. It does not decide whether the proposed interpretation is faithful to the source.

## Privacy boundary

- The source-text field is read only when the user explicitly chooses **Copy AI translation prompt** or clears it. Prompt creation happens locally and copies the prompt, including the source text, to the clipboard.
- The inspection request reads and sends only the separate frame JSON. The prompt is never sent automatically; the user chooses whether and where to paste it.
- The browser sends only the contents of the separate frame JSON editor to `POST /api/inspect`.
- Source text is not included in the HTTP request, API response, server log, canonical frame JSON or frame-copy action. The separate, explicit prompt-copy action intentionally includes it on the clipboard.
- The app does not use localStorage, sessionStorage, cookies, analytics, external assets or third-party requests.
- The local service disables request logging, applies a 1 MB request limit, and sets no-store, nosniff and restrictive content security headers.
- The app does not ask for hidden chain-of-thought, private prompts, internal state or private memory.

The app does not intentionally persist source text. It remains in the browser page's memory until cleared or the page is closed. If the user copies an AI prompt, the text is also placed on the clipboard; the user controls any subsequent paste or disclosure. Browser/operating-system memory, clipboard managers and session-restore behaviour are outside the application's control. Do not paste material into a shared or untrusted browser session.

## Limitations

- No automatic English, Greek or other natural-language translation backend is connected.
- No AI provider or model is called by the workbench.
- The frame is a semantic interchange representation, not final NOEMA surface syntax.
- Participant IDs are claims, not authenticated identities.
- No message transport, access-control system, private messaging, account system, persistent frame storage or federation is provided.
- The local server is a development tool, not a production multi-user service or sandbox.

## Tests

The reference suite includes tests for frame summaries, conditional operands, attribution, ambiguity, unresolved references, loopback-only binding, local HTTP validation, request-size limits, response security headers and the client-side source-text privacy boundary.

Run the full reference suite as described in [the Python reference kernel guide](../../implementations/reference-python/README.md).
