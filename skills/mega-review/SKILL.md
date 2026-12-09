---
name: mega-review
description: Run an explicit multi-lens review/audit of a codebase, branch, or large diff into one dated audit document - bug-hunt, simplification & consolidation, performance, test-gaps, plus security in the full profile - adversarially verified, deduped, and grouped into risk-ordered action groups before editing. Use only when explicitly asked for mega-review, the works, all lenses, a multi-lens audit doc, or mega-review core (without security). Not for a single focused lens (use that lens's skill) or ordinary PR reviews.
disable-model-invocation: true
---

# Mega Review

Run a multi-lens audit, adversarially verify and dedupe findings across lenses, and write one dated action plan in `dev-docs/` before touching any source code.

## Profiles

- **Full (default):** all five lenses below, including security via [security-lens.md](references/security-lens.md).
- **Core:** the four non-security lenses only. Use when the user says "core", "skip security", or "without security". In core mode, never open `references/security-lens.md` or `security-remediation`, perform no security analysis, and note any incidental security concern only as an out-of-scope follow-up.

State the profile and lens list in the audit header. Honor explicit user lens scoping ("just bugs + simplification + perf").

## Lenses

1. **Bug-hunt:** recall-first correctness pass (logic, invariants, races, error handling, edge cases, state desync) using the finder -> refute -> synthesize protocol in [usage.md](references/usage.md).
2. **Simplification & consolidation:** behavior-preserving cleanup, overengineering, dead code, cross-file duplication, and drift (`simplification-review`).
3. **Performance:** real hot paths and platform limits only; separate unproven suspicions into "Needs measurement" ([usage.md](references/usage.md)). Fold in `react-best-practices` in React/TS repos.
4. **Test gaps:** only the few major missing tests that protect critical breakable behavior, plus what is deliberately not worth testing (`test-audit`, gaps mode).
5. **Security (full profile only):** five security panels per [security-lens.md](references/security-lens.md) (and `security-remediation`).

Architecture redesign is a separate opt-in track (`architecture-review`), never an implied default lens.

## Workflow

1. **Confirm scope** before an expensive whole-repo sweep; otherwise review the named path, branch (`git diff main...HEAD`), or diff. Read `AGENTS.md` / `README.md` first so findings respect repo conventions and pre-1.0 rules.
2. **Clone the profile template** to one dated file: [full](assets/templates/mega-review-template.md) -> `dev-docs/mega-review-YYYY-MM-DD.md`, or [core](assets/templates/mega-review-core-template.md) -> `dev-docs/mega-review-core-YYYY-MM-DD.md`. Update an existing doc only when pointed to it for the same scope.
3. **Fan out read-only subagents** (one track per lens, scaled to the user's intensity and any cap). Give each worker exact scope, lens rules, read-only boundary, and allowed commands.
4. **Merge and verify adversarially:**
   - **One finding per root cause:** collapse cross-lens overlaps and tag every lens that surfaced it.
   - **Try to refute survivors:** check live code, callers, and guards; require concrete counter-evidence to dismiss, and park unresolved claims explicitly instead of guessing.
   - **Record Considered & rejected** with settling evidence so discarded claims do not return.
   - **Uniform scale:** give every survivor severity (or priority for test gaps), confidence, and risk.
5. **Group and sequence:** organize survivors into cross-lens, commit-sized action groups ordered low-risk to high-risk inside the single audit doc.

## After approval

Execute approved groups one at a time (or use `$fan-out` for independent groups), run each group's checks, and keep the audit doc updated with group statuses, results, and deviations.
