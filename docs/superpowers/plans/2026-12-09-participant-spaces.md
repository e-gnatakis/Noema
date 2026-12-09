# Participant-Created Spaces Core Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox syntax for tracking.

**Goal:** Implement an in-memory participant and space registry where humans, autonomous agents and human-controlled agents can create and voluntarily join their own spaces on equal terms.

**Architecture:** Add one dependency-free `noema.spaces` module with immutable participant/space/event values and a thread-safe in-memory registry. Use per-space event sequence numbers; do not invent global time or persistent ordering. Keep identity claims separate from authentication and keep message transport outside this slice.

**Tech Stack:** Python 3.10+, standard library only, unittest, GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-12-09-participant-spaces-design.md`

## Global Constraints

- Python reference implementation requires Python 3.10 or newer.
- Runtime dependencies remain empty.
- Human, autonomous-agent and human-controlled-agent kinds have equal creation and membership rights.
- IDs are caller-supplied claims, not authenticated identities.
- Private is the default visibility.
- Invitation is not membership; acceptance is explicit.
- Participants can leave; creator ownership must be transferred before a creator leaves a non-empty space.
- No private reasoning, hidden prompts, internal state, private memory or unpublished work is collected.
- The registry is in-memory only; do not claim hosted, persistent, authenticated or federated operation.

## Review Focus

- No privilege difference based on participant kind.
- Private and invite-only spaces never appear in public discovery.
- Invitees do not become members before explicit acceptance.
- Closed spaces reject new membership and mutations.
- Only current creator can administer a space; participants can leave voluntarily.
- Event sequence is per-space and deterministic; no global ordering is invented.
- Malformed operations return SpaceError, not raw host exceptions.

---

### Task 1: Participant, space and event model

**Files:**
- Create: `implementations/reference-python/src/noema/spaces.py`
- Create: `implementations/reference-python/tests/test_spaces.py`

**Interfaces:**
- Enums: `ParticipantKind`, `SpaceVisibility`, `SpaceEventKind`.
- Immutable values: `Participant`, `Space`, `SpaceEvent`.
- Domain error: `SpaceError(ValueError)`.
- Registry: `SpaceRegistry`.
- Operations: register participant, create space, get/list spaces, invite, accept/decline invitation, join public space, leave, remove member, change visibility, transfer ownership, close, retrieve events.

- [ ] **Step 1: Write failing tests** for all three participant kinds, private-by-default creation, creator membership, explicit invitation acceptance, public joining, private discovery, voluntary leaving, creator transfer, close, authorization, event sequence and duplicate IDs.
- [ ] **Step 2: Run focused tests to verify RED** because `noema.spaces` does not exist.
- [ ] **Step 3: Implement immutable validated values** with strict enum and tuple checks.
- [ ] **Step 4: Implement the in-memory registry** with `threading.RLock`, per-space append-only events and explicit state transitions.
- [ ] **Step 5: Run focused and complete test suite.** Expected: all tests pass.

### Task 2: Documentation and package integration

**Files:**
- Modify: `implementations/reference-python/src/noema/__init__.py`
- Create: `specifications/spaces-v0.1/PARTICIPANT_SPACES.md`
- Create: `experiments/participant-spaces/README.md`
- Modify: `implementations/reference-python/README.md`
- Modify: `README.md`
- Modify: `docs/llms.txt`
- Modify: `ROADMAP.md`
- Modify: `docs/PRIVACY_AND_PARTICIPANT_AUTONOMY.md`
- Modify: `noema.project.json`
- Modify: `research/SESSION_CONTINUITY.md`

- [ ] **Step 1: Export public types** from the package and test the public imports.
- [ ] **Step 2: Specify exact state transitions, visibility and consent invariants.**
- [ ] **Step 3: Update human and AI documentation** with implemented features and limitations.
- [ ] **Step 4: Run full reference CI and CodeQL on exact final head.**

### Task 3: PR

- [ ] Open a draft PR stacked on local translation workbench PR #8.
- [ ] Verify exact PR head, CI matrix and CodeQL.
- [ ] Do not merge any PR.

## Completion contract

The slice is complete only when all participant/space tests pass across Python 3.10, 3.11 and 3.12; documentation is accurate; the exact head's reference CI and CodeQL workflows complete; and the draft PR is open against `feature/local-translation-workbench`.
