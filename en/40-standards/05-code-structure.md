# RFMT — Responsibility-First Modular Tree (code structure standard)

**Standard name:** **Responsibility-First Modular Tree (RFMT)**. **Normative for every Corvnox repo and crate.** Applies to `src/` (libraries, binaries, platform/FFI crates, plugin crates). The path must reveal responsibility; files stay small; splitting is mechanical, not a later rewrite.

## Grammar

```text
src/
├── lib.rs / main.rs          # entry only: module wiring + public re-exports; no business logic
├── <responsibility>.rs      # exception: single cohesive responsibility under ~100-200 lines; promote when it grows
├── <responsibility>/         # first level = one responsibility (parser, screen, protocol, input...)
│   ├── mod.rs                # folder index: `mod` declarations + curated re-exports; wiring only
│   ├── <file>.rs             # types/functions directly related to this responsibility
│   ├── <subresponsibility>/  # created when a responsibility needs its own sub-split
│   │   ├── mod.rs            # wiring only
│   │   ├── <file>.rs         # specific to that subresponsibility
│   │   └── <subsubresponsibility>/
│   │       ├── mod.rs
│   │       └── <specific>.rs # recursion continues while a subresponsibility grows
│   └── ...
└── <responsibility>/...
```

## Core rules

1. **First level is responsibility-oriented.** Multi-file or growing responsibilities are folders (`parser/`, `screen/`, `style/`, `protocol/`, `input/`). A **single-file responsibility** may remain `src/<responsibility>.rs` only while it is one cohesive concept under ~100-200 lines; promote it to `<responsibility>/<subresponsibility>/...` as soon as it grows, gains a second concern, or needs splitting. A tiny crate may keep one small file in `lib.rs` (<~150 lines).
2. **`mod.rs` is wiring, not code.** It declares child modules and curated re-exports only (target <=~30 lines); all behavior lives in named files. One convention everywhere: `folder/mod.rs` + siblings (no mixed `folder.rs` + `folder/` styles in the same crate).
3. **Files are named for their responsibility**, not by kind: `dirty.rs`, `wrap.rs`, `underline.rs`, `osc.rs`, `kitty.rs`, `sgr.rs` — never `utils.rs`, `helpers.rs`, `common.rs`, `misc.rs`, `impl.rs`, `manager.rs`, `stuff.rs`.
4. **Split when a file loses focus:** if a file exceeds ~100-200 lines, or mixes two reasons to change, or has unrelated public/private groups, create `<file_stem>/` as a subresponsibility folder with `mod.rs` plus specific files. No hard LOC limit: 100-200 is the review target; >300 needs a split or a PR explanation; repeated blocks of 50+ lines with one theme are an early split signal.
5. **Recurse the same grammar:** `<responsibility>/<subresponsibility>/<subsubresponsibility>/.../specific.rs`. Stop when each file is one coherent thing and the path still reads like a sentence (`screen/reflow/wide/break.rs`).
6. **Split by meaning, not by line count alone.** Examples: `screen/reflow.rs` (wrap + scrollback join + damage reporting) -> `screen/reflow/{mod.rs, wrap.rs, scrollback.rs, damage.rs}`; `graphics/kitty.rs` (control + transmit + animation) -> `graphics/kitty/{mod.rs, control.rs, transmit.rs, animation.rs}`.
7. **No catch-all modules.** Shared code gets a named concept (`style.rs`, `metrics.rs`) or moves to the lower responsibility (`corvnox-types`); avoid sibling-file circular dependencies.
8. **One-way module dependencies.** Modules depend on lower/peer concepts in the layer, never upward (kernel must not import screen-facing protocol/render helpers); `lib.rs` re-exports only the intended public API.
9. **Visibility is deliberate:** private by default, `pub(super)`/`pub(crate)` when crossing one boundary, `pub` only for exports documented as API. No `pub use *` or prelude-style globs; re-export lists are explicit in `mod.rs`/`lib.rs`.
10. **Tests follow the same responsibility:** small private unit tests may stay in the file behind `#[cfg(test)] mod tests`; when tests exceed ~100-200 lines or need fixtures, move to `tests/` (integration/golden; fixtures under `tests/fixtures/` or a repo-level `fixtures/` for shared large data) or `benches/`/`fuzz/` with descriptive names; never hide business logic inside tests.
11. **Platform/unsafe/FFI:** OS-specific code lives in `platform-*`/`ffi/` crates or in OS-specific files/folders at adapter/host edges (`linux.rs`, `unix/`, `windows/`, `macos/`); `unsafe` is allowed only in platform/FFI crates, with `// SAFETY:` per block and tests; no `unsafe` in core crates. Feature-gated backends live in their own folder/file, not inline `cfg` branches through unrelated logic.
12. **Entry points stay thin:** `main.rs`/`lib.rs` parse/wire/launch only; argument handling/commands live in `commands/<command>.rs` (or `cli/`), config in `config/`, app state in `app/`, never a 500-line `main.rs`.

## File and module naming

- Folders/files `snake_case`, singular nouns for concepts (`parser`, `screen`, `cursor`, `selection`, `theme`), verbs only for action modules (`normalize`, `encode`, `parse`); tests `*_tests.rs` or under `tests/`; fixtures under `tests/fixtures/`.
- Every public module/folder has a doc comment or `README`-level doc explaining its one responsibility and non-goals.
- A module that only holds types is fine (`types.rs`/`model.rs` inside a responsibility); a repository-wide `types` crate is `corvnox-types`, not a dumping ground.

## Refactoring protocol

- Structure-only PRs move code, update imports/re-exports and tests; **no behavior changes** in the same PR. Add tests before the move when untested.
- Preserve public API via explicit re-exports in `mod.rs`/`lib.rs`; run `cargo semver-checks` on public libraries.
- Any exception to this standard (generated code, FFI mirror, vendored code) needs a short note in the repo README/PR and, if lasting, an ADR.
- A file approaching 200 lines with two themes is a split, not a TODO. A folder with >~10 unrelated files is a missing subresponsibility level.

## Review checklist (PRs touching `src/`)

- First level follows rules 1-2: `lib.rs`/`main.rs` and `mod.rs` are wiring only; growing responsibilities are folders.
- File names predict content; no `utils.rs`/`helpers.rs`/`common.rs`/`misc.rs` catch-alls.
- Files past the split threshold or with mixed reasons use `<subresponsibility>/` recursively.
- Minimal visibility, explicit re-exports, one-way imports and no `unsafe` outside platform/FFI.
- Tests/fixtures live with the responsibility; module doc comments state boundaries and non-goals.
