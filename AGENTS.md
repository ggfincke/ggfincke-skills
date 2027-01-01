# Repository Instructions

- Treat `skills/` as the canonical source of truth for installable skills.
- Keep skill frontmatter portable by default: use only `name` and `description`. The one exception is the invocation tier: `disable-model-invocation: true` makes a skill explicit-only and must be paired with `policy.allow_implicit_invocation: false` in its `agents/openai.yaml`; `user-invocable: false` keeps a reference skill model-loadable but hidden from the `/` menu (Claude only; Codex has no equivalent). Omit both for the default auto tier. The validator enforces the values and the Codex pairing.
- Do not edit installed copies under `~/.agents/skills`, `~/.claude/skills`, `~/.gemini/config/skills`, or project `.claude/skills` / `.agents/skills` directly. Edit this repo and run `scripts/sync-skills.py`.
- Put detailed material in a skill's `references/`, deterministic helpers in `scripts/`, and reusable output resources in `assets/`.
- Do not add `README.md` files inside individual skill folders. Keep instructions in `SKILL.md` and referenced files.
- Run `python3 scripts/validate-skills.py` (or `make check`) before syncing or committing skill changes. Validation is strict by default: frontmatter beyond `name`/`description` and the invocation-tier keys fails unless you pass `--lenient-frontmatter`. `make install-hooks` installs a pre-commit hook that formats staged JS/TS and root-formatter-owned Python files first, then validates and tests a temporary checkout of the updated index. CI runs the full gate on every push/PR.

## Format + comment style

- Owned TypeScript/JavaScript uses Allman braces, no semis, single quotes (Prettier + `prettier-plugin-brace-style`). See `skills/comment-style/references/formatting.md`.
- Comment style (headers, plain comments, tags) is enforced by ESLint rules imported from `skills/comment-style/assets/eslint-rules/` and by the Python checker under that skill's `assets/`. Expanded guide: `skills/comment-style/references/house-guide.md`.
- `make check` includes non-mutating `format-check` (Prettier + ESLint) and `format-python-check` (Ruff + comment checker). Ruff also gates the code-shape limits (complexity 15, 60 statements, 7 args) on `scripts/`, `projects/`, and the checker asset, with `tests/` exempt; the matching core ESLint rules are warnings for now. Mutating fixes: `make format` / `make format-python` (or `npm run format:all`).
- Pre-commit runs `npx lint-staged` for staged `*.{js,mjs,cjs,ts,tsx}` plus Python under `scripts/`, `tests/`, `projects/`, and the adopted comment checker, then runs validate + unittest against the formatted index snapshot. Portable skill helpers remain outside the root Python formatter.

## Portable vs project skills

- `skills/` holds portable skills that sync into the shared Agents, Claude, and agy global dirs (`~/.agents`, `~/.claude`, `~/.gemini/config`). Codex discovers personal skills from `~/.agents/skills`; do not duplicate them under `~/.codex/skills`. The global sync (`--target all`) only ever reads `skills/`.
- `projects/<repo>/<skill>/` holds project-only skills: ones whose triggers would collide across repos, or whose body is procedure specific to one codebase. They never sync globally.
- Install one repo's project skills into just that repo: `scripts/sync-skills.py --project-repo <repo> --project <path>` (or `make sync-project-repo REPO=<repo> PROJECT=<path>`). They land in the target's `.agents/skills`; git-exclude that path in the target repo.
- `validate-skills.py` checks both trees, so project skills follow the same name/description rules and the same pre-commit + CI gate.
- Name project skills locally without a repo prefix; the `projects/<repo>/` path already namespaces them.

## Always-on conventions

- Skills are pull-based: only `name` + `description` stay in context, and the body loads only when an agent judges it relevant. That is wrong for a standing convention you want applied on nearly every session (e.g. comment style).
- A skill promotes rules to always-on context by wrapping them in `<!-- always-on:start title="..." -->` / `<!-- always-on:end -->` markers in `SKILL.md`. The markers are invisible in rendered markdown; the wrapped lines stay the single source of truth.
- `sync-skills.py` collects every skill's always-on block & writes a generated region into each global agent's instruction file (`~/.codex/AGENTS.md`, `~/.agents/AGENTS.md`, `~/.claude/CLAUDE.md`, `~/.gemini/GEMINI.md`). The region is delimited by `BEGIN/END ggfincke-skills:always-on`, updated in place; content outside it is preserved.
- Always-on blocks only take effect for skills under `skills/`: the sync never collects them from `projects/`, so a project-only skill carrying one gets a validation warning rather than a silently inert block.
- It runs only on the global lane, collects from all of `skills/` (so syncing one skill never drops others), & skips with `--skip-always-on`. Shared logic lives in `scripts/always_on.py`; one ordered parser feeds both extraction & validation, so `validate-skills.py` fails on any malformed marker (stray, nested, unclosed, untitled, body on the start line, or a generated-region delimiter inside a block).
- Do not edit the generated region by hand. Edit the source skill's always-on block & re-run sync.

<!-- BEGIN ggfincke-skills:always-on -->
<!-- Generated by scripts/sync-skills.py from skill always-on blocks. Do not edit here; edit the source skill. -->

# Always-on conventions

These come from skills in ggfincke-skills. Apply them on every relevant change, without being asked or invoking the skill.

## Comment style

_From the `comment-style` skill; full detail & enforcers there._

- Every covered file starts with two comment lines: repo-relative path (or destination path for copyable assets), then a lowercase untagged purpose phrase. Shebangs stay above; no module docstrings.
- Plain `#` / `//` comments are lowercase, casual, above the unit (never side comments), and explain what/why without restating signature types. Caps: 3 lines per block, 2 for `*` / `!` / `?` tags. Natural abbreviations (`&`, `w/`, `w/o`, `config`, `params`) are welcome; use ASCII `->` and no em dashes.
- Detail that outgrows caps goes into types first (TypedDict / dataclass / interface with one-line field comments), then a tracked doc (`NOTES.md` or `docs/`) linked with one pointer line; never point into gitignored `dev-docs/`.
- Docstrings / TSDoc / `///` are welcome when earned: one summary sentence, optional blank line and short body (caps: 5 lines on functions, 8 on classes/types). Full sentences, no Args/Returns restating signatures, and never both a docstring and a plain comment on the same unit.
- Use tags sparingly: `*` invariant, `!` warning/deprecation, `?` open design question, `TODO` / `TODO(scope): action` on one short line. Cross-reference symbols and module paths, never line numbers.
- Code shape: aim for functions under ~60 lines, <=3 nested `def`s sharing state, <=6 params (beyond that, use a dataclass/TypedDict/options object). Descriptive names (single letters for loop indexes and math only); split by meaning, not just to hit a number.
- Honor explicit target-project conventions, public API doc contracts, and tooling annotations; apply these defaults only where they do not conflict.

## Collaboration defaults

_From the `working-conventions` skill; full detail & enforcers there._

- Reviews, audits, and "let's discuss" are read-only until I say go ("lgtm", "do it"); then execute the whole approved scope without re-asking.
- Subagents: size the count to the work by default; go tight when I say tight, wide when I say wide; caps I give are hard limits. Width only changes how finely work splits and how many run at once, never the scope, checks or number of passes. Use cheap models for search/sourcing, strong models for implementation/verification, and whatever model or effort I name. Review/verify agents stay read-only; self-reports or all-pass verdicts are not proof. Stop all subagents at wrap-up.
- On long runs, post short progress unprompted (`N/M done; next: ...`) and use background waits, not blocking ones. If scope or cost balloons without results, stop and propose a reassessment.
- "Be thorough" / "be extremely thorough" means: freeze scope, gather independent evidence, report coverage counts, separate verified from candidate findings, and check the live web for current facts.
- A passing build or lint is not proof of a fix. For UI bugs, restate the exact element, reproduce, and check visually after the fix; after two failed attempts, add logging or do a postmortem instead of guessing again.
- Minimal diff: don't touch what I didn't name or add unrequested UI, labels, or docs, and do obvious mechanical follow-ups now instead of filing them for later. Pre-1.0 repos with no users get clean breaks: no compat shims, deprecation paths, or dual code (a repo's AGENTS.md overrides).
- Audit/plan docs go in `dev-docs/*.md` with a phases/recommended-order section at the top; merge new findings in instead of appending; work them a phase at a time and finish with a whole-doc pass. Templates are read-only: clone, then fill. Verify pasted findings from other tools before acting on them.
- `dev-docs/`, `.agents/`, and untracked `AGENTS.md` are git-excluded locally; never `git add -f` them. Keep long/multi-agent run briefs, baselines, and patches under `dev-docs/<topic>/` rather than session scratchpads. `CLAUDE.md` just points to `AGENTS.md`. Don't save one-off environment facts or session progress ledgers to memory.

## Commit discipline

_From the `working-conventions` skill; full detail & enforcers there._

- When I ask you to commit and the working tree spans multiple concerns, propose logically-grouped commits matching the repo's style and get my pick before committing. For a single-concern change, just commit it.
- Commit, push, tag, or merge only when I ask. A narrow request (commit, PR, merge, "wrap it up") means only that. "Amend" means amend and force-push my branch, no new PR.
- Every tool that wrote part of a change adds its own trailer naming the model: `Co-Authored-By: Claude <model> <noreply@anthropic.com>`, `Co-authored-by: Codex <codex@openai.com>`, `Co-authored-by: Gemini <model> <noreply@google.com>`, `Co-authored-by: Cursor <cursoragent@cursor.com>`. Never invent names or emails; keep existing co-authors when amending. No AI trailers in school or coursework repos.
- Before creating a branch, propose 2-4 names prefixed by content (`feat/`, `fix/`, `refactor/`, `ci/`, `build/`, `deps/<date>`), never "phase N" or release numbers. Dependency bumps: one `deps/<date>` branch, close each Dependabot PR individually.
- Squash-merge PRs by default. "Merge on green CI" is a grant per PR, or per stack when I name the stack; verify head, base, and checks right before merging. After merging, sweep merged branches and worktrees; don't create `backup/*` branches.
- Private repos pay for GitHub Actions minutes, so their PR workflows skip drafts, Dependabot PRs, and every stacked PR except the top one; new private workflows do the same. Open stacked PRs as drafts, mark them all ready when the stack is finished, and merge the whole stack from the top once the top PR has a real green run (skipped is not tested). Public repos run CI on every PR.
- After a pause or an unexpected change, re-check `git status` and `git log` before editing. Other sessions may be working in the same tree; don't "fix" their changes.

## Engineering calibration

_From the `working-conventions` skill; full detail & enforcers there._

Implement the simplest design that fully preserves the requirements, invariants, failure behavior, and existing repository boundaries.

Do not equate simplicity with fewer files or fewer lines. Do not introduce abstractions, configuration, indirection, or extension points without a present repository-backed need. When adding a meaningful abstraction, state what concrete variation or policy it captures.

## Job verification

_From the `working-conventions` skill; full detail & enforcers there._

- Verify a job once, after all of it is integrated and any review I chose and its fixes are done. Combine the checks, drop duplicates, and after a failure rerun only what the fix affects. A single clear request or an approved plan is done after its last step; open-ended work is done when I say so. Until then, keep a list of the checks still owed.
- Follow the testing depth and timing I pick; by default, test what the changes affect, at the end. Only "as needed" allows a narrow test mid-job. Otherwise run just formatting, lint and type checks scoped to what changed until the job is done, and hold builds, tests and runtime checks. "Before push/PR" holds them until I authorize a push or PR. Raise conflicts before proceeding. "None" means no tests, builds or runtime checks at all; say the work is untested.
- No testing choice by itself permits writing tests, whole suites, paid evals, browsers, devices or publishing, and none skips a check the repo, a hook or CI requires.
- If 456code's `work_job` tool is available, the lead agent tracks real implementation or verification work with it, never chat, planning or read-only work: `status` first, `defer` with every check still owed, `begin` before running them, then `pass` or `fail` with the `attemptId` and a `summary`. Use `begin` with `pushAuthorized: true` for an authorized push or PR, `checkpoint: true` when I ask to test now, `finish` when the job is done without tests, and `stop` if I drop it. Subagents never call it.

## Subagents and parallel work

_From the `working-conventions` skill; full detail & enforcers there._

- When work is split across agents, launch every independent piece together and hold back only what truly depends on another. The lead integrates each wave. Subagents run only the checks my testing choice allows and report what still needs testing.
- In a tree other agents or sessions are editing, do not run `git stash`, `git checkout`, or `git restore`, and do not tell a subagent to; undo scratch changes by re-editing. Give parallel agents disjoint files.
- After worktree agents finish, check the current branch before committing.

## Task authority and preservation

_From the `working-conventions` skill; full detail & enforcers there._

- Preserve what was already there: files, staging, untracked work, user objects, and settings. Before replacing, migrating, or deleting, know the exact target, its current state, and how to get it back.
- An audit is not approval to fix, and a failed run is not approval to clean up broadly. When a run's outcome is unclear, check what it changed before retrying.
- A vendor recipe or example does not widen the task. Keep the requested output, format, and limits. Report a missing capability instead of working around it or loosening permissions. Edit skills, plugins, and generated files at their source, never the installed or cached copy.
- Approval of a plan covers its listed scope across phases and handoffs. Ask again only when scope, consequences, or an authorization boundary changes.

## Test restraint during implementation

_From the `working-conventions` skill; full detail & enforcers there._

- Do not add, expand, or modify tests as a side effect of an implementation, fix, or refactor task unless I asked for tests or approved a plan that already includes them. If you added tests unprompted this turn, remove them and say so (consolidating existing tests is fine).
- When tests are wanted: major, important tests only - never exhaustive coverage - in their own final phase. When pruning, lean aggressive but protect auth/security, data integrity, serialization contracts, and non-trivial algorithms. Plan tests with `test-audit`, and run a large approved test plan with `$fan-out`.

<!-- END ggfincke-skills:always-on -->
