# Principles — non-negotiable invariants

These rules apply to every repository, PR and ADR. Breaking one requires an explicit ADR approved by the maintainer.

## Architecture

1. **Minimal trusted kernel.** `corvnox-kernel` depends only on `corvnox-types`, `corvnox-text` and `corvnox-vt`; input encoding lives in the separate `corvnox-input` repo. No OS, filesystem, network, GPU, windowing, async runtime, plugin runtime or clock dependency. No `unsafe`.
2. **One-way dependencies.** `types → text → vt → kernel → protocol/render/session → adapters → hosts`; `input` depends on `types` and is composed by hosts/session. Core never imports renderer, platform or app crates. CI checks `cargo tree`/bans.
3. **Snapshot in, damage out.** Renderers consume an immutable screen snapshot + damage and never mutate or lock the kernel while drawing.
4. **Adapters behind traits.** PTY, window, GPU, clipboard, fonts, notifications, media and plugins are replaceable; tests use replay/null/software implementations.
5. **Headless first.** Parser, screen, input encoding, config, policy and plugin events must be testable without a PTY, GPU or window.

## Correctness and compatibility

6. **Streaming, bounded parser.** Chunk boundaries may split anywhere; OSC/DCS/APC payloads are streamed or capped; no panics/`unwrap` in input paths; no invented sequences/modes.
7. **Cells are grapheme clusters.** Width policy (ambiguous, CJK, emoji ZWJ/VS16, combining) is explicit and tested; never count bytes or `char`s for columns.
8. **Modern protocols are opt-in.** Kitty keyboard/graphics, sync output (`?2026`), grapheme clustering (`?2027`), mouse, focus and bracketed paste are negotiated; legacy remains the default.
9. **Compatibility is engineered.** terminfo entries, `xterm-256color` fallback, tmux/SSH nesting and real app matrices are release criteria.

## Security and resources

10. **Untrusted output.** Clipboard (OSC 52/5522), links (OSC 8), paste, titles, notifications, images/media and plugin calls are policy-gated; defaults are in `40-standards/02-security-model.md`.
11. **Capabilities, not ambient authority.** Clients, plugins and media decoders receive explicit permissions; no silent filesystem/network/process/clipboard access.
12. **Bound everything.** Params, payloads, scrollback, image bytes/dims/frames, plugin CPU/memory/time, IPC queues, paste size, media duration.
13. **`unsafe` is quarantined.** Only platform/FFI crates; each block has `// SAFETY:` and tests/sanitizers where possible.

## Product and process

14. **Config is data, validated, atomically reloaded.** Invalid reload keeps the last good config. UI chrome (title bar, transparency, acrylic, tabs) comes from config with OS fallbacks.
15. **Plugins are versioned and isolated.** Declarative packs → trusted scripts → WASM capabilities → out-of-process helpers. No native third-party ABI.
16. **Performance is gated.** Every optimization needs before/after measurements; budgets are enforced in CI; no claim without numbers.
17. **Sources over memory.** Protocol/version claims cite a spec, upstream source or test. Mark uncertainty explicitly.
18. **Scope discipline.** Ship the core path before the marketplace, full video player or tmux clone (see `10-architecture/05-roadmap.md`).
