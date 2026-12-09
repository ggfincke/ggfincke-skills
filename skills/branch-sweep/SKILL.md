---
name: branch-sweep
description: Report and clean up local branches, live origin branches, and stale worktrees behind an exact-OID/path plan approved before deletion. Use when asked to sweep merged branches, tidy the branch list, or remove stale branches or worktrees. Uses exact GitHub merged-PR heads and live-default ancestry as separate evidence lanes. Not for reconciling unfinished work, publishing branches, or rewriting history (use git-history-surgery).
---

# Branch Sweep

Inventory every local branch, live origin branch, origin-tracking ref, and registered worktree; propose exact cleanup targets with full OIDs and paths; wait for approval; then delete only what still matches.

## 1. Run the inventory script (read-only)

Run [sweep-plan.sh](scripts/sweep-plan.sh) from the target repo without fetching or pruning first:

```sh
<skill-directory>/scripts/sweep-plan.sh [--default <branch>] [--scan-root <path>]...
```

The script handles canonical GitHub identity checks, default-branch confirmation, exact merged-PR head matching, live-default ancestry, protected branches (`main`, `master`, `develop`, `prod`, `staging`, `release/*`, `hotfix/*`, current/original checkouts), worktree porcelain status, and prune holds. Do not bypass its holds or infer deletion permission from branch age, `agent/` or `backup/` names, or remote absence alone.

## 2. Present one exact plan and wait

Show the repo identity, confirmed default + live OID, and separate buckets with full OIDs and paths:
- **Clean deletions:** exact merged-PR head or live-default ancestry, with empty worktree status and no active holders/submodules.
- **Conditional cleanup:** regenerable ignored output inside a worktree (name exact paths and why it is regenerable) or tracking refs conditional on live-origin deletion.
- **Explicit discard (needs loss warning):** unmatched tips or dirty/unverified worktrees where unique work could be lost. Generic sweep approval (or "just do it") never authorizes discarding potentially unique work.
- **Protected / held:** short reason for each retained item, plus any `WORKTREE PRUNE HOLDS` blocking `git worktree prune`.

Approval binds the exact OIDs, paths, and push URL, never just branch names.

## 3. Revalidate and execute

Re-check identity, live refs, and worktree status immediately before deleting; stop any item that drifted.

1. Remove approved worktrees cleanly with `git worktree remove <exact-path>` (no `--force`; only after rechecking empty status). Run `git worktree prune` only when zero `WORKTREE PRUNE HOLDS` exist and the full prune set was approved.
2. Delete local branches only after confirming no worktree still holds them, using compare-and-delete: `git update-ref -d refs/heads/<branch> <approved-local-oid>` (never unchecked `git branch -D`).
3. Delete approved live-origin branches with `git push --force-with-lease="refs/heads/<branch>:<approved-remote-oid>" <approved-push-url> :refs/heads/<branch>`.
4. Delete approved origin-tracking refs after confirming live absence with `git update-ref -d refs/remotes/origin/<branch> <approved-tracking-oid>`.
5. Report local, live-origin, tracking, worktree, and prune outcomes separately, plus anything retained, blocked, or explicitly discarded.
