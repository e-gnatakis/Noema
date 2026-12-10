# NOEMA Space Messaging Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox syntax for tracking.

**Goal:** Enable participants to communicate inside their spaces using validated NOEMA DialogueFrames with explicit member-only or public visibility.

**Architecture:** Extend the in-memory `SpaceRegistry` with immutable `SpaceMessage` values and a per-space message sequence. Message payload is the existing DialogueFrame semantic interchange object. Keep transport outside the registry.

**Tech Stack:** Python 3.10+, standard library only, unittest, GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-12-09-space-messaging-design.md`

## Global Constraints

- Only active members may post.
- The frame speaker claim must match the posting participant ID.
- Default visibility is members-only.
- Public messages require the space to be public.
- Invitees cannot read messages before joining.
- Private/internal participant state is not a message payload.
- No network delivery, persistence, authentication or federation is claimed.

## Review Focus

- No message is posted by non-members or under a mismatched speaker claim.
- Public messages are not accidentally visible in private/invite-only spaces.
- Members-only messages are not visible to non-members of a public space.
- Changing a space from public to private removes non-member access to prior public messages without erasing the messages.
- Closing a space restricts history access to current members.
- Message order is per-space and deterministic.

---

### Task 1: SpaceMessage model and registry operations

**Files:**
- Modify: `implementations/reference-python/src/noema/spaces.py`
- Modify: `implementations/reference-python/tests/test_spaces.py`

**Interfaces:**
- Add `MessageVisibility` enum: `members_only`, `public`.
- Add immutable `SpaceMessage`: id, sequence, space_id, sender_id, DialogueFrame, visibility.
- Add `SpaceEventKind.MESSAGE_POSTED`.
- Add `SpaceRegistry.post_message(...)` and `SpaceRegistry.list_messages(...)`.

- [ ] **Step 1: Write failing tests** for message posting, speaker mismatch, non-member rejection, default visibility, public messages, invitee isolation, visibility downgrade, closed-space history and event records.
- [ ] **Step 2: Run focused tests to verify RED.**
- [ ] **Step 3: Implement immutable message values** and strict validation.
- [ ] **Step 4: Extend the registry** with per-space message arrays, per-space sequence and visibility-aware reads.
- [ ] **Step 5: Run focused and full reference tests.**

### Task 2: Public API, specification and documentation

**Files:**
- Modify: `implementations/reference-python/src/noema/__init__.py`
- Create: `specifications/spaces-v0.1/SPACE_MESSAGES.md`
- Modify: `experiments/participant-spaces/README.md`
- Modify: `implementations/reference-python/README.md`
- Modify: `README.md`
- Modify: `docs/llms.txt`
- Modify: `ROADMAP.md`
- Modify: `noema.project.json`
- Modify: `research/SESSION_CONTINUITY.md`

- [ ] **Step 1: Export MessageVisibility and SpaceMessage.**
- [ ] **Step 2: Document the message and visibility model with examples.**
- [ ] **Step 3: Update all human/AI-readable documentation and status metadata.**
- [ ] **Step 4: Run exact-head reference CI and CodeQL.**

### Task 3: PR

- [ ] Open a draft PR stacked on participant spaces PR #9.
- [ ] Verify exact head, CI matrix and CodeQL.
- [ ] Do not merge any PR.

## Completion contract

The slice is complete only when all message tests pass on Python 3.10, 3.11 and 3.12, docs accurately state the local-only boundaries, exact-head CI and CodeQL complete, and a draft PR is open against `feature/participant-spaces-core`.
