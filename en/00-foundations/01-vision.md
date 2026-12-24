# Vision — Corvnox Terminal

**Working name:** Corvnox Terminal. **Org:** [corvnox](https://github.com/corvnox).
**One line:** a modular terminal platform in Rust with a minimal trusted kernel, configurable UI chrome, image/media support and a bare-console tier that shares the same core.

## Why it exists

Existing terminals force trade-offs: fast ones lack extensibility; extensible ones are heavy or unsafe; modern graphics and session control live only in one terminal; bare-console and installer UX is abandoned; customization stops at colors and keybindings. Corvnox treats the terminal as a **layered system with explicit contracts** instead of one monolith.

## Novelty (what is different)

1. **Minimal terminal kernel.** `corvnox-kernel` parses, holds screen state and encodes input. It has no OS, I/O, GPU, async-runtime or plugin dependencies. "Kernel" means trusted terminal core, not an OS kernel.
2. **Repo boundaries as architecture.** Each layer is a separate repository with a published dependency direction and build manual (see `20-repos/`). Adapters are replaceable; hosts stay thin.
3. **Capability-based extensibility.** Declarative packs first, trusted scripting second, sandboxed WebAssembly plugins third, out-of-process native helpers last. No ambient authority, no native third-party ABI.
4. **Pluggable media plane.** Images, animation and eventual video/audio use one surface abstraction with protocol transport fallbacks (Kitty, Sixel, iTerm2, Unicode cells) and explicit quotas.
5. **Config-driven chrome.** Native, custom or hidden title bar; tabs-as-titlebar; transparency, blur, acrylic/Mica/vibrancy per OS when supported; accessible fallbacks when not.
6. **Console tier as a product.** `corvnox-app-console` runs the same kernel over KMS/DRM with a software renderer, usable in installers, recovery and serial environments.
7. **Security and speed as defaults.** Modern protocols are opt-in, payloads are bounded, clipboard/links/graphics are policy-gated; performance budgets are gated in CI.

## Product pillars

- **Fast:** low key-to-photon latency, high throughput, bounded memory, no idle frame loop.
- **Modular:** every capability has a crate/repo owner and a versioned boundary.
- **Customizable:** config, themes, keymaps, workflows, shaders, plugins and UI chrome.
- **Compatible:** xterm-256color baseline, Kitty keyboard/graphics, Sixel, iTerm2 images, tmux/SSH behavior, terminfo.
- **Safe:** untrusted output is hostile input; least privilege for plugins, IPC and agents.

## Scope

In scope: desktop terminal (Linux, macOS, Windows), bare console, session/daemon and remote clients, extension runtime, images/media, control API/MCP bridge, themes/UI customization.
Out of scope (v1): OS kernel, DRM content/streaming services, full video player, tmux feature clone, native ABI plugin marketplace, remote TCP control by default, bootloader/Plymouth replacement.

## Success criteria

- Daily-drivable desktop terminal with sub-frame input latency and no memory growth at large scrollback.
- Correct core protocols verified by golden transcripts, fuzzers and real TUI apps.
- Third parties can add a theme, workflow or sandboxed plugin without recompiling the terminal.
- The same core renders on a KMS console and in a web client.
- Security review passes with documented defaults; every new protocol has tests and quotas.
