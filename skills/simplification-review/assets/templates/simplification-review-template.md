# Simplification & Consolidation Review ([Project Name])

**Date:** [Date]
**Scope:** [Repo / module / branch surface reviewed, with exclusions named]
**Mode:** Read-only review until action groups are approved

## Summary

- **Confirmed findings:** [Count] across [areas]
- **Highest-value cleanups:** [Top 1-3 groups]
- **Biggest risks:** [Areas that need careful sequencing]
- **Recommended first step:** [Group A or open decision]

## Relevant Map

_Only the entry points, shared utilities, and parallel paths needed to ground the findings._

- `[path/to/file]` - [role or overlap]

## Finding Index

| ID | Area | Finding | Risk | Confidence | Group | Status |
| -- | ---- | ------- | ---- | ---------- | ----- | ------ |
| F1 | [Area] | [Short title] | [Low/Med/High] | [H/M/L] | A | Proposed |

## Findings

### F1. [Finding title]

- **Locations:** `[path:symbol]`, `[path:symbol]`
- **Risk / Confidence / Group:** [Low/Med/High] / [H/M/L] / [A]
- **Issue:** [Duplication, drift, overengineering, dead code, complexity, or hot-path cost]
- **Evidence:** [Live references, callers, or behavioral equivalence check]
- **Proposed change:** [Behavior-preserving fix; what must stay unchanged]
- **Validation:** [Tests or commands to run after editing]

## Considered & Rejected

_Checked against live code and discarded so they are not re-raised next pass._

- **[Candidate]** - [false positive / intentional divergence / live caller found], with evidence.

## Not Worth Doing

- **[Tempting cleanup]** - [why status quo is better here].

## Action Groups (Implementation Plan)

### Group A: [Theme] ([Risk])

- **Findings:** [F1, F2]
- **Status:** Proposed / Approved / Done / Deferred
- **Files:** `[path]` - [change]
- **Validation:** [commands]
- **Notes / Deviations:** [empty until implemented]

## Recommended Sequence

1. **Phase 1 (Low risk):** [Groups] - [why first]
2. **Phase 2 (Medium/High risk):** [Groups] - [dependencies or decisions]

## Verification & Limitations

- **Checks run:** [greps, reads, tests]
- **Not run / excluded:** [scope left out or runtime checks unavailable]
