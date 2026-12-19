---
name: consult
description: Get independent second opinions from one or more chosen models through 456code and weigh the evidence. Use only for an explicit /consult or $consult request. Use debate for rebuttals.
disable-model-invocation: true
---

# Consult

Run one advisory round. Keep the current thread in charge and leave files untouched.

1. Find `consult_models` through 456code, including deferred tools. If unavailable, explain the missing capability and stop. Never substitute manual delegates, CLIs or another provider.
2. Use `orchestrator_capabilities` to resolve exact model mentions (`model:instance/slug`) and requested effort. Preserve each provider and model pair, including the lead if selected. Ask about missing, ambiguous or unavailable choices. Require at least one participant. Never introduce unapproved costs.
3. Turn the question or current discussion into a neutral brief. Include the decision, constraints, relevant evidence and paths to inspect. Omit secrets and your preferred answer. Ask for independent advice without editing or delegating. Supervision can require approval but does not guarantee read-only access.
4. Call `consult_models` once with `mode: "consult"`, a fresh `requestId`, the `brief` and `participants`. Each participant has `instanceId`, `model` and optional `options` as an array of `{ id, value }`. Reuse the request ID for retries.
5. Follow the tool's next instruction. While pending, end the turn. On each completion wake call `consult_models({ mode: "resume", requestId })` with the same ID. Never poll or launch extra children.

Verify factual claims against the available evidence. Report missing replies, explain the strongest agreement and dissent, and give your own recommendation. Model agreement alone proves nothing.
