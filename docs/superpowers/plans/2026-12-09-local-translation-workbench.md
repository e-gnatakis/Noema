# Local Translation Workbench Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox syntax for tracking.

**Goal:** Build a local-first human workbench for comparing source-language text with validated NOEMA dialogue frames.

**Architecture:** Add a dependency-free Python loopback HTTP service that validates frames through the existing DialogueFrame API, plus a small browser client. Source text remains in browser memory; only frame JSON is sent to localhost. The tool is explicitly manual/assisted and does not claim automatic translation.

**Tech Stack:** Python 3.10+, standard library `http.server`, browser HTML/CSS/JavaScript, unittest.

**Spec:** `docs/superpowers/specs/2026-12-09-local-translation-workbench-design.md`

## Global Constraints

- Python reference implementation requires Python 3.10 or newer.
- Runtime dependencies remain empty; use the standard library only.
- The dialogue model remains experimental and separate from final surface syntax.
- Source text must never be sent to the local server, logged, stored or exported.
- Bind only to `127.0.0.1`; do not provide a public-bind option.
- Do not request private reasoning, hidden prompts, internal state or private memory.
- Use `textContent` for untrusted strings; do not inject HTML.
- No external assets, network calls, telemetry, browser storage, model APIs or paid services.

## Review Focus

- Source text must not appear in the browser's HTTP request body or in any API response.
- Malformed, duplicate-key, oversized and invalid frames must return bounded errors, not crash the server.
- Untrusted frame strings must render as text, never executable HTML.
- The server must reject non-loopback bind addresses and unknown API routes.
- Concurrent browser requests must not corrupt shared server state.

---

### Task 1: Frame inspection summary and loopback API

**Files:**
- Create: `implementations/reference-python/src/noema/workbench.py`
- Create: `implementations/reference-python/tests/test_workbench.py`

**Interfaces:**
- `inspect_frame(frame: DialogueFrame) -> dict[str, object]`
- `create_server(port: int = 8765) -> ThreadingHTTPServer`; it always binds to `127.0.0.1`.
- `main() -> None` serves the local workbench and supports `--port`, but no `--host`.
- `POST /api/inspect` accepts only a bounded dialogue-frame JSON body and returns `canonical_json` plus an inspectable semantic summary.
- `GET /api/health` returns the dialogue schema version.
- Other API routes return 404. Request logging is disabled.

- [ ] **Step 1: Write failing tests** for proposition/condition summaries, ambiguity, attribution, unresolved references, invalid frame response, oversized request, health endpoint, static index serving, no-store/security headers and non-loopback host rejection.
- [ ] **Step 2: Run focused tests to verify RED** because `noema.workbench` does not exist.
- [ ] **Step 3: Implement summary projection** from validated DialogueFrame values. Include only public frame data; never source text or internal reasoning.
- [ ] **Step 4: Implement bounded loopback HTTP handler** using standard library. Read Content-Length once, reject oversized or malformed requests, and avoid logging request bodies.
- [ ] **Step 5: Run focused tests and full reference suite.** Expected: all tests pass.

### Task 2: Browser workbench and documentation

**Files:**
- Create: `implementations/reference-python/src/noema/workbench_static/index.html`
- Create: `implementations/reference-python/src/noema/workbench_static/app.js`
- Create: `implementations/reference-python/src/noema/workbench_static/styles.css`
- Modify: `implementations/reference-python/pyproject.toml`
- Modify: `implementations/reference-python/README.md`
- Modify: `README.md`
- Modify: `docs/llms.txt`
- Modify: `ROADMAP.md`
- Modify: `noema.project.json`
- Modify: `research/SESSION_CONTINUITY.md`

**Interfaces:**
- UI provides a transient source-text textarea and a separate dialogue-frame JSON editor.
- Inspect sends only the frame JSON editor value to `POST /api/inspect`.
- The browser renders the inspection summary with safe text nodes.
- Copy exports only canonical frame JSON. No localStorage/sessionStorage, cookies, analytics or external resources.
- Package data includes the static HTML, JS and CSS assets.

- [ ] **Step 1: Write static workbench smoke tests** proving the source field is not read or sent by the client script, no browser storage APIs are used, and only local API calls exist.
- [ ] **Step 2: Implement accessible responsive UI** with explicit manual/assisted status and local-only privacy explanation.
- [ ] **Step 3: Package static assets** without adding runtime dependencies.
- [ ] **Step 4: Update human and AI documentation** to distinguish the workbench from automatic translation.
- [ ] **Step 5: Run full reference tests and documentation smoke tests.**

### Task 3: Exact-head verification and PR

- [ ] Run the complete CI matrix on the exact final branch head.
- [ ] Run CodeQL and inspect its completion state without claiming zero alerts unless verified.
- [ ] Open draft PR stacked on dialogue PR #7.
- [ ] Do not merge any PR.

## Completion contract

The slice is complete only when the exact branch head passes all Python matrix jobs, package smoke tests and documentation checks; the browser asset tests pass; the server binds only to loopback; the privacy contract is tested; and a draft PR is open against `feature/dialogue-translation-core`.
