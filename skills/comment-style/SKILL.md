---
name: comment-style
description: Apply house comment and code-shape conventions when adding or revising comments, docstrings, file headers, or function structure in any language, or wiring their enforcement. Covers the copyable ESLint and Python/Swift checkers and the Ruff shape rules.
user-invocable: false
---

# Comment Style

A comment is a short note above a unit so a glance explains what it does and why it is shaped that way. Caps keep it that way: when a note outgrows them, the detail belongs in a type or a maintained doc, not a longer comment. Docstrings / TSDoc / `///` are a normal tool on functions and types, also capped. The principles below are uniform across languages; only enforcement differs (see `references/` + `assets/`).

## Core rules

<!-- always-on:start title="Comment style" -->

- Every covered file starts with two comment lines: repo-relative path (or destination path for copyable assets), then a lowercase untagged purpose phrase. Shebangs stay above; no module docstrings.
- Plain `#` / `//` comments are lowercase, casual, above the unit (never side comments), and explain what/why without restating signature types. Caps: 3 lines per block, 2 for `*` / `!` / `?` tags. Natural abbreviations (`&`, `w/`, `w/o`, `config`, `params`) are welcome; use ASCII `->` and no em dashes.
- Detail that outgrows caps goes into types first (TypedDict / dataclass / interface with one-line field comments), then a tracked doc (`NOTES.md` or `docs/`) linked with one pointer line; never point into gitignored `dev-docs/`.
- Docstrings / TSDoc / `///` are welcome when earned: one summary sentence, optional blank line and short body (caps: 5 lines on functions, 8 on classes/types). Full sentences, no Args/Returns restating signatures, and never both a docstring and a plain comment on the same unit.
- Use tags sparingly: `*` invariant, `!` warning/deprecation, `?` open design question, `TODO` / `TODO(scope): action` on one short line. Cross-reference symbols and module paths, never line numbers.
- Code shape: aim for functions under ~60 lines, <=3 nested `def`s sharing state, <=6 params (beyond that, use a dataclass/TypedDict/options object). Descriptive names (single letters for loop indexes and math only); split by meaning, not just to hit a number.
- Honor explicit target-project conventions, public API doc contracts, and tooling annotations; apply these defaults only where they do not conflict.

<!-- always-on:end -->

## Placement

```
# normalize payload before validation      <- correct: on the line above
payload = normalize(raw)

payload = normalize(raw)  # normalize ...   <- wrong: side comment
```

## Caps

| Construct                                   | Cap                  |
| ------------------------------------------- | -------------------- |
| plain comment block (consecutive lines)     | 3 lines              |
| `*` / `!` / `?` tag plus continuation lines | 2 lines              |
| `TODO` line                                 | 1 line, not counted  |
| function / method docstring or TSDoc        | 5 content lines      |
| class / interface / enum / type docstring   | 8 content lines      |

A blank line, a tooling directive, or a code line ends a block. Splitting one note into two blocks with a blank line to dodge the cap defeats the rule; move the detail instead.

## Plain comments vs. block docs

Pick one per unit. A plain comment above a function is the light option. A docstring is better when the summary is a full sentence a reader (or tooling) wants attached to the symbol. Never write both.

A target project may require public API docblocks for its documentation pipeline. Follow that requirement, and scope any checker override to that surface.

Preserve annotations whose block syntax or placement carries type-checking, deprecation, or tooling meaning. Do not convert them to plain comments; the JavaScript/TypeScript exceptions are in `references/typescript.md`.

Put constructor-level behavior on the class docstring rather than repeating it on `__init__` or a constructor.

## Where long explanations go

1. **Types.** Shapes, fields, and keys belong in a TypedDict, dataclass, interface, or enum with a one-line comment per member. The type checker then keeps them honest.
2. **Names.** A step that needs narration becomes a named helper.
3. **Tracked docs.** Architecture, data layout, and multi-step rationale go to a maintained doc committed with the code: a per-area `NOTES.md` section named for the symbol, or a docs page. Leave one pointer line: `# detail: engine/NOTES.md#object_draw_tables`. A gitignored working-notes directory such as `dev-docs/` is never a pointer target, because the pointer would dangle for everyone else.
4. **Commit or PR.** Tradeoff history and "why not X" go there.

## Anti-patterns

- Comment essays above a function (the cap exists for these).
- Prose that documents a schema the code could declare as a type.
- Third file-header lines or tagged purpose phrases.
- Edge-case enumeration, step-by-step narration, or defensive "future-reader" notes.
- A docstring and a plain comment on the same unit.
- Args/Returns docstring sections that restate the signature.
- Legacy labels such as `NOTE:`, `HACK:`, `FIXME:`, or `FOOTGUN:`.
- Em dashes in comments or docstrings; rewrite the sentence.

## Expanded references

- `references/house-guide.md` - full house guide (headers, banners, tags, Cartographer, anti-patterns)
- `references/code-shape.md` - function size, nesting, params, naming, the Ruff/ESLint shape rules, & how to refactor toward them safely
- `references/formatting.md` - Prettier/Allman + Ruff formatting conventions and change hygiene
- `references/wiring-recipe.md` - how to install enforcers, npm scripts, lint-staged, and CI in a target repo
- `references/typescript.md` / `python.md` / `swift.md` - per-language specifics

**Status in this repository (ggfincke-skills):** **adopted** for comments: root Prettier/ESLint, Python Ruff + comment checker, `make check` format gates, pre-commit lint-staged, and CI format jobs are wired. The Ruff shape rules gate `scripts/`, `projects/`, and the Python checker asset, with `tests/` exempt. The core ESLint shape rules run as warnings on the rule assets until their existing hits are refactored. Skill `assets/` remain copyable for other repos (destination-path headers exempt from `file-header` here).

## Applying in a repo

Principles stay the same; pick the matching language guide and copy its enforcer from `assets/`:

- TypeScript -> `references/typescript.md`, `assets/eslint-rules/`
- Python -> `references/python.md`, `assets/check_comment_style.py`, optional `assets/check-python-style.sh` (Ruff + comment checker wrapper)
- Swift -> `references/swift.md`, `assets/check_comment_style.py` + `assets/swift/`
- Code shape -> `references/code-shape.md` (Ruff config for Python, core ESLint rules for TS)
- Formatting (TS/JS) -> `references/formatting.md` + `references/wiring-recipe.md`

`assets/` holds the actual enforcers to copy into a target repo. They are project-by-project wiring, not run by this skill.

Because they ship, their own headers name the destination path rather than their path in this repo - `# tools/check_comment_style.py`, `# scripts/checks/check-python-style.sh`, and `// eslint-rules/index.js`, which is where each lands once copied. A checker run over this repo will flag those; that is the exception above, not a violation. Update the header if you change where an asset is meant to land.
