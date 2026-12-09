---
name: verify-review-findings
description: Triage externally supplied review findings (human reviewer, another model, linter/scanner, CI, or PR comments) against live code before acting - trace or reproduce each claim, classify as confirmed, stale, incorrect, speculative, or unverifiable with cited evidence and confidence, and wait for approval before editing. Use when given a review, audit, scan report, or findings list to verify, vet, or adjudicate.
---

# Verify Review Findings

Adjudicate review claims someone else produced against live code before changing anything. Treat every claim as a hypothesis to prove or disprove, not a fact to trust or wave away. (See [usage.md](references/usage.md) for prompt variants by input source.)

## Workflow

1. **Atomize claims:** turn the input into a numbered list of atomic assertions (one claim = one issue at one location; split bundled claims, flag vague ones).
2. **Establish baseline:** compare the revision the claims targeted (PR, branch, commit, old line numbers) against live `HEAD`; staleness lives in that gap.
3. **Verify against live code:** open the cited symbol, trace the call path, or reproduce the behavior. Never classify from prose alone.
4. **Classify with evidence and confidence (`High / Medium / Low`):**
   - **Confirmed:** true in live code (cite reproduction or source -> sink / missing-guard trace) -> fix candidate.
   - **Stale:** was true at the old revision, now resolved (cite the code or commit that fixed it) -> drop.
   - **Incorrect:** never true; reviewer misread the code (cite contradicting code and what was likely misread) -> drop.
   - **Speculative:** true in principle, unreachable or no real impact here (cite the guard/invariant) -> user's call (optional hardening).
   - **Unverifiable:** needs runtime data, external state, or maintainer intent (say exactly what settles it) -> user's call.

## Hard rules

- **Hold dismissals to High confidence.** If Stale, Incorrect, or Speculative would only be Medium or Low confidence, mark it **Unverifiable** instead of dismissing a potentially real bug.
- **Separate the bug from the proposed fix.** A real issue can ship with a bad suggested fix; verify the issue first, evaluate fixes separately.
- **Stay scoped to the supplied claims.** Do not turn triage into a general code review; note serious unrelated discoveries separately as out of scope.

## Output and handoff

Report a one-line tally (`N claims: X confirmed, Y stale, Z incorrect, S speculative, U unverifiable`), baseline vs HEAD, verdicts grouped by classification with evidence, and three action lists (**Fix now**, **Drop**, **Needs your call**). Wait for approval.

After approval, apply small self-contained fixes directly, or hand larger confirmed items to the owning skill (`simplification-review`, `security-remediation`, `architecture-review`) carrying over your verified evidence. Summarize what was fixed vs intentionally dropped so the original review can close.
