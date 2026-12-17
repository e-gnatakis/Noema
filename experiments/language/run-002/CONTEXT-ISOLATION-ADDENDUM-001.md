# Run 002 — Context Isolation Addendum 001

**Status:** Required methodological addendum for any new decoder trials. This addendum supplements, and does not silently rewrite, `BLIND-DECODER-PROTOCOL-001.md`.

## Why this addendum exists

A fresh conversation is not sufficient evidence that a decoder received no prior NOEMA-related context. Depending on the provider and account configuration, a new chat may still inherit saved memory, chat-history references, project/workspace instructions or files, custom instructions, connected knowledge, or other account-level context.

The original protocol's fresh-conversation rule controls conversation reuse. It does **not** by itself establish account-level or provider-level context isolation.

## Required preflight for each provider/account configuration

Before treating a batch as a strict blind decoder run:

1. Use a conversation outside any NOEMA project, workspace, custom GPT, or other context container.
2. Disable saved memory and reference-to-chat-history features where the provider exposes those controls.
3. Inspect custom instructions and provider-level personalization/context settings for NOEMA-related material. Record whether they were absent, disabled, or not inspectable.
4. Do not provide prior NOEMA conversations, source encodings, gold targets, answer keys, or other packets to the decoder.
5. Use one fresh conversation per packet, as already required by Protocol 001.
6. Record the actual provider/model label and the context-isolation state for the account/configuration used. Do not claim a setting was disabled unless it was checked.
7. If a relevant setting is unavailable, cannot be inspected, or cannot be disabled, record it as `unknown` or `uncontrolled`; do not silently classify the run as fully blind.

## Minimum context-isolation record

Keep a separate record for each provider/account configuration and trial batch:

```json
{
  "provider": "provider name",
  "account_context_profile": "profile label or null",
  "memory_enabled": "disabled | enabled | unavailable | unknown",
  "chat_history_reference": "disabled | enabled | unavailable | unknown",
  "project_or_workspace_context": "absent | disabled | present | unknown",
  "custom_instructions_checked": true,
  "noema_related_custom_instructions": "absent | present | unknown",
  "connected_knowledge_or_files": "absent | disabled | present | unknown",
  "inspection_timestamp_utc": "actual ISO-8601 UTC timestamp",
  "notes": "factual configuration notes; no credentials or private account data"
}
```

This record describes the configuration that was actually inspected. It is not proof of provider-internal statelessness and must not contain credentials, account identifiers, or private information.

## Classification

- **Strictly isolated (account controls inspected):** all exposed relevant context features were disabled or absent, no project/workspace context was used, and the settings were recorded.
- **Partially controlled:** at least one relevant feature was unavailable or could not be inspected; list the exact unknowns.
- **Uncontrolled / exploratory:** account-level context may be available and its state is unknown, or relevant NOEMA context was present.

A new chat alone qualifies only for conversation separation, not strict account-context isolation.

## Treatment of already observed Run 002 outputs

Outputs collected before this addendum's preflight was performed must retain their original raw content and provenance. Do not discard them and do not retroactively label them contaminated. If account-level context settings were not inspected at collection time, classify that dimension as **unknown** and treat the outputs as exploratory evidence, not proof of clean blind isolation.

Similarity between model outputs is not, by itself, evidence of context carryover. Likewise, the absence of an obvious copied phrase is not proof that account-level context was unavailable.

## Scope

This addendum changes no source packet, prompt text, corpus representation, frozen gold target, target schema, or scoring rule. It adds a context-isolation control and reporting requirement for future trials. The frozen Run 002 gold remains unchanged.
