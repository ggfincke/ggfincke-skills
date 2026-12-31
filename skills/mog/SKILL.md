---
name: mog
description: "MOG (merge on green): squash-merge a named PR or PR stack once CI passes, only if its head and base still match what was approved. Use when explicitly asked to mog a PR or stack, merge on green, or merge once CI passes. Each grant covers one PR, or one named stack, at the approved head commits; stop and report on red, missing, or changed state. Not for opening PRs, fixing CI, or cleaning up branches (use branch-sweep)."
---

# Mog

Wait for CI on one PR or one stack, then squash-merge exactly what was approved. Loading this skill is not permission to merge; only the user's current request to merge that PR or stack is.

## The grant

1. Resolve one open PR from the number, URL, or branch the user named. With none named, use the current branch's PR only if there is exactly one. If it is ambiguous, ask.
2. Read the PR and record repository, number, full head SHA, base branch, and base SHA. State them in one line before waiting.
3. If the local branch for that PR has commits the PR head lacks, stop and ask. Do not push them. Mention uncommitted changes but do not touch them. If the same request says to push first, push, then record the new head.

Several PRs named in one request are separate grants, handled in the order given. One stopping does not stop the others unless they depend on it. A stack is one grant; see [Stacks](#stacks).

A new head commit, a changed base branch, or a closed PR ends the grant. Report it and ask again, even if the new commit came from this session. If the base branch only moved forward, the grant holds while GitHub still reports the PR mergeable; report the move.

## Wait

Wait in the background with the host's PR watch when it has one, otherwise with a background task. A wake-up or "checks passed" notice is a reason to recheck, not a merge decision. Never use `--auto` or a host's auto-merge option: they can merge later pushes, and without required checks they do not wait for CI.

## What counts as green

Query the recorded head, and look at every check, not only required ones:

```sh
gh pr view <number> -R <owner/repo> --json state,isDraft,headRefOid,baseRefName,baseRefOid,mergeable,mergeStateStatus,reviewDecision
gh pr checks <number> -R <owner/repo> --json workflow,name,event,bucket,link
gh api --paginate "repos/<owner>/<repo>/actions/runs?head_sha=<sha>"
```

- **Green:** the checks that build or test the change passed, every other check passed or was skipped, and every workflow run for that SHA has completed. A passing labeler or gate job is not enough when the real tests were skipped. The runs query catches queued, approval-gated, and failed-at-startup workflows that have no check yet. For reruns, use the latest attempt.
- **Wait:** anything is pending or queued, or mergeability is still `UNKNOWN`. For a fresh push with no checks yet, give CI a few minutes to register before calling it missing.
- **Stop:** a check or run failed, was cancelled, timed out, or needs approval; no checks exist; the build and test checks were all skipped; or a query failed or returned partial results.
- **Also stop:** the PR is a draft, changes are requested or a required review is missing, or GitHub reports it conflicting, behind, or blocked.

List skipped checks in the report. Never describe them as passed.

## Merge

Rerun every query above right before merging. If the head and base branch match the grant and everything is green, run:

```sh
gh pr merge <number> -R <owner/repo> --squash --match-head-commit <full-sha>
```

A host merge tool is fine instead if it can squash and pin the expected head SHA. Use another merge method only if the user named it. Keep the default squash message so co-author trailers survive. Never use `--admin`, change repository settings, dismiss reviews, or drop the SHA pin to get a merge through.

Then read the PR back. Only state `MERGED` with a merge commit counts. If the command failed or its outcome is unclear, check the PR state before anything else and do not retry blindly. If a merge queue took it, report it as queued.

## Stacks

GitHub merges a stacked PR together with every open PR below it. Read the PR's `stack` field, and list the members when it has one:

```sh
gh api "repos/<owner>/<repo>/pulls/<number>" --jq .stack
gh api "repos/<owner>/<repo>/stacks/<stack number>" --jq '.pull_requests[] | [.number, .state, .draft, .head.sha] | @tsv'
```

The list runs bottom to top. If open PRs sit below the named one and the user did not ask for the stack or for those PRs, stop and ask.

For a stack grant, record every open PR up to the highest one being merged, with its full head SHA. A new head on any of them, or a PR joining or leaving that range, ends the whole grant. Everything above still applies, with these differences:

- **Highest PR:** it must be green by the normal rule, because its run is the one that tests the whole stack.
- **PRs below it:** all checks skipped is fine, since private repos run CI only on the top PR. Otherwise the normal rules hold: wait on a pending check, and stop on a failed or cancelled one, a draft, a conflict, or a missing review.
- **Same code:** each lower head must be part of the highest head, or CI never tested it. `gh api "repos/<owner>/<repo>/compare/<lower sha>...<highest sha>" --jq .behind_by` must print `0`.

Merge once, from the highest PR. `gh pr merge` refuses stacked PRs and `gh stack merge` cannot pin a SHA, so use a host merge tool that does both, or:

```sh
gh api -X PUT "repos/<owner>/<repo>/pulls/<highest number>/merge-async" -f sha=<full-sha> -f merge_method=squash
gh api "repos/<owner>/<repo>/pulls/<highest number>/merge-async/<uuid>"
```

The first call only queues the merge and returns the `uuid`. Then read back every PR in the grant; all of them must be `MERGED`. If only some are, report which and stop.

## Report

On success, end with exactly `Mogged #<number> at <merge sha>.`, or for a stack `Mogged #<lowest> to #<highest> at <highest PR's merge sha>.` Before it, mention only skipped checks or base movement, if any. Hand leftover branches and worktrees to `branch-sweep`, which has its own approval step.

On a stop, give the PR, the recorded head, the reason, and the failing job with its link. Do not rerun jobs, edit code, push, update the branch, or resolve conflicts unless the user asks. End any PR watch this run started.
