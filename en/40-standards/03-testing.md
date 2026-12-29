# Testing and conformance

Correctness in a terminal is thousands of small behaviors. Tests are layered, automated and tied to specs/references. No change is done without a test at the appropriate layer.

## Layers

| Layer | What it proves | Tools |
|---|---|---|
| Unit | Parser transitions, UTF-8, width/grapheme, grid ops, SGR, input encoding, config, quotas/codecs | `cargo test`, `proptest`, `insta` |
| Golden transcripts | Byte stream → screen snapshot: cells/graphemes/attrs/modes/cursor/scrollback/marks/images placements | custom serializer + `insta` |
| Differential | Same stream vs reference engine/terminal: `vte`, `libghostty-vt`, xterm/kitty/Ghostty/VTE | harness; containers/VMs |
| Conformance suites | vttest, esctest2, tack/terminfo, ncurses/notcurses demos | scripts/containers |
| PTY integration | Real shells/apps in PTY: keys, resize, job control, signals, exit, termios restore | replay/`portable-pty` harness, expect-like |
| Renderer golden pixels | Software renderer scenes; GPU offscreen parity; damage == full redraw | fixed fonts, `image`, offscreen wgpu/llvmpipe |
| Real app matrix | vim/neovim, tmux, zellij, htop, less, fzf, dialog, ncurses-demo, notcurses-demo, ratatui/crossterm demo, Textual app, lazygit/Bubble Tea, prompt_toolkit REPL, bash/zsh/fish/nushell/pwsh + starship/p10k, `img2sixel`/`chafa`/`kitten icat`/`imgcat`, `script`/`asciinema` replays | PTY harness + headless compositor (Weston/wlroots/Xvfb); WSLg for WSL |
| Fuzzing | Parser, UTF-8, OSC/DCS/APC, sixel, kitty, iTerm2, PNG/zlib, config/themes, IPC, plugin host, shell integration | `cargo-fuzz`/libFuzzer, continuous corpora, ASan/UBSan, Miri |
| Performance | Throughput, latency, frame time, memory, startup, image/media | criterion/divan, vtebench/termbench, hyperfine, profilers |
| VM/system | KMS console, boot, installer TUI, serial, xauto/autoinstall, QEMU BIOS/UEFI | QEMU/OVMF, serial logs, cidata |
| Plugin/media | API compat N/N-1, permissions, denial/timeout/crash; media codecs/controls/hostile files | mock capability broker, sandboxed decoder, fixtures |
| Accessibility | AT-SPI/UIA/AX tree, keyboard-only, contrast, reduced motion/transparency | platform AT tools, manual checks |

## Golden transcript rules (kernel)

- Serialize: cols/rows, cursor, visible/shape, modes, margins/tabs, charsets, saved cursor, palette overrides, scrollback with wrap flags, marks/OSC 133, image metadata/placements, attrs/clusters/continuations.
- **Chunk split:** every corpus stream fed whole, one byte at a time, and at random splits must yield the same final state.
- Required cases: cursor/margins/origin/pending wrap, wide char at margin/overwrite, erase/insert/delete/scroll, tabs/save/restore/alt-screen, RIS/DECSTR matrix, XTSAVE/XTRESTORE, SGR colon/semicolon/underline/reverse/BCE, OSC 4/10/11/12 set/query/reset, OSC 7/8/52/5522/133/9;4/1337 policies, sync `?2026` hold/timeout/flush, mode `?2027`, kitty keyboard push/pop/set/query/flags/stack bound/encoding, mouse 1000/1002/1003/1006, focus, bracketed paste, DECRQM/DA/DSR/XTVERSION/XTGETTCAP/DECRQSS replies (capped/rate-limited), unknown/malformed sequences ignored, huge params/payloads rejected, Sixel/Kitty graphics (actions, chunking, zlib, placeholders, animation/compose/relative placements) with quota/hostile fixtures, iTerm2 inline/chunked, image resize/scroll/alt-screen/delete/eviction.
- Boundary tests: long digit runs/overflow, empty params, colon subparams, C0 inside strings, CAN/SUB, invalid UTF-8, incomplete tails, CAN/SUB aborts, NUL/DEL, leading combining, ZWJ/VS16/regional/keycap/tag, zero-width stress.

## Fuzzing and properties

- Targets: `parser_feed`, `utf8_grapheme`, `osc_payload`, `dcs_sixel`, `apc_kitty`, `iterm_image`, `png_image`, `config_import`, `ipc_frame`, `plugin_host_call`, `shell_integration_value`, `media_container`.
- Properties: parser split-equivalence; reflow identity/invariants; damage incremental == full redraw; selection/copy wide/ZWJ/wrapped; image quota invariants; input encode/decode tables; no panic, bounded time/memory, no negative dims/orphan cells.
- Run continuous fuzzing (OSS-Fuzz or self-hosted) with ASan/UBSan on C/FFI; minimize crashes and add regression tests.
- Differential fuzz vs `vte`/`libghostty-vt`/pyte/xterm/kitty/Ghostty/VTE; maintain planned `conformance-deviations.md` for intentional differences.

## Renderer and graphics tests

- Software golden pixels for ASCII/CJK/emoji/combining/ligatures/palette/truecolor/underline/reverse/cursor/selection/sixel/kitty/iTerm2; GPU vs software parity where possible.
- Damage equivalence after random operation sequences: sync 2026 timeout, scroll blit, palette/theme/font/DPI change, atlas/image eviction, resize.
- Graphics fixtures: `kitten icat` PNG/RGB/RGBA/zlib/animated GIF/placeholders/delete/query; `img2sixel`/`chafa`; `imgcat`; sixel transparency/aspect/scroll; mux (tmux/zellij) and SSH; hostile images/paths/frames; quotas/memory eviction.

## CI matrix

- **PR:** fmt, clippy `-D warnings`, unit/golden subset, PTY integration subset, renderer golden pixels (software + software-adapter wgpu), config/theme tests, security policy tests, `cargo-deny`/audit, dependency-direction and unsafe-confinement checks, feature matrix subset, cross-platform build check.
- **Nightly/weekly:** full conformance, real-app matrix (headless Weston/Xvfb, macOS/Windows VMs/runners), differential dumps, fuzz corpora, benchmarks/trends, memory soak, VM boot/installer/serial, plugin SDK, media matrix, accessibility smoke.
- **Release:** full platform builds (Linux x86_64/aarch64, macOS arm64/x86_64, Windows x86_64/aarch64), reproducible/signed artifacts, SBOM, conformance/benchmark report, security checklist, upgrade/regression from previous version, fresh install.

## Hygiene

Pin toolchain, fonts, locale, timezone, size, `TERM`, config, theme, app versions; no network in tests except explicit network tests; clean up child processes/PTYs/GPU resources; test failures print screen dumps; every bug fix gets a regression test; every new protocol gets fixture + fuzz + policy test + docs update.

## Concrete tooling, checks and outputs

- **Environment/tooling:** `cargo nextest`, `cargo-mutants` for parser/screen tests, Miri on unsafe/FFI unit tests, `cargo-semver-checks`/`cargo-hack`/`cargo-deny` in CI, `tracing` spans and bench artifacts. QEMU/OVMF BIOS+UEFI with serial `-nographic`/`console=ttyS0` and cidata; headless Weston/wlroots or Xvfb for window tests; WSLg for WSL.
- **Docs checks:** `scripts/check-docs.py` in the `docs` meta repo validates every doc <=100 lines, EN/ES path parity, no broken relative links, no orphan docs (every doc reachable from its section subindex) and main index links only to section subindexes. Its CI fails on violations.
- **CI outputs:** artifacts per run (golden reports, conformance summaries, benchmark distributions, memory/startup logs, QEMU serial transcripts); failures include screen snapshots and reproduction commands; nightly fuzz corpus and benchmark trends tracked over time.
