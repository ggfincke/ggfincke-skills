---
name: docs-freshness-audit
description: Audit existing user-facing docs against live code for stale, wrong, or missing claims (features, CLI flags, config keys, paths, setup steps, screenshots, version numbers) and reconcile CHANGELOG and version strings with git history (Keep a Changelog). Stays read-only until fixes are approved. Use when asked whether docs or README are accurate or out of date, or to sync changelog/version from git. Not for writing brand-new docs, code-vs-code drift (use simplification-review), or internal dev-docs/AGENTS.md.
---

# Docs Freshness Audit

Audit existing user-facing docs against live code to surface drift, verify every discrepancy, and propose in-place fixes before editing. Correct what exists; do not rewrite docs from scratch. (See [usage.md](references/usage.md) for scoped prompt patterns.)

## Scope

- **Include:** `README`, top-level project docs, `docs/` guides, CLI `--help` / man pages, package/extension manifests, marketing/website factual claims, `CHANGELOG`, and version strings.
- **Exclude:** `dev-docs/`, internal roadmaps, `AGENTS.md` / `CLAUDE.md`, inline code comments, and test fixtures.

## Two limbs (run whichever applies)

- **Prose accuracy:** break in-scope docs into atomic checkable claims (one flag, path, key, count, or behavior each) and verify each against live code or `--help`.
- **Changelog & version sync:** walk `git log` since the last release tag, map merged commits to Keep a Changelog sections (`Added / Changed / Fixed / Removed / Deprecated / Security`), derive `Unreleased` entries + next semver, and flag disagreeing version strings. Propose only; never tag or publish.

## Verdicts

Every non-Current verdict cites the live code (or commit) that proves it:
- **Current:** verified accurate against live code (high bar; if unconfirmable, mark Unverifiable).
- **Stale:** was true once, code moved on -> propose corrected prose.
- **Wrong:** contradicts live code -> propose corrected prose.
- **Missing:** user-facing feature, flag, config key, or behavior omitted from docs -> propose prose to add.
- **Unverifiable:** needs runtime, external state, or maintainer intent -> state what settles it.

## Output and edits

- **Single README or narrow check:** report in chat with a per-claim table, Missing-from-docs list, Current/verified list, and proposed order.
- **Full docs sweep:** clone [the packaged template](assets/templates/docs-freshness-audit-template.md) to `dev-docs/docs-freshness-audit-YYYY-MM-DD.md`.

Wait for approval. After approval, edit only the drifted lines in place while preserving each doc's structure and voice; for changelog sync, update `CHANGELOG` only and leave tagging/release to the user. If you spot a code bug while auditing, note it out of scope rather than folding it in.
