# Repository index


Corvnox Terminal is split by layer so each boundary has an owner, a contract and a build manual. Repos below are listed by dependency order; see [Architecture layer model](../10-architecture/01-layer-model.md) for the graph.

## Naming

- Repositories live in the `corvnox` organization and use **single-word names without the organization prefix or hyphenated compounds**: `docs`, `libs`, `kernel`, `input`, `cli`, `render`, `platform`, `session` (and future repos `types`, `text`, `vt`, `window`, `console`, `web`, `gpu`, ...). Never name a repo `corvnox-*`, `app-*` or `*-gpu`.
- A single-crate repo keeps `Cargo.toml`, `src/` and `tests/` at the repo root. A multi-crate workspace uses short crate directories (`crates/<name>` or `<name>/` at the workspace root, as `types/`, `text/`, `vt/` in the temporary `libs` workspace); crate directories never carry `corvnox-`.
- `libs` remains a temporary workspace for now; long term each library becomes its own repo with its own root `src/`.
- `corvnox-*` is reserved for Cargo package names and imports (`corvnox-kernel`, `corvnox_pty`) unless a separate decision renames packages; directories and repositories never use it.

## Current local staging layout

- `docs/` — this bilingual construction manual (docs meta repo).
- `kernel/` — single-crate kernel repo (`Cargo.toml`, `src/`, `tests/`, `docs/` at repo root; package `corvnox-kernel`).
- `libs/` — temporary workspace grouping libraries that may split into independent repos: `libs/types/`, `libs/text/`, `libs/vt/`; each has `Cargo.toml`, `src/`, `tests/`, `docs/`; workspace docs live in `libs/docs/`; they keep `corvnox-*` package names; long term each library becomes its own repo with root `src/`.
- `input/` — repo `input` (package `corvnox-input`; `src/`, `tests/`, `docs/`), independent from kernel.
- `cli/` — repo `cli` (package `corvnox-cli`; binary `corvnox`: replay/snapshot/parse, docs/).
- `render/` — repo `render` (package `corvnox-render`; software renderer + PPM, docs/).
- `platform/` — OS/PTY adapter repo, single crate at root (package `corvnox-platform`; `src/pty/` portable contracts and `src/unix/` backend).
- `session/` — direct-mode session host repo, single crate at root (package `corvnox-session`; `Cargo.toml`, `src/`, `tests/`).
- `graphics/` — local bounded image protocol repo (package `corvnox-graphics`; PNG/zlib/Sixel/Kitty/iTerm2 store, docs/, zero external crates).
- `skins/` — interchangeable UI skin and module profile repo (package `corvnox-skins`; macOS Terminal/iTerm2/kitty/PowerShell, docs/, zero dependencies).
- `window/` — Linux desktop GUI host (package `window`; skins, modules, image pipeline, wgpu, docs/).
- Every repo/folder above carries its own `docs/` with bilingual EN/ES index, specification, build, usage and requirements.
- Structural trees in repo manuals describe the target crate/repo layout; early repos may be single-crate until split.

## Root repos

- [platform](platform.md) — PTY abstraction + Unix/Windows/macOS adapters, serial/replay, signals, XKB, clipboard/IME/DPI helpers.
- [docs](docs.md) — organization meta repo (this bilingual manual; ADRs, governance, templates and shared CI targets).

## Groups

| Group | Repos |
|---|---|
| [core](core/00-index.md) | [types](core/types.md) · [text](core/text.md) · [vt](core/vt.md) · [input](core/input.md) · [kernel](core/kernel.md) |
| [render](render/00-index.md) | [render](render/render.md) · [graphics](render/graphics.md) · [media](render/media.md) |
| [runtime](runtime/00-index.md) | [config](runtime/config.md) · [session](runtime/session.md) · [extensions](runtime/extensions.md) |
| [apps](apps/00-index.md) | [window](apps/window.md) · [console](apps/console.md) · [web](apps/web.md) · [cli](apps/cli.md) |

## Common manual template (every repo)

1. **Purpose/layer** (README first paragraph + license line).
2. **Structural tree** by responsibility (folders/files; no dumping grounds). `src/` follows [Code structure — RFMT](../40-standards/05-code-structure.md).
3. **What belongs where** (boundaries/non-goals; unsafe/FFI/codec rules).
4. **Contracts and boundaries** (traits/messages/versioning; dependency direction).
5. **Construction manual** (how to add features/tests/fixtures without breaking layers).
6. **Quality gates** (tests/fuzz/bench/security/platform).

## Dependency order for building (Cargo package names)

`corvnox-types` → `corvnox-text` → `corvnox-vt` → `corvnox-kernel`; `corvnox-input` (types only) → `corvnox-platform` / `corvnox-render` / `corvnox-graphics` / `corvnox-skins` → `corvnox-config` / `corvnox-session` / `corvnox-media` / `corvnox-extensions` → apps (`window`, `console`, `web`, `cli`). `docs` meta is independent (docs/CI only).

Phase gates for when each repo becomes non-trivial are in [Roadmap](../10-architecture/05-roadmap.md). [Español](../../es/20-repos/00-index.md).
