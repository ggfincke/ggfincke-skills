---
name: git-history-surgery
description: Safely rewrite local Git history and publish rewritten branches with explicit checkpoints (amend, squash, split, drop, reorder, cherry-pick, move commits, recover via reflog, force-push with exact-OID lease). Use when asked to clean up commit history, amend/squash/split/drop/reorder commits, move work between branches, recover from a bad rebase/reset, or force-push a rewritten branch. Not for deleting merged branches or worktrees (use branch-sweep) or routine new commits.
---

# Git History Surgery

Rewrite Git history audibly and reversibly, preserving unrelated work and publishing rewritten refs only with explicit approval and an exact-OID lease.

## 1. Snapshot and plan

Run [git-snapshot.sh](scripts/git-snapshot.sh) first from the target repo (or collect branch, `HEAD`, upstream, merge-base, dirty state, worktrees, and recent log manually). For anything beyond a trivial unpushed amend, read [playbooks.md](references/playbooks.md) and pick the smallest matching recipe.

State the base, affected commits, pre-rewrite `HEAD` OID, commands, and expected result before mutating history.

## 2. Hard rules

- **Protect unrelated work:** never discard staged, unstaged, or untracked changes unless explicitly told to discard that exact work; isolate unrelated dirty work before rewriting.
- **No `backup/*` branches:** record the pre-rewrite `HEAD` OID in the plan and report. For multi-commit rewrites, optionally pin it with a temporary lightweight tag (`git tag pre-rewrite-<short-sha> HEAD`) and delete that tag once the rewrite is verified.
- **Prefer non-interactive commands:** `commit --amend`, `reset --soft`, `rebase --onto`, `cherry-pick -n`, or a scripted `GIT_SEQUENCE_EDITOR`.
- **Exact-OID publication only:** never run `git push --force` or bare `--force-with-lease`. Record the exact push URL, full destination ref, and full remote OID before rewriting, and push with `--force-with-lease=<full-ref>:<approved-oid> <push-url> HEAD:<full-ref>`. Stop if the remote moved; never let a fresh fetch overwrite the approved OID.
- **Never run `git reset --hard`, `git clean`, branch deletion, or stash drop** unless explicitly asked for that exact destructive operation.

## 3. Approval gates

Require explicit approval before: rewriting already-pushed commits, force-pushing or modifying a remote ref, dropping commits or uncommitted work, rewriting a protected branch (`main`, `master`, `develop`, `prod`, `staging`, `release/*`, `hotfix/*`), or resolving a conflict outside the mechanical requested scope.

## 4. Verify and recover

After rewriting, check `git status --short --branch --untracked-files=all`, `git log --oneline --decorate --graph`, and relevant code checks, delete any temporary recovery tag, and report the pre-rewrite OID, new range, checks run, and publication status.

If a rewrite goes wrong, stop immediately and recover from the recorded pre-rewrite OID (or temp tag / `git reflog --date=iso`) before touching anything else.
