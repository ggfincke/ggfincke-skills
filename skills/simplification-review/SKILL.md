---
name: simplification-review
description: Review a diff, module, or whole codebase for behavior-preserving simplifications, overengineering, dead code, and cross-file duplication or drift, then propose a grouped, risk-rated plan before editing. Use when asked to simplify code, consolidate or dedupe across files, check if code is overengineered, find dead code, or plan a cleanup refactor. Not for system boundaries or layering redesign (use architecture-review).
---

# Simplification Review

Find what can be simplified, deduplicated, consolidated, or deleted without changing external behavior, verify every claim against live code, and propose a grouped plan before editing.

## Scope and output

- Default to the current change set (`git diff` or `git diff main...HEAD`) unless a wider target is named.
- **Scoped diff or a few files:** report directly in chat.
- **Whole-repo or multi-module consolidation pass:** clone [the packaged template](assets/templates/simplification-review-template.md) to `dev-docs/simplification-review-YYYY-MM-DD.md` as the single living plan (do not create separate commit-plan or action-group files).

## What to look for

- **Duplication and drift:** parallel implementations, copy-pasted helpers, constant/config/type drift, or an identical micro-pattern at 3+ live sites (fewer than 3 is premature abstraction).
- **Overengineering and indirection:** single-use abstractions, wrappers that add vocabulary without policy, speculative config or extension points, unused generic flexibility, and artificial file fragmentation.
- **Code quality and dead code:** confusing control flow, avoidable nesting, unused exports/files/params (propose deleting outright in pre-1.0 repos), over-exported symbols, and duplicated test setup.
- **Hot-path efficiency:** repeated expensive lookups, unnecessary recomputation or allocations, avoidable I/O, or wasteful renders on real hot paths only.

## Rules

- Preserve external behavior, public APIs, data shapes, outputs, side effects, error semantics, and user-facing strings unless explicitly asked.
- Verify every candidate against live code before presenting:
  - **Dead / unused:** grep the whole repo (including tests, dynamic/string-key access, and re-exports) before claiming it is unused.
  - **Duplicate / mergeable:** prove the implementations are behavior-identical on inputs, edge cases, and side effects; intentional divergence is not a merge.
  - **Faster / cleaner:** confirm a hot path before claiming a perf win, and never trade readability for fewer lines.
- Do not split cohesive files on line count alone, and do not remove defensive logic unless you can prove it is redundant.
- Keep architecture and layering redesigns out of scope; point those to `architecture-review`.

## Output

Group confirmed findings into commit-sized, risk-ordered action groups (low-risk local cleanups first, cross-cutting merges later). For each finding give location, issue, proposed change, risk (`low / medium / high`), and confidence (`low / medium / high`).

Always include:
- **Considered & rejected:** candidates you checked and ruled out, with the evidence that settled them so they are not re-raised.
- **Not worth doing:** tempting changes deliberately skipped (e.g. a 2-site helper or splitting a cohesive file).

Wait for approval ("apply all low-risk", "do Group A", "show diffs first", etc.). For a large approved set of independent groups, `$fan-out` can run them in parallel; keep coupled groups together.
