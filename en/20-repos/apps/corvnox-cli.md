# corvnox-cli

**Layer:** CLI and headless developer tooling · **Depends on:** types, vt, kernel, session/ipc, config, render (software), extension SDK · **Consumed by:** users, CI, tests, plugin authors.

**Code layout:** [RFMT](../../40-standards/05-code-structure.md).

## Structural tree

```text
corvnox-cli/
├── Cargo.toml
├── Cargo.lock
├── rust-toolchain.toml
├── README.md
├── LICENSE / NOTICE
├── deny.toml
├── .github/workflows/ci.yml
├── crates/corvnox-cli/
│   ├── Cargo.toml                   # types, vt, kernel, session/ipc, config, render(software), extensions(sdk)
│   ├── src/
│   │   ├── main.rs
│   │   ├── cli.rs                   # clap derive, exit codes
│   │   ├── output.rs                # human/JSON output
│   │   ├── client.rs                # IPC client for session/daemon
│   │   └── commands/{mod.rs,replay.rs,parse.rs,screenshot.rs,session.rs,theme.rs,plugin.rs,doctor.rs,bench.rs,conformance.rs,terminfo.rs}
│   └── tests/{cli_snapshots.rs,replay.rs,control_client.rs,theme_cli.rs,doctor.rs}
└── docs/README.md
```

## What belongs where

- Headless replay/parse/snapshot/screenshot commands, session control client (`list/send/read/watch/spawn`), theme import/export/check, plugin dev (`plugin new/build/test`), doctor (fonts/terminfo/platform), benchmark/conformance runners.

## Contracts and boundaries

- No windowing/GPU; uses software renderer for screenshots/golden and IPC for live sessions.
- Commands machine-readable (`--json`), stable exit codes, no interactive prompts when non-TTY/stdin closed.
- Replay/screenshot treat input as untrusted (no auto clipboard/link/file writes; optional safe mode); terminal modes restored.
- Plugin commands call the extensions SDK/host; no privileged shortcut bypassing capabilities.

## Construction manual

- Keep one command per module in `commands/`; parsing/rendering logic stays in libraries.
- Add golden tests for CLI output/exit codes; doctor output must explain failures with remediation.
- Conformance/benchmark runners store normalized JSON reports shared with CI and never compare across environments silently.
- Release binaries for Linux/macOS/Windows; completions/man pages generated.

## Quality gates

- CLI snapshot tests, replay/parse fixture tests, control client integration, theme/doctor tests; commands work without GPU/display.

## Command surface and tooling detail

- **Commands (suggested binary `corvnox`):** `replay [--snapshot|--screenshot]`, `parse`, `session list|send|read|watch|spawn`, `theme import|export|check`, `plugin new|build|test|lint`, `doctor`, `bench`, `conformance`, `terminfo export|install`, `config validate|explain`. Global `--json` (stable schema), `--socket PATH`, `--no-color`, meaningful exit codes.
- **Conformance/bench:** wrapper runners for vttest, esctest2, tack/terminfo, ncurses-demo, notcurses-demo, real-app PTY matrix, vtebench/termbench and `hyperfine` startup; QEMU/serial drivers live in `corvnox-app-console` scripts.
- **Doctor:** checks `TERM`/terminfo availability, fonts/fontconfig/fallback, platform backend (Wayland/X11/macOS/Windows/KMS), GPU adapter/driver/software fallback, IME/input, config validity, socket permissions, shell-integration state, locale/UTF-8 and image/media capabilities; every failure includes remediation.
