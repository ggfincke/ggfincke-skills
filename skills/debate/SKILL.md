---
name: debate
description: Run independent openings and a rebuttal among two or more chosen models through 456code. Use only for an explicit /debate or $debate request, including continue for one additional round.
disable-model-invocation: true
---

# Debate

Moderate a read-only debate. The server collects independent openings before sharing arguments for one rebuttal. Do not start further rounds on your own.

1. Find `consult_models` through 456code, including deferred tools. If unavailable, explain the missing capability and stop. Never substitute manual delegates, CLIs or another provider.
2. For a new debate, use `orchestrator_capabilities` to resolve exact model mentions (`model:instance/slug`) and effort. Require at least two distinct provider and model pairs. Ask about missing, ambiguous or unavailable choices. Never introduce unapproved costs.
3. Write a neutral `brief` from the question or current discussion. Include constraints, evidence and relevant paths. Omit secrets and your preferred answer. Ask for independent positions without edits or further delegation. Supervision can require approval but does not guarantee read-only access.
4. Call `consult_models` once per request with a fresh `requestId`. Reuse that ID for retries.
   - For `$debate`, send `mode: "debate"`, the `brief` and `participants`. Each participant has `instanceId`, `model` and optional `options` as an array of `{ id, value }`.
   - For explicit `$debate continue`, send `mode: "continue"` and only new evidence or a continuation cue as the `brief`. Omit participants. This grants one additional round on the latest completed debate in this thread with its existing topic, panel and history.
5. Follow the tool's next instruction. While pending, end the turn. On each completion wake call `consult_models({ mode: "resume", requestId })` with the same ID. Never poll or launch extra children.

Check concrete claims independently. Report partial failures, identify whose position changed and why, preserve the strongest unresolved objection, and give your verdict. Do not edit files or automatically continue.
