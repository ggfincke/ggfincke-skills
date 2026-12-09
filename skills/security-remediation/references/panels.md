# Security Review Panels & Report Schema

Detailed checklists for the five security review panels and the findings report format used by `security-remediation`.

## Five panels

### 1. Threat model & attack surface
- Entry points: HTTP routes, CLI commands, jobs, webhooks, RPC handlers, parsers, template renderers, admin/browser/plugin boundaries.
- Trust boundaries: user input, uploads, external APIs, env/config, untrusted DB fields, headers, cookies, path/query/body params.
- Sensitive assets: credentials, tokens, sessions, user/tenant data, PII, filesystem/internal network access, privileged state.
- Attacker goals: auth bypass, privilege escalation, exfiltration, injection, file read/write, SSRF, XSS, account takeover, tampering, DoS, supply-chain compromise.
- Output only threat-model context needed to justify concrete findings.

### 2. Auth, authorization & multi-tenant
- Authentication enforced before protected actions; object-level authz on detail/update/delete, not only routes, lists, or frontend UI.
- Tenant, workspace, org, team, project, owner, and role boundaries; admin vs user vs service-account distinctions.
- IDOR and confused-deputy risks (internal helpers trusting caller-supplied identity, role, tenant, path, or resource ID).
- CSRF/replay protections where browser/session/webhook flows require them; secure session/cookie/token handling.

### 3. Input-to-sink & injection
- Trace attacker-controlled sources to dangerous sinks: SQL/NoSQL/raw ORM/search DSLs; shell/subprocess/git/package commands; filesystem paths, archive extraction, uploads/downloads, static serving; HTML/Markdown/MDX/template/PDF/CSV/log rendering; outbound fetches/redirects/webhooks (SSRF); unsafe deserialization, YAML/XML/eval/dynamic import; ReDoS; unbounded sizes, pagination, traversal, fan-out, or retries.
- For each candidate, show source -> propagation -> sink -> current guard -> why insufficient -> minimal safer fix.

### 4. Secrets, crypto, config & logging
- Hardcoded secrets/keys/tokens (including test fixtures); weak randomness or predictable IDs/tokens.
- Unsafe crypto, missing integrity/auth, bad nonce/IV handling, weak password/secret hashing.
- Dangerous dev/test defaults reachable in production; CORS, CSP, security headers, cookie flags, verbose errors/stack traces.
- Logging credentials, tokens, PII, auth headers, cookies, full request bodies, or signed URLs; missing config/env validation.

### 5. Dependencies, build & tests
- Reachable vulnerable packages in the scoped dependency chain; required lockfile/manifest updates (no broad unrelated upgrades).
- Unsafe install/build scripts or unpinned external CI actions/images when CI/supply chain is in scope.
- Missing negative/regression tests for affected security invariants.

## Severity & confidence

- **Critical:** unauth/low-complexity RCE, auth bypass, cross-tenant access, secret exfiltration, arbitrary file R/W, production credential exposure, actively exploitable reachable dependency.
- **High:** injection, stored XSS in broad/privileged surface, missing object authz, internal SSRF, dangerous upload, untrusted deserialization, account takeover, crypto flaw exposing sensitive data.
- **Medium:** reflected/self-XSS with real impact, sensitive leak in logs/errors, weak headers paired with other risks, missing rate limits on sensitive actions, unsafe prod-reachable default, limited-reachability dependency flaw.
- **Low:** defense-in-depth hardening, minor info disclosure, test-only weakness, hygiene.
- **Confidence:** **High** (clear source-to-sink or missing check with concrete impact), **Medium** (depends on runtime config/callers), **Low** (plausible concern needing confirmation; do not recommend code changes until resolved).

## Findings report format

1. **Executive summary:** one paragraph of scope inspected, overall risk posture (`Low / Moderate / High / Critical`), and top 1-3 priorities.
2. **Scope inspected:** files, routes, commands, configs, and adjacent call paths checked.
3. **Findings:** for each item include title, severity/confidence, affected files/symbols, OWASP/CWE class (when useful), evidence (`source -> boundary -> path -> sink -> guard gap`), impact & preconditions, minimal fix (+ alternative if invasive), regression tests (malicious + legitimate + edge cases), residual risk, and non-goals.
4. **Non-findings checked:** notable paths inspected and ruled safe, with a one-line reason.
5. **Proposed patch plan:** smallest coherent groups (Patch A must-fix bug, Patch B approved tests, Patch C optional hardening, Patch D docs/config if needed) with files and validation commands, ending with an approval request.
