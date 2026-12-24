# Technology stack — Rust crates and platforms (snapshot 2026-12-23)

The stack is chosen so the kernel stays light, adapters stay replaceable and heavy dependencies stay behind features/repos. Versions are the verified snapshot; pin exact versions in PRs and re-check upstream before adopting. Alternatives are listed so no crate becomes an unexamined dependency.

## Toolchain and repository policy

- Rust edition 2024, `rustc 1.100.0` at snapshot (Arch package); declare MSRV in every `Cargo.toml`; `rust-toolchain.toml` pinned; Rio 0.5.32 also uses MSRV 1.100.0. `Cargo.lock` committed for apps/binaries and for CI reproducibility of libraries.
- Workspace deps pinned in root; heavy/unstable crates (`wgpu`, `winit`, `wasmtime`) pinned exact and upgraded with changelog review; semver ranges only for small stable utilities. No duplicate major versions without ADR.
- `cargo-deny` (licenses/advisories/sources/duplicates), `cargo-audit`, `cargo-machete`/`cargo-udeps` hygiene; licenses per ADR-0003.

## Core and text

| Area | Crate (snapshot) | Role / decision |
|---|---|---|
| Parser | `vte 0.15.0` | Start here: table DFA, tiny, proven; parser-only; check APC/DCS/OSC streaming/buffers. |
| Parser oracle/embed | `libghostty-vt` (tag `vt-1.1.0`) | Ghostty VT library (Zig/C ABI, MIT); differential oracle now, possible embedded parser later; check ABI/build/scope. |
| Parser alternatives | `termwiz 0.23.3`, `alacritty_terminal 0.26.0`, `vt100 0.18.1` | `termwiz`: parser+screen+widgets; `alacritty_terminal`: grid/term/tty/vi, no images (Apache-2.0); `vt100`: small tests/tools. |
| Unicode | `unicode-width 0.2.3`, `unicode-segmentation 1.14.0`, `unicode-bidi 0.3.18` | Width, grapheme clusters, bidi; pin Unicode data versions; width/emoji policy is ours. |
| Text shaping/raster | `rustybuzz 0.20.1`, `swash 0.2.11`, `fontdue 0.9.5`, `ab_glyph 0.2.33`, `cosmic-text 0.19.0` | Reuse shaping/fallback; terminal run splitting/ligature mapping/caches owned by `corvnox-render`. HarfBuzz C only if parity requires. |
| Images | `png 0.18.1`, `zune-png 0.5.4`, `image 0.25.10` | Protocol decoders with dimension/decompression caps; feature-gate codecs; never load untrusted without quotas. |

## Desktop, platform and PTY

| Area | Crate/API (snapshot) | Role / decision |
|---|---|---|
| Window/GPU | `winit 0.30.13`, `wgpu 31.0.1` | Cross-platform windowing + wgpu (Vulkan/Metal/DX12/GL/WebGPU); software renderer is mandatory fallback; GL-only via `glow`/`glutin` only if justified. |
| PTY | `portable-pty 0.9.0` | Unix PTY + Windows ConPTY adapter candidate; custom platform crate for termios2/TIOCPKT/serial. |
| Unix | `rustix 1.1.7`, `nix 0.32.0`, `libc 0.2.192` | Syscalls/termios/signals/ioctls; isolate `unsafe` in `platform/src/unix/` with `// SAFETY:` (package `corvnox-platform`). |
| Windows | `windows-sys 0.101.0` | ConPTY (`CreatePseudoConsole`/`ResizePseudoConsole`/`ClosePseudoConsole`/`PROC_THREAD_ATTRIBUTE_PSEUDOCONSOLE`), Win32 console/IME/DPI/clipboard/DWM; newer `conpty.dll` matters. |
| macOS | Cocoa/AppKit/`objc2` ecosystem, CoreText/Metal via wgpu | `openpty`/`posix_openpt`, posix_spawn/fork safety, IME/clipboard/accessibility, `NSVisualEffectView`/titlebar APIs. |
| Console host | `libdrm`/DRM dumb buffers, `libinput`/evdev, `libxkbcommon`, `libseat`/logind/seatd, FreeType/PSF/Unifont | KMS console KMS->fbcon->serial fallback; built-in bitmap font; no compositor/fontconfig daemon required. |
| Media | system FFmpeg (feature-gated/out-of-process), `cpal` optional | Local media plane; no FFmpeg in core; sandbox/process isolation; audio off by default; codecs/patents reviewed. |

## Runtime, config, extensions

| Area | Crate (snapshot) | Role / decision |
|---|---|---|
| Config | `serde 1.0.230`, `toml 1.2.3`, optional `kdl 6.7.1`, `ron 0.12.3`, `notify 9.0.1` | TOML default but loader pluggable; validation/hot reload/atomic swap; themes import/export; no config dependency on kernel/render. |
| CLI/IPC | `clap 4.6.10`, `tracing 0.1.45`, `tokio 1.55.0` (edges only), `mio 1.2.6`/`polling 3.12.0` optional | Versioned local control/events; bounded queues; async only at daemon/IPC/media edges; core stays sync. |
| Plugins | `wasmtime 52.0.1` (component model/WASI 0.2/WIT), `extism 1.42.0`, `wasmer 7.6.0` (alternative) | Untrusted plugin runtime with fuel/epoch/memory limits and capability broker; `mlua 0.12.3`/`rhai 1.27.0` only for trusted config scripting; avoid `abi_stable 0.11.3` third-party native ABI. |
| FFI | `cbindgen`-style header + `catch_unwind`; no stable Rust ABI | C ABI embedding (`extensions` repo, `corvnox-ffi` package); opaque handles, versioned functions, no unwind across FFI. |
| TUI (own UI/CLI) | `ratatui 0.30.2`, `crossterm 0.29.0` | Optional for settings/plugin/tool UIs; never used for terminal emulation. Avoid `tui 0.19.0`; `termion 4.0.6` Unix-only. |

## Quality tooling

`insta 1.49.0` (golden transcripts), `proptest 1.12.0` (reflow/damage/parser properties), `criterion 0.8.2` / `divan 0.1.21` (benches), `cargo-nextest`, `cargo-fuzz`/libFuzzer (parser/decoders/IPC/plugin host), `cargo-mutants`, `cargo-semver-checks` (public libs), `cargo-hack` (feature matrix), `cargo-bloat`, `hyperfine` (startup), `samply`/Tracy/puffin/RenderDoc, Miri/ASan/UBSan for unsafe/FFI/C codecs.

## Decision rules

1. Reuse mature crates for fonts/shaping, image codecs, PTY, GPU abstraction, serialization; own the screen/graphics/plugin policy/media plane.
2. Alternative swaps (parser engine, renderer backend, plugin runtime, media decoder) must remain possible behind traits/features; no core dependency on heavy crates.
3. License/security/compliance review before adding dependencies; features gate optional codecs/platforms/plugins; default build stays small.
