# RFMT — Responsibility-First Modular Tree (code structure standard)

**Standard name:** **Responsibility-First Modular Tree (RFMT)**. **Normative for every Corvnox repo and crate.** Applies to `src/` (libraries, binaries, platform/FFI crates, plugin crates). The path must reveal responsibility; every hand-written `.rs` file stays at **<=100 lines**; splitting is mechanical and recursive, not a later rewrite. The model is similar to `xfetch-cli/xfetch` (`main`): small files, deep responsibility folders, and `mod.rs` files used only for formal imports/exports and module wiring.

## Grammar

```text
src/
├── lib.rs / main.rs          # entry only: mod/use/pub use; <=100 lines; no business logic
├── <responsibility>.rs       # only if cohesive and <=100 lines; otherwise promote to a folder
├── <responsibility>/         # first level = one responsibility (parser, screen, protocol...)
│   ├── mod.rs                # wiring only: mod/use/pub use/cfg; target <=30 lines, always <=100
│   ├── <file>.rs             # one coherent part; strictly <=100 lines
│   ├── <subresponsibility>/  # created when a file exceeds 100 lines or mixes concerns
│   │   ├── mod.rs            # wiring/exports only
│   │   ├── <file>.rs         # specific part; <=100 lines
│   │   └── <subsubresponsibility>/ # repeat while any file still exceeds 100 lines
│   │       ├── mod.rs
│   │       └── <specific>.rs
│   └── ...
└── <responsibility>/...
```

## Core rules

1. **Strict 100-line limit.** Every hand-written `.rs` file (`lib.rs`, `main.rs`, `mod.rs`, tests and leaf files) must be **<=100 lines**. A single-file responsibility may stay as `src/<responsibility>.rs` only while it is one cohesive concept and <=100 lines; otherwise create a folder immediately. There is no "slightly over" allowance and no 200/300-line review target.
2. **`mod.rs` is wiring only.** It may contain `mod`, `pub mod`, `use`, `pub use` and `#[cfg]` attributes for children/re-exports; no types, functions, constants or behaviour. Target <=30 lines and always <=100. One convention everywhere: `folder/mod.rs` + siblings (never mix `folder.rs` with `folder/` in the same crate).
3. **Split at 100 lines:** move `<file>.rs` into `<file_stem>/{mod.rs, <part>.rs, ...}` grouped by responsibility. If any resulting file still exceeds 100 lines, split it again into a subfolder with its own `mod.rs` and part files; repeat recursively until every file is <=100 lines. Never solve it by shrinking formatting only or merging unrelated parts.
4. **Recurse the same grammar:** `<responsibility>/<subresponsibility>/<subsubresponsibility>/.../specific.rs`. A folder with many files or mixed concerns must gain subfolders by name/responsibility (`screen/reflow/wide/break.rs`); stop only when each file is one coherent thing, <=100 lines, and the path reads like a sentence.
5. **Split by meaning, not only by line count.** Examples: `screen/reflow.rs` (wrap + scrollback join + damage reporting) -> `screen/reflow/{mod.rs, wrap.rs, scrollback.rs, damage.rs}`; `graphics/kitty.rs` (control + transmit + animation) -> `graphics/kitty/{mod.rs, control.rs, transmit.rs, animation.rs}`. Split earlier than 100 lines when two reasons to change appear.
6. **Files are named for their responsibility**, not by kind: `dirty.rs`, `wrap.rs`, `underline.rs`, `osc.rs`, `kitty.rs`, `sgr.rs` — never `utils.rs`, `helpers.rs`, `common.rs`, `misc.rs`, `impl.rs`, `manager.rs`, `stuff.rs`.
7. **No catch-all modules.** Shared code gets a named concept (`style.rs`, `metrics.rs`) or moves to the lower responsibility (`corvnox-types`); avoid sibling-file circular dependencies.
8. **One-way module dependencies.** Modules depend on lower/peer concepts in the layer, never upward (kernel must not import screen-facing protocol/render helpers); `lib.rs` re-exports only the intended public API.
9. **Visibility is deliberate:** private by default, `pub(super)`/`pub(crate)` when crossing one boundary, `pub` only for exports documented as API. No `pub use *` or prelude-style globs; re-export lists are explicit in `mod.rs`/`lib.rs`.
10. **Tests follow the same responsibility and the 100-line limit.** Small private unit tests may stay behind `#[cfg(test)] mod tests`; if the file or test module exceeds 100 lines, move them to `tests/` as files/subfolders split by responsibility (integration/golden; `tests/fixtures/` or repo-level `fixtures/` for shared data) or `benches/`/`fuzz/`, also <=100 lines per `.rs`; never hide business logic inside tests.
11. **Platform/unsafe/FFI:** OS-specific code lives in `platform-*`/`ffi/` crates or in OS-specific files/folders at adapter/host edges (`linux.rs`, `unix/`, `windows/`, `macos/`); `unsafe` is allowed only in platform/FFI crates, with `// SAFETY:` per block and tests; no `unsafe` in core crates. Feature-gated backends live in their own folder/file, not inline `cfg` branches through unrelated logic.
12. **Entry points stay thin:** `main.rs`/`lib.rs` parse/wire/launch only and stay <=100 lines; argument handling/commands live in `commands/<command>.rs` (or `cli/`), config in `config/`, app state in `app/`.

## File and module naming

- Folders/files `snake_case`, singular nouns for concepts (`parser`, `screen`, `cursor`, `selection`, `theme`), verbs only for action modules (`normalize`, `encode`, `parse`); tests `*_tests.rs` or under `tests/`; fixtures under `tests/fixtures/`.
- Every public module/folder has a doc comment or `README`-level doc explaining its one responsibility and non-goals.
- A module that only holds types is fine (`types.rs`/`model.rs` inside a responsibility); a repository-wide `types` crate is `corvnox-types`, not a dumping ground.

## Refactoring protocol

- Structure-only PRs move code, update imports/re-exports and tests; **no behavior changes** in the same PR. Add tests before the move when untested.
- Preserve public API via explicit re-exports in `mod.rs`/`lib.rs`; run `cargo semver-checks` on public libraries.
- Generated code, FFI mirrors and vendored code are the only exceptions; they need a note in the repo README/PR and an ADR if lasting, and must stay out of hand-written modules. Hand-written files have no 100-line exception.
- Any file >100 lines is a blocking review finding. A folder with >~10 unrelated files is a missing subresponsibility level.

## Review checklist (PRs touching `src/`)

- No hand-written `.rs` file exceeds 100 lines; entry points and `mod.rs` are wiring/imports/exports only.
- Files over 100 lines or with mixed concerns were split into `<name>/` and recursively into subresponsibility subfolders with `mod.rs` per level.
- File names predict content; no `utils.rs`/`helpers.rs`/`common.rs`/`misc.rs` catch-alls.
- Minimal visibility, explicit re-exports, one-way imports and no `unsafe` outside platform/FFI.
- Tests/fixtures live with the responsibility (split too if >100 lines); module doc comments state boundaries and non-goals.
