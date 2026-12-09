---
name: security-remediation
description: Approval-gated security review and minimal remediation across five panels (threat model & attack surface, auth/authz & multi-tenant, input-to-sink injection, secrets/crypto/config/logging, dependencies/build/tests). Produces an evidence-based findings report and patch plan before editing, then applies only approved fixes. Use when asked to review or fix security issues, assess vulnerabilities, audit authz/tenant isolation, trace injection/SSRF/XSS/path traversal, check secrets/crypto/logging/uploads/webhooks, or harden a feature or diff.
---

# Security Remediation

Identify real, exploitable security issues in scope, propose minimal fixes before editing, and implement only what is approved. Read [panels.md](references/panels.md) for the five panel checklists, severity/confidence rubric, and full findings report schema (and [usage.md](references/usage.md) for scoped prompt patterns).

## Scope

- Review the named files, routes, feature, or flow; if unspecified, default to the current diff (`git diff` or `git diff main...HEAD`). Do not sweep the whole repo unprompted.
- Inspect adjacent code only as needed to trace data flow, trust boundaries, authz helpers, or config.
- Keep all analysis local to this repository: no scans against production/third-party systems and no weaponized exploit scripts.

## Five review panels

Run all five focused lenses against the scope (full checklists in [panels.md](references/panels.md)):
1. **Threat model & attack surface:** entry points, trust boundaries, sensitive assets, attacker goals.
2. **Auth, authz & multi-tenant:** object-level authorization, tenant/role boundaries, IDOR, confused deputy, session/CSRF/replay guards.
3. **Input-to-sink & injection:** trace untrusted sources to SQL/shell/path/template/URL/deserialization/resource sinks and test current guards.
4. **Secrets, crypto, config & logging:** hardcoded secrets, weak randomness/crypto, unsafe prod defaults, headers/cookies, secret/PII leakage in logs or errors.
5. **Dependencies, build & tests:** reachable vulnerable dependencies in scope, unsafe build/CI supply chain, missing regression tests for security invariants.

## Rules

- Fix vulnerabilities at the trust boundary or centralized security primitive rather than scattering one-off checks.
- Use existing repo/platform primitives; never invent custom cryptography, auth frameworks, token formats, or parsers, and avoid new dependencies unless strictly justified.
- Preserve public APIs, response shapes, and behavior unless changing them is required to close the vulnerability.
- Never print raw secrets or credentials: report file path and secret type, redact the value, and state rotation/removal steps.
- Separate confirmed exploitable paths (`source -> boundary -> sink -> missing guard`) from theoretical hardening; mark insufficient evidence as low confidence rather than inflating it.

## Output and approval

Follow the report schema in [panels.md](references/panels.md): executive summary, scope inspected, detailed findings, **Non-findings checked**, and a minimal grouped patch plan (bug fix, approved tests, optional hardening, docs/config if needed). Wait for explicit approval before editing.

## After approval

Apply only the approved patches and explicitly approved regression tests (cover the key malicious and legitimate cases via `test-audit` gaps discipline). Run relevant tests and summarize files changed, invariants enforced, tests run, and residual risk. Never claim the whole codebase is secure.
