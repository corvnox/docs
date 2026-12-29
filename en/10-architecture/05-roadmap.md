# Roadmap — phases and exit gates

Each phase ends with a usable deliverable and a gate; do not start the next phase's non-essential work early. Repos are listed in `20-repos/`.

## Local status (2026-12-28)

Staging contains the Phase 1 libraries (`libs/{types,text,vt}`, `kernel`, `input`, `cli`) and the Phase 2 repos present (`platform`, `render`, `fonts`, `graphics`, `skins`, `window`, `session`); each has bilingual docs and a fmt/clippy/test CI workflow, and `docs` runs the docs checker in CI. `session` is still a direct-mode one-pane host with opt-in shell integration scripts and terminfo sources. Multi-pane layouts, detach/reattach, persistence, IPC/daemon, full graphics/media conformance matrices and external fuzzing baselines remain pending.

## Phase 0 — Decisions and scaffolding

- Write ADRs: license, repo layout, parser choice (`vte` + `libghostty-vt` oracle), renderer stack, config format, plugin runtime.
- Create `docs` meta repo with docs, templates, CI reusable workflows; create empty repos for Phase 1.
- Set up golden transcript harness and fuzz targets.
- **Gate:** ADRs approved; CI (fmt/clippy/test/deny/deps) green on skeleton; docs README complete.

## Phase 1 — Kernel without a window (weeks 1-4)

- `types`, `text`, `vt`, `input`, `kernel`, `cli` (replay/snapshot headless).
- Parser/sequence coverage, screen semantics, SGR/colors, Unicode width/grapheme, resize/reflow, input encoding (legacy + Kitty + mouse/paste/focus), OSC 7/8/52(policy)/133/9;4.
- **Gate:** golden corpus (chunk split at every byte), fuzz clean, vttest/esctest2/tack baseline, real app PTY tests (vim, less, htop, fzf, dialog, tmux), headless benchmarks published.

## Phase 2 — Desktop terminal MVP (weeks 4-10)

- `platform` (Unix first; replay/pty + termios/signals/SIGWINCH), `render` (contract + software + text engine), `gpu` (wgpu), `session` (direct mode, tabs/splits), `config`, `window` (Linux X11/Wayland).
- Title bar modes (native/hidden/tabs/custom) and config hot reload; copy/paste; mouse; themes; terminfo install helper; truecolor.
- **Gate:** daily-drivable on Linux; restart/termios restore; startup/latency/memory/frame budgets measured; theme imports; no core dependency violations.

## Phase 3 — Graphics and media seam (weeks 8-14)

- `graphics`: image store/quotas; iTerm2 OSC 1337; Sixel streaming; Kitty graphics (transmit/place/delete/query/chunking/zlib/placeholders; animation/compose/relative placements second pass).
- `media` trait + local image/GIF/APNG preview + fallback ladder; capability detection; tmux/zellij/SSH tests.
- **Gate:** `kitten icat`/`img2sixel`/`imgcat` matrix, hostile fixtures/fuzz, memory eviction, performance budgets, security review.

## Phase 4 — Sessions, daemon, IPC (weeks 12-18)

- `session`: session/tabs/panes/layout/persistence plus IPC protocol/auth/events/MCP bridge types, daemon (systemd user service, detach/reattach, remote stdio/SSH attach), and shell integration scripts; split IPC/daemon into separate repos if the boundary grows.
- OSC 133 command blocks/prompt navigation; per-client permissions/read-only/own-pane scoping; audit log.
- **Gate:** detach/reattach survives client crash; IPC auth/permission/fuzz tests; control API + CLI tests; no latency regression in direct mode.

## Phase 5 — Extensions and customization (weeks 16-24)

- `extensions`: plugin API 1.0 (WIT), Wasmtime/Extism host, capability broker, manifests/signing/dev CLI, examples; out-of-process JSON-RPC bridge; C ABI `ffi` first version.
- Declarative packs, trusted Lua/Rhai config hooks, command palette/workflows; first-party plugins (status/git/command blocks/media preview) dogfood the API.
- **Gate:** API compatibility tests (N/N-1), denial/timeout/crash isolation, no permission expansion on update, docs/tutorials, security review.

## Phase 6 — Media/video (weeks 20-28)

- `media`: local media plane (`MediaRenderer`/`MediaSession`/`MediaSurface`), optional FFmpeg backend (feature-gated/out-of-process), hardware decode later, audio optional off by default, pause-on-hidden, quotas, fallback transports.
- **Gate:** local preview/playback, hostile media, CPU/GPU/bandwidth measurements, reduced motion/accessibility, no HD-over-PTY claims.

## Phase 7 — Console, cross-platform, ecosystem (continuous)

- `console` (KMS/DRM + software + evdev/XKB; installer/recovery/serial; QEMU tests), macOS/Windows platform + native chrome/IME, `web`, release engineering, registry/marketplace governance when ready.
- **Gate:** VM boot/installer/serial evidence, macOS/Windows smoke tests, signed reproductions/SBOM, published conformance/benchmark reports.

## Ongoing non-goals

No OS kernel; no DRM/streaming media; no tmux clone; no native third-party plugin ABI; no remote TCP control by default; no unmeasured performance claims.
