---
name: fan-out
description: Run independent units of work in parallel with subagents. Default runs in-tree on disjoint files; pass `worktrees` for isolated worktrees or `prs` for one branch and PR per unit. Use only when explicitly asked ("/fan-out", "$fan-out", "fan this out", "run these in parallel"). Not for tightly coupled work or read-only multi-lens audits (use mega-review).
disable-model-invocation: true
---

# Fan Out

When I invoke `fan-out`, I want you to split the work into independent units and run them in parallel.

**In 456code:** if the `fan_out` tool is available, run the whole thing through it. It carries the lineup and aggression level I picked, chooses models, swaps ones that run out, and starts the reviews, so don't pick models or launch reviewers yourself. Add later waves with mode `add` and the same `requestId`, and follow the tool's `next`. Everywhere else, use native subagents, or the harness's cross-provider delegate tool when I name a model your native subagents can't run.

## Modes

- **Default (no arg):** parallel workers in the current checkout on disjoint files. Workers never commit.
- **`worktrees`:** one isolated worktree per unit.
- **`prs`:** isolated worktree, content-named branch, and one PR per unit against the base branch. Always show the branch and PR list and wait for approval before launching, pushing, or opening PRs.

## Rules

1. **Plan only when needed.** If the split and file ownership are already obvious (or come from an approved doc/group list), state each unit in one line and launch. Otherwise show a short numbered unit list and wait for approval. (`prs` mode always waits.)
2. **Keep units truly independent.** Give each unit disjoint files. Assign shared integration points to the lead or a designated owner so independent work can start together. No arbitrary count target. If the work does not split into at least two independent units, say so and do it inline.
3. **Launch in waves.** Start every unit that is ready at once, as wide as the job allows. Only a real dependency holds a unit for a later wave. Integrate each wave before launching units that build on it. Honor any worker cap I give as a hard limit.
4. **Brief each worker fully.** Goal, exact owned paths, limits, and what to return. Workers run only the checks my testing choice allows, and list what still needs testing. 456code tells its workers that; elsewhere, put it in the brief.
5. **Width is only width.** "Aggressively" or "max" means split finer and run more at once. It never widens the job or adds checks, reviews or repeat passes. Report related problems outside the job and leave them alone.
6. **Integrate centrally.** Do not trust worker self-reports. Inspect the resulting diffs (or PRs) yourself, fix what is real if I asked for changes, and report `N/M` results per unit plus any failures, deviations or untested work. If working from an audit or plan doc, update each unit's status there.

## Reviews

- Cross-checks are my choice and separate from width: off, risky units only, in batches, or each unit on its own. Outside 456code, run them only when I ask.
- If a final review is on, it runs once for the whole job, after every wave is integrated and before tests. In 456code that is `fan_out` mode `final`, one time. Fix what is real in it if I asked for changes, then test. Do not review again to look for more.

## Verification

- The job ends when all of it is integrated, not when a wave settles. A single clear request or an approved plan is done after its last step. Open-ended work is done when I say so, so until then keep the checks owed on a list and hold the final review and tests.
- Then run the owed checks once, centrally, with duplicates removed. After a failure, fix it and rerun only the checks it affects.
- Follow the testing depth and timing I picked. With none picked, test what the changes affect, at the end.
  - **As needed:** a narrow test is fine mid-job when its answer changes what happens next.
  - **At the end** or **before push/PR:** between waves, run only formatting, lint and type checks scoped to what changed. Builds, tests and runtime checks wait. Before push/PR also waits for my authorization. Flag an early push conflict and keep verification pending if neither happens.
  - **None:** only those scoped checks. Say the work is untested.
- No level or setting by itself permits writing tests, whole suites, paid evals, browsers, devices or publishing, and none skips a check the repo, a hook or CI requires.

**In 456code:** if the `work_job` tool is available, you as the lead track the job with it. Workers never call it.

- `status` reads the current job or starts one. `defer` with `checks` keeps the full list still owed, across every wave.
- `begin` claims the tests before you run any. Run them only on a new claim. For before push/PR, include `pushAuthorized: true` only when I authorized the push or PR. Report `pass` or `fail` with its `attemptId` and a `summary`.
- When I ask to test now, `begin` with `checkpoint: true` at a safe pause, then carry on with the job.
- `finish` closes a job that is done without tests, such as when testing is none. `stop` abandons it.
