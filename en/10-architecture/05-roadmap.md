# Roadmap — phases and exit gates

Each phase ends with a usable deliverable and a gate; do not start the next phase's non-essential work early. Repos are listed in `20-repos/`.

## Local status (2026-12-24)

Local staging has Phase 1/2 repos and docs in progress; Phase 0 ADRs/CI scaffolding is not complete. Kernel golden and property tests pass (27 test files, 114 tests); fuzz, external conformance baselines, the real-app PTY matrix and benchmarks are pending.

## Phase 0 — Decisions and scaffolding

- Write ADRs: license, repo layout, parser choice (`vte` + `libghostty-vt` oracle), renderer stack, config format, plugin runtime.
- Create `corvnox` meta repo with docs, templates, CI reusable workflows; create empty repos for Phase 1.
- Set up golden transcript harness and fuzz targets.
- **Gate:** ADRs approved; CI (fmt/clippy/test/deny/deps) green on skeleton; docs README complete.

## Phase 1 — Kernel without a window (weeks 1-4)

- `corvnox-types`, `corvnox-text`, `corvnox-vt`, `corvnox-input`, `corvnox-kernel`, `corvnox-cli` (replay/snapshot headless).
- Parser/sequence coverage, screen semantics, SGR/colors, Unicode width/grapheme, resize/reflow, input encoding (legacy + Kitty + mouse/paste/focus), OSC 7/8/52(policy)/133/9;4.
- **Gate:** golden corpus (chunk split at every byte), fuzz clean, vttest/esctest2/tack baseline, real app PTY tests (vim, less, htop, fzf, dialog, tmux), headless benchmarks published.

## Phase 2 — Desktop terminal MVP (weeks 4-10)

- `corvnox-platform` (Unix first; replay/pty + termios/signals/SIGWINCH), `corvnox-render` (contract + software + text engine), `corvnox-render-gpu` (wgpu), `corvnox-session` (direct mode, tabs/splits), `corvnox-config`, `corvnox-app-window` (Linux X11/Wayland).
- Title bar modes (native/hidden/tabs/custom) and config hot reload; copy/paste; mouse; themes; terminfo install helper; truecolor.
- **Gate:** daily-drivable on Linux; restart/termios restore; startup/latency/memory/frame budgets measured; theme imports; no core dependency violations.

## Phase 3 — Graphics and media seam (weeks 8-14)

- `corvnox-graphics`: image store/quotas; iTerm2 OSC 1337; Sixel streaming; Kitty graphics (transmit/place/delete/query/chunking/zlib/placeholders; animation/compose/relative placements second pass).
- `corvnox-media` trait + local image/GIF/APNG preview + fallback ladder; capability detection; tmux/zellij/SSH tests.
- **Gate:** `kitten icat`/`img2sixel`/`imgcat` matrix, hostile fixtures/fuzz, memory eviction, performance budgets, security review.

## Phase 4 — Sessions, daemon, IPC (weeks 12-18)

- `corvnox-session` workspace crates: session/tabs/panes/layout/persistence, `corvnox-ipc` protocol/auth/events/MCP bridge types, `corvnox-daemon` (systemd user service, detach/reattach, remote stdio/SSH attach), shell integration scripts.
- OSC 133 command blocks/prompt navigation; per-client permissions/read-only/own-pane scoping; audit log.
- **Gate:** detach/reattach survives client crash; IPC auth/permission/fuzz tests; control API + CLI tests; no latency regression in direct mode.

## Phase 5 — Extensions and customization (weeks 16-24)

- `corvnox-extensions`: plugin API 1.0 (WIT), Wasmtime/Extism host, capability broker, manifests/signing/dev CLI, examples; out-of-process JSON-RPC bridge; C ABI `corvnox-ffi` first version.
- Declarative packs, trusted Lua/Rhai config hooks, command palette/workflows; first-party plugins (status/git/command blocks/media preview) dogfood the API.
- **Gate:** API compatibility tests (N/N-1), denial/timeout/crash isolation, no permission expansion on update, docs/tutorials, security review.

## Phase 6 — Media/video (weeks 20-28)

- `corvnox-media`: local media plane (`MediaRenderer`/`MediaSession`/`MediaSurface`), optional FFmpeg backend (feature-gated/out-of-process), hardware decode later, audio optional off by default, pause-on-hidden, quotas, fallback transports.
- **Gate:** local preview/playback, hostile media, CPU/GPU/bandwidth measurements, reduced motion/accessibility, no HD-over-PTY claims.

## Phase 7 — Console, cross-platform, ecosystem (continuous)

- `corvnox-app-console` (KMS/DRM + software + evdev/XKB; installer/recovery/serial; QEMU tests), macOS/Windows platform + native chrome/IME, `corvnox-app-web`, release engineering, registry/marketplace governance when ready.
- **Gate:** VM boot/installer/serial evidence, macOS/Windows smoke tests, signed reproductions/SBOM, published conformance/benchmark reports.

## Ongoing non-goals

No OS kernel; no DRM/streaming media; no tmux clone; no native third-party plugin ABI; no remote TCP control by default; no unmeasured performance claims.
