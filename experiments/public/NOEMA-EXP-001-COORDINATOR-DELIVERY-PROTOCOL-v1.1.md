# NOEMA EXP-001 — Coordinator delivery protocol v1.1

## Purpose

This document replaces the earlier link-dependent reviewer workflow. It makes each condition independently deliverable as a single paste-ready packet.

## Files

Give a reviewer exactly one of these standalone packets in a genuinely new chat:

- C0: [NOEMA-EXP-001-REVIEWER-PACKET-C0.md](./NOEMA-EXP-001-REVIEWER-PACKET-C0.md)
- C1: [NOEMA-EXP-001-REVIEWER-PACKET-C1.md](./NOEMA-EXP-001-REVIEWER-PACKET-C1.md)
- C2: [NOEMA-EXP-001-REVIEWER-PACKET-C2.md](./NOEMA-EXP-001-REVIEWER-PACKET-C2.md)

Each file includes the complete shared instructions, exact tasks, metadata requirements and only its own condition material. No reviewer needs to fetch any other file.

## Coordinator procedure

1. Open three separate new chats in the reviewer's platform, one per condition. The reviewer does not need to create or manage sessions.
2. Where available, disable memory or use a genuinely isolated/temporary chat. Record the platform's actual setting; do not assume memory is off.
3. Assign one condition packet to each chat. Paste the entire packet as one message. If the packet is too large for the platform, split it only at a clear boundary and preserve exact content; record the deviation.
4. Do not paste the other conditions, source conversation, prior results, or other reviewers' outputs into a condition chat.
5. Save each full response verbatim with provider/model, date/time, condition, session-isolation evidence, memory setting, prompt, and deviations.
6. Repeat for other model families. Keep each model's results separate; do not pool raw scores across model families.

## Blinding and independence limits

- Separation between C0, C1 and C2 is achieved by coordinator-managed chats, not by asking a model to spawn sessions.
- A reviewer that cannot verify its session boundary must say so. Such a run is context-confounded and must not be labelled an independent replication.
- Within each packet, Tasks A, B and C are completed in one chat. Therefore A/B/C share that condition's session context. Task C is a self-assessment, not an independent gold standard. This is an explicit design trade-off that reduces operational burden while preserving separation between conditions.
- If stronger task-level independence is needed later, split A, B and C into separate sessions too. That would require nine chats per reviewer (three tasks × three conditions).
- Memory-off settings reduce one source of contamination but do not prove absence of all platform-level personalization or retained context. Record what can actually be verified.

## Access fallback

The packet contents are embedded in each Markdown file. If GitHub access fails, the coordinator can copy the file contents from a local saved copy and paste them directly. Do not rely on search indexing or URL fetching by the reviewer.

## Interpretation

This remains an exploratory pilot comparing C0 natural language, C1 structured JSON and C2 the existing DialogueFrame 0.1 representation. It does not test a separate proposed NOEMA language candidate and cannot establish general superiority, statistical validity or production readiness.

## Versioning

This is delivery protocol v1.1. Preserve the earlier files and their history; this amendment does not alter the original C0/C1/C2 source materials.
