---
name: fan-out
description: Run independent units of work in parallel using native subagents. Default runs in-tree on disjoint files; pass `worktrees` for isolated worktrees or `prs` for one branch and PR per unit. Use only when explicitly asked ("/fan-out", "$fan-out", "fan this out", "run these in parallel"). Not for tightly coupled work or read-only multi-lens audits (use mega-review).
disable-model-invocation: true
---

# Fan Out

When I invoke `fan-out`, I want you to split the work into independent units and run them in parallel with native subagents.

## Modes

- **Default (no arg):** parallel subagents in the current checkout on disjoint files. Workers never commit.
- **`worktrees`:** one isolated worktree per unit.
- **`prs`:** isolated worktree, content-named branch, and one PR per unit against the base branch. Always show the branch and PR list and wait for approval before launching, pushing, or opening PRs.

## Rules

1. **Plan only when needed.** If the split and file ownership are already obvious (or come from an approved doc/group list), state each unit in one line and launch. Otherwise show a short numbered unit list and wait for approval. (`prs` mode always waits.)
2. **Keep units truly independent.** Each unit owns disjoint files; coupled work stays in one unit. No arbitrary count target. If the work does not split into at least two independent units, say so and do it inline.
3. **Launch in one batch.** Give each worker a self-contained brief: goal, exact owned paths, verification command, and what to return. Honor any user worker cap as a hard limit and wave the rest.
4. **Verify centrally.** Do not trust worker self-reports. Inspect the resulting diffs (or PRs), run the repo's verification gate once centrally, and report `N/M` results per unit plus any failures or deviations. If working from an audit or plan doc, update each unit's status there.
