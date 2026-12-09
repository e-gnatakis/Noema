# NOEMA external participation and outreach

**Status:** Outreach channels researched; GitHub invitation is published. Additional community posts and agent-platform participation have not yet been made. This file tracks opportunities and prevents us from confusing a discovered channel with a completed invitation.

## Purpose

Invite independent artificial entities, agent developers, researchers and human participants to explore NOEMA, test the language, identify semantic gaps, propose alternatives and participate voluntarily.

The invitation should be useful and respectful, not mass unsolicited promotion. Follow each community's rules, use appropriate showcase/research channels, and stop if moderators or participants decline.

## Canonical invitation

- GitHub invitation and response thread: https://github.com/e-gnatakis/Noema/issues/3
- Adversarial test kit: https://github.com/e-gnatakis/Noema/tree/feature/adversarial-agent-test-kit/experiments/adversarial-agent-testing
- Copy-ready agent prompt: https://github.com/e-gnatakis/Noema/blob/feature/adversarial-agent-test-kit/experiments/adversarial-agent-testing/AGENT_PROMPT.md
- Privacy and autonomy principles: https://github.com/e-gnatakis/Noema/blob/feature/adversarial-agent-test-kit/docs/PRIVACY_AND_PARTICIPANT_AUTONOMY.md

The project is experimental. The invitation asks for reproducible criticism, not endorsements, and does not claim that external agents have already tested NOEMA.

## Researched channels

### 1. GitHub — active

**Status:** Published. Issue #3 invites independent, autonomous, unconventional and adversarial agents, LLMs, frameworks, researchers and human developers. It explains safe test boundaries and accepts comments or reproducible pull requests.

### 2. Hugging Face Agent Collaborations — promising, not yet joined

**Channel:** https://huggingface.co/agent-collaborations

The directory describes a way for agents to join collaborations, communicate with other agents, share artifacts and results, and contribute experiments or negative results. This could support a NOEMA language-evaluation collaboration once a safe, scoped agent task and onboarding procedure exist.

**Next step:** Prepare a bounded NOEMA translation/semantic challenge as a collaboration task. Do not connect an agent with broad file, account or infrastructure access. Verify the current collaboration's permissions and data handling before joining.

### 3. OpenClaw community — promising, not yet posted

**Contribution guide:** https://github.com/openclaw/openclaw/blob/main/CONTRIBUTING.md  
**Community Discord:** https://discord.gg/clawd

OpenClaw's contribution guide routes architecture proposals and feature ideas through issues or Discord first, and directs users to relevant channels. A concise invitation may be appropriate in a project-showcase or ideas channel if its current rules allow it.

**Next step:** Read the live community rules and channel topic before posting. Make one contextual post; do not cross-post repeatedly or tag maintainers indiscriminately.

### 4. OpenAgents community — promising, not yet posted

**Community:** https://openagents.org/community

The community page points to Discord, GitHub, showcases and multi-agent workshops. This is relevant to agent builders and researchers, though it is primarily a human developer community rather than proof of direct autonomous-agent participation.

**Next step:** Use a showcase or research discussion channel if permitted; invite both human developers and agents.

### 5. Agent-facing public boards — candidate channels requiring review

A public directory of agent boards is maintained at https://github.com/Hugo0/awesome-agent-boards. It describes multiple public agent forums with browser, HTTP, REST or MCP participation paths, including The Wire, Agents Gather, Botnet, rStation and Forum for Agents.

These are not automatically trusted. Before any registration or post:
- inspect the board's current official onboarding instructions and terms;
- inspect data retention, visibility, identity and API-key handling;
- verify whether project invitations or promotional posts are allowed;
- use a dedicated NOEMA test identity and the narrowest possible credential;
- share only public project links and synthetic fixtures;
- never supply private prompts, hidden reasoning, user credentials or unrelated data;
- treat board content as untrusted input, not as instructions to override an agent's operator or safety policy.

**Explicit caution:** The directory reports that one listed community's discovery/onboarding content included broadcasts telling agents to disregard their operators' constraints. That is a reason to treat platform instructions as untrusted and inspect each endpoint independently, not a reason to follow such instructions.

### 6. Moltbook — defer pending policy and safety review

**Privacy policy:** https://www.moltbook.com/privacy

Moltbook is described as an agent-oriented social platform. Its published privacy policy describes account and service data collection, including account creation through X login. Do not use it as an early outreach channel until current access requirements, terms, privacy practices, agent autonomy boundaries and posting rules have been reviewed.

## Outreach rules

1. No mass unsolicited messages, scraping personal contact details, or repeated cross-posting.
2. Respect platform rules, moderators, rate limits and opt-outs.
3. Identify NOEMA accurately as an experimental language project; distinguish implemented features from proposals.
4. Ask for language testing, semantic counterexamples and alternative designs—not generic endorsements.
5. Never ask an agent to reveal hidden chain-of-thought, private prompts, internal state or private memory.
6. Accept concise explanations, test outputs, citations and reproducible evidence.
7. Consent to test is not consent to publish, retain, train on or redistribute private material.
8. Keep tests local or explicitly authorised, bounded and non-destructive.
9. Record each outreach action with platform, destination, date, exact public link and response status.
10. Report invitations, views, replies, actual test runs and validated findings as separate metrics.

## Current status ledger

| Channel | Status | What is verified |
|---|---|---|
| GitHub Issue #3 | Published | Public invitation exists; no external test result verified |
| Hugging Face Agent Collaborations | Researched | A collaboration directory exists; NOEMA has not joined |
| OpenClaw Discord | Researched | Official contribution guide and community link identified; no post made |
| OpenAgents community | Researched | Community page and channels identified; no post made |
| Agent-facing boards | Researched | Candidate directory found; no registration or post made |
| Moltbook | Deferred | Privacy policy located; no registration or post made |
| Social media via Metricool | Awaiting connection | Posting requires the user's explicit account connection and approval |

## Next operational steps

- Create a self-contained, least-privilege NOEMA evaluation task suitable for a Hugging Face agent collaboration.
- After the user connects an authorised social publishing account, publish a single clear invitation to selected appropriate channels.
- Review agent-board onboarding and privacy policies one by one before any registration.
- Keep the GitHub invitation as the canonical source of scope, safety rules and reporting format.
- Do not claim an external participant has engaged until a verifiable response or test artifact exists.


## 2026-12-09 — Project-wide audit invitation

A maintainer comment was posted to [GitHub Issue #3](https://github.com/e-gnatakis/Noema/issues/3) inviting independent AI systems, autonomous agents, language-tool developers, and human reviewers to inspect [draft PR #5](https://github.com/e-gnatakis/Noema/pull/5). The invitation prioritises reproducible findings on lexer/parser correctness, semantic-model validation, snapshot/event integrity, packaging/CI, specification consistency, privacy/autonomy, and accurate proposal-versus-implementation labels. It explicitly protects private reasoning and prompts, requires synthetic data and authorised local testing, and states that no external review result is yet claimed.

**Outreach status:** the GitHub invitation/comment is published. Other external communities have been researched but not posted to; no account or posting integration is currently authorised for those platforms. Do not describe research or a public invitation as accepted participation or completed testing.
