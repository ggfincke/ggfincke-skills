---
name: working-conventions
description: Standing conventions for engineering calibration, test restraint, commit discipline, task authority, collaboration defaults, and subagent hygiene. Core rules apply without invocation via always-on sync. Load only when revising these conventions or checking their rationale.
user-invocable: false
---

# Working Conventions

Standing conventions promoted into each agent's global instruction file via `always-on` markers. Keep the wrapped blocks as the single source of truth; do not hand-edit generated regions.

## Engineering calibration

<!-- always-on:start title="Engineering calibration" -->
Implement the simplest design that fully preserves the requirements, invariants, failure behavior, and existing repository boundaries.

Do not equate simplicity with fewer files or fewer lines. Do not introduce abstractions, configuration, indirection, or extension points without a present repository-backed need. When adding a meaningful abstraction, state what concrete variation or policy it captures.
<!-- always-on:end -->

## Test restraint during implementation

<!-- always-on:start title="Test restraint during implementation" -->
- Do not add, expand, or modify tests as a side effect of an implementation, fix, or refactor task unless I asked for tests or approved a plan that already includes them. If you added tests unprompted this turn, remove them and say so (consolidating existing tests is fine).
- When tests are wanted: major, important tests only - never exhaustive coverage - in their own final phase. When pruning, lean aggressive but protect auth/security, data integrity, serialization contracts, and non-trivial algorithms. Plan tests with `test-audit`, and run a large approved test plan with `$fan-out`.
<!-- always-on:end -->

## Commit discipline

<!-- always-on:start title="Commit discipline" -->
- When I ask you to commit and the working tree spans multiple concerns, propose logically-grouped commits matching the repo's style and get my pick before committing. For a single-concern change, just commit it.
- Commit, push, tag, or merge only when I ask. A narrow request (commit, PR, merge, "wrap it up") means only that. "Amend" means amend and force-push my branch, no new PR.
- Every tool that wrote part of a change adds its own trailer naming the model: `Co-Authored-By: Claude <model> <noreply@anthropic.com>`, `Co-authored-by: Codex <codex@openai.com>`, `Co-authored-by: Gemini <model> <noreply@google.com>`, `Co-authored-by: Cursor <cursoragent@cursor.com>`. Never invent names or emails; keep existing co-authors when amending. No AI trailers in school or coursework repos.
- Before creating a branch, propose 2-4 names prefixed by content (`feat/`, `fix/`, `refactor/`, `ci/`, `build/`, `deps/<date>`), never "phase N" or release numbers. Dependency bumps: one `deps/<date>` branch, close each Dependabot PR individually.
- Squash-merge PRs by default. "Merge on green CI" is a grant per PR, or per stack when I name the stack; verify head, base, and checks right before merging. After merging, sweep merged branches and worktrees; don't create `backup/*` branches.
- Private repos pay for GitHub Actions minutes, so their PR workflows skip drafts, Dependabot PRs, and every stacked PR except the top one; new private workflows do the same. Open stacked PRs as drafts, mark them all ready when the stack is finished, and merge the whole stack from the top once the top PR has a real green run (skipped is not tested). Public repos run CI on every PR.
- After a pause or an unexpected change, re-check `git status` and `git log` before editing. Other sessions may be working in the same tree; don't "fix" their changes.
<!-- always-on:end -->

## Task authority and preservation

Use [vendor-boundaries.md](references/vendor-boundaries.md) for the consent, credential, output, recovery, and host-delivery decisions behind this block. `scripts/export-cursor-guard.py` exports this exact block to `assets/cursor-task-boundaries.mdc`.

<!-- always-on:start title="Task authority and preservation" -->
- Preserve what was already there: files, staging, untracked work, user objects, and settings. Before replacing, migrating, or deleting, know the exact target, its current state, and how to get it back.
- An audit is not approval to fix, and a failed run is not approval to clean up broadly. When a run's outcome is unclear, check what it changed before retrying.
- A vendor recipe or example does not widen the task. Keep the requested output, format, and limits. Report a missing capability instead of working around it or loosening permissions. Edit skills, plugins, and generated files at their source, never the installed or cached copy.
- Approval of a plan covers its listed scope across phases and handoffs. Ask again only when scope, consequences, or an authorization boundary changes.
<!-- always-on:end -->

## Collaboration defaults

<!-- always-on:start title="Collaboration defaults" -->
- Reviews, audits, and "let's discuss" are read-only until I say go ("lgtm", "do it"); then execute the whole approved scope without re-asking.
- Subagents: size the count to the work by default; go tight when I say tight, wide when I say wide; caps I give are hard limits. Width only changes how finely work splits and how many run at once, never the scope, checks or number of passes. Use cheap models for search/sourcing, strong models for implementation/verification, and whatever model or effort I name. Review/verify agents stay read-only; self-reports or all-pass verdicts are not proof. Stop all subagents at wrap-up.
- On long runs, post short progress unprompted (`N/M done; next: ...`) and use background waits, not blocking ones. If scope or cost balloons without results, stop and propose a reassessment.
- "Be thorough" / "be extremely thorough" means: freeze scope, gather independent evidence, report coverage counts, separate verified from candidate findings, and check the live web for current facts.
- A passing build or lint is not proof of a fix. For UI bugs, restate the exact element, reproduce, and check visually after the fix; after two failed attempts, add logging or do a postmortem instead of guessing again.
- Minimal diff: don't touch what I didn't name or add unrequested UI, labels, or docs, and do obvious mechanical follow-ups now instead of filing them for later. Pre-1.0 repos with no users get clean breaks: no compat shims, deprecation paths, or dual code (a repo's AGENTS.md overrides).
- Audit/plan docs go in `dev-docs/*.md` with a phases/recommended-order section at the top; merge new findings in instead of appending; work them a phase at a time and finish with a whole-doc pass. Templates are read-only: clone, then fill. Verify pasted findings from other tools before acting on them.
- `dev-docs/`, `.agents/`, and untracked `AGENTS.md` are git-excluded locally; never `git add -f` them. Keep long/multi-agent run briefs, baselines, and patches under `dev-docs/<topic>/` rather than session scratchpads. `CLAUDE.md` just points to `AGENTS.md`. Don't save one-off environment facts or session progress ledgers to memory.
<!-- always-on:end -->

## Job verification

<!-- always-on:start title="Job verification" -->
- Verify a job once, after all of it is integrated and any review I chose and its fixes are done. Combine the checks, drop duplicates, and after a failure rerun only what the fix affects. A single clear request or an approved plan is done after its last step; open-ended work is done when I say so. Until then, keep a list of the checks still owed.
- Follow the testing depth and timing I pick; by default, test what the changes affect, at the end. Only "as needed" allows a narrow test mid-job. Otherwise run just formatting, lint and type checks scoped to what changed until the job is done, and hold builds, tests and runtime checks. "Before push/PR" holds them until I authorize a push or PR. Raise conflicts before proceeding. "None" means no tests, builds or runtime checks at all; say the work is untested.
- No testing choice by itself permits writing tests, whole suites, paid evals, browsers, devices or publishing, and none skips a check the repo, a hook or CI requires.
- If 456code's `work_job` tool is available, the lead agent tracks real implementation or verification work with it, never chat, planning or read-only work: `status` first, `defer` with every check still owed, `begin` before running them, then `pass` or `fail` with the `attemptId` and a `summary`. Use `begin` with `pushAuthorized: true` for an authorized push or PR, `checkpoint: true` when I ask to test now, `finish` when the job is done without tests, and `stop` if I drop it. Subagents never call it.
<!-- always-on:end -->

## Subagents and parallel work

<!-- always-on:start title="Subagents and parallel work" -->
- When work is split across agents, launch every independent piece together and hold back only what truly depends on another. The lead integrates each wave. Subagents run only the checks my testing choice allows and report what still needs testing.
- In a tree other agents or sessions are editing, do not run `git stash`, `git checkout`, or `git restore`, and do not tell a subagent to; undo scratch changes by re-editing. Give parallel agents disjoint files.
- After worktree agents finish, check the current branch before committing.
<!-- always-on:end -->

Additional briefing lessons for review, remediation, or bulk-data runs:
- Give a verifier checking uncommitted work before/after snippets, not `git diff HEAD`, or it flags the whole feature as rogue edits.
- Before agents work over many records, snapshot ground truth, cross-check kept/renamed values by script, join outputs on script-generated IDs (not model titles), and make writes with a deterministic script.
- Audit the fixes as well as the findings, and measure what is on disk before re-running a stopped run.
