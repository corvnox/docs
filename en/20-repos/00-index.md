# Repository index

Corvnox Terminal is split by layer so each boundary has an owner, a contract and a build manual. Repos below are listed by dependency order; see [Architecture layer model](../10-architecture/01-layer-model.md) for the graph.

## Current local staging layout

- `docs/` — this bilingual construction manual (docs meta repo).
- `kernel/` — single-crate kernel repo (`Cargo.toml`, `src/`, `tests/`, `docs/` at repo root; package `corvnox-kernel`).
- `libs/` — temporary workspace grouping libraries that may split into independent repos: `libs/types/`, `libs/text/`, `libs/vt/`; each has `Cargo.toml`, `src/`, `tests/`, `docs/`; workspace docs live in `libs/docs/`; they keep `corvnox-*` package names.
- `input/` — separate `corvnox-input` repo (`src/`, `tests/`, `docs/`), independent from kernel.
- `cli/` — separate `corvnox-cli` repo (`corvnox` binary: replay/snapshot/parse, docs/).
- `render/` — separate `corvnox-render` repo (software renderer + PPM, docs/).
- Every repo/folder above carries its own `docs/` with bilingual EN/ES index, specification, build, usage and requirements.
- Structural trees in repo manuals describe the target crate/repo layout; early repos may be single-crate until split.

## Root repos

- [corvnox-platform](corvnox-platform.md) — PTY abstraction + Unix/Windows/macOS adapters, serial/replay, signals, XKB, clipboard/IME/DPI helpers.
- [corvnox](corvnox.md) — organization meta repo (docs, ADRs, governance, templates, shared CI).

## Groups

| Group | Repos |
|---|---|
| [core](core/00-index.md) | [corvnox-types](core/corvnox-types.md) · [corvnox-text](core/corvnox-text.md) · [corvnox-vt](core/corvnox-vt.md) · [corvnox-input](core/corvnox-input.md) · [corvnox-kernel](core/corvnox-kernel.md) |
| [render](render/00-index.md) | [corvnox-render](render/corvnox-render.md) · [corvnox-graphics](render/corvnox-graphics.md) · [corvnox-media](render/corvnox-media.md) |
| [runtime](runtime/00-index.md) | [corvnox-config](runtime/corvnox-config.md) · [corvnox-session](runtime/corvnox-session.md) · [corvnox-extensions](runtime/corvnox-extensions.md) |
| [apps](apps/00-index.md) | [corvnox-app-window](apps/corvnox-app-window.md) · [corvnox-app-console](apps/corvnox-app-console.md) · [corvnox-app-web](apps/corvnox-app-web.md) · [corvnox-cli](apps/corvnox-cli.md) |

## Common manual template (every repo)

1. **Purpose/layer** (README first paragraph + license line).
2. **Structural tree** by responsibility (folders/files; no dumping grounds). `src/` follows [Code structure — RFMT](../40-standards/05-code-structure.md).
3. **What belongs where** (boundaries/non-goals; unsafe/FFI/codec rules).
4. **Contracts and boundaries** (traits/messages/versioning; dependency direction).
5. **Construction manual** (how to add features/tests/fixtures without breaking layers).
6. **Quality gates** (tests/fuzz/bench/security/platform).

## Dependency order for building

`corvnox-types` → `corvnox-text` → `corvnox-vt` → `corvnox-kernel`; `corvnox-input` (types only) → `corvnox-platform` / `corvnox-render` / `corvnox-graphics` → `corvnox-config` / `corvnox-session` / `corvnox-media` / `corvnox-extensions` → apps (`app-window`, `app-console`, `app-web`, `cli`). `corvnox` meta is independent (docs/CI only).

Phase gates for when each repo becomes non-trivial are in [Roadmap](../10-architecture/05-roadmap.md). [Español](../../es/20-repos/00-index.md).
