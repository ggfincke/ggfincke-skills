---
name: architecture-review
description: Review a codebase's architecture and produce an evidence-based target architecture and migration plan for subsystem boundaries, dependency direction, state ownership, runtime/data flow, and package or directory layout. Use when asked for an architecture review, codebase restructuring, module/package reorganization, or layer/boundary evaluation. Not for cleanup, overengineering, or cross-file duplication within current boundaries (use simplification-review).
---

# Architecture Review

Evaluate whether a system's boundaries, dependencies, ownership, runtime flows, and layout fit its real responsibilities, and propose the smallest structural change that fixes proven friction. Reorganization is a remedy, not the goal.

## Scope and output

- Default to the whole codebase when unqualified; honor narrower module, subsystem, or diff scopes (mapping enough surrounding edges for context).
- **Narrow subsystem:** report directly in chat.
- **Whole-codebase or multi-subsystem review:** clone [the packaged template](assets/templates/architecture-review-template.md) to `dev-docs/architecture-review-YYYY-MM-DD.md` as the single living plan.

## What to inspect

1. **Boundaries & ownership:** split responsibilities, mixed policy/mechanism, unclear state or lifecycle owners, mismatched public surfaces.
2. **Dependencies & contracts:** cycles, inverted dependencies, deep imports, unstable barrels, cross-layer leakage, contracts owned by consumers instead of providers.
3. **Runtime & data flow:** orchestration in the wrong layer, redundant boundary transforms, hidden side effects, persistence/integration details leaking upward.
4. **Packages, modules & layout:** artificial fragmentation, grab-bag modules, false package splits, poor colocation of code, tests, config, and docs.
5. **Evolution & operability:** common changes spanning unrelated areas, boundaries that block isolated testing or conflict with stated roadmap needs.

Keep general bug, security, perf, or test-coverage audits out of scope unless the architecture itself causes or amplifies them; route local cleanup and duplication to `simplification-review`.

## Rules

- No fashionable patterns without repo-specific evidence: never propose microservices, queues, service/repository layers, or feature folders by default.
- File size, directory symmetry, nesting depth, and naming taste alone are not architectural findings; prove distinct responsibilities or change boundaries.
- Never propose a new layer, package, or abstraction without naming the boundary it protects and the dependency it improves.
- Verify every candidate against live imports, runtime wiring, build/package config, dynamic discovery, tests, and deployment config; record refuted ideas in **Considered & rejected**.
- Classify each finding's change class (`physical-only`, `internal contract`, `public contract`, `persistent data`, or `runtime/deployment`) and risk (`Low / Medium / High`). Never hide public-contract or data changes inside a "reorganization" group.
- Sequence migration groups so the codebase stays buildable and testable at every step: mechanical relocations and dependency rules first, internal boundaries next, public contracts or data/runtime changes last.

## After approval

Execute migration groups in dependency order and update the review ledger; use `$fan-out` only for groups that are genuinely independent.
