# corvnox-platform

**Layer:** OS and PTY adapters · **Depends on:** types · **Consumed by:** session, apps, platform features.

**Code layout:** [RFMT](../40-standards/05-code-structure.md).

## Structural tree

```text
corvnox-platform/
├── Cargo.toml
├── Cargo.lock
├── rust-toolchain.toml
├── README.md
├── LICENSE / NOTICE
├── deny.toml
├── .github/workflows/ci.yml
├── crates/
│   ├── corvnox-pty/                 # OS-neutral traits only; replay/null for tests
│   │   ├── Cargo.toml               # deps: types
│   │   └── src/{lib.rs,traits.rs,spawn.rs,replay.rs,null.rs,size.rs}
│   ├── corvnox-platform-unix/       # Linux/BSD: termios, ioctls, signals, PTY, serial
│   │   ├── Cargo.toml               # deps: pty, types; unsafe allowed with SAFETY
│   │   └── src/{lib.rs,pty.rs,termios.rs,ioctl.rs,signals.rs,serial.rs,xkb.rs,clipboard.rs,spawn.rs}
│   ├── corvnox-platform-windows/    # ConPTY, Win32 console, IME, DPI, clipboard
│   │   ├── Cargo.toml
│   │   └── src/{lib.rs,conpty.rs,win32.rs,console_mode.rs,handles.rs,clipboard.rs,ime.rs,dpi.rs}
│   └── corvnox-platform-macos/      # BSD PTY, Cocoa/AppKit helpers, IME, clipboard, AX
│       ├── Cargo.toml
│       └── src/{lib.rs,pty.rs,cocoa.rs,clipboard.rs,ime.rs,accessibility.rs}
├── tests/{unix_pty_job_control.rs,conpty_smoke.rs,serial_replay.rs,restore_modes.rs}
├── benches/pty_roundtrip.rs
└── docs/README.md
```

## What belongs where

- `PtyBackend`/`PtyHandle` contracts and replay/null implementations; Unix PTY/termios/ioctls/signals/serial/XKB/clipboard; Windows ConPTY/Win32 console/IME/DPI/clipboard; macOS PTY/Cocoa helpers/IME/clipboard/accessibility.

## Contracts and boundaries

- Only repository (besides FFI) where `unsafe` is allowed; every block has `// SAFETY:` and tests; no kernel/render/session UI dependency.
- Spawn hygiene: CLOEXEC, setsid/TIOCSCTTY, fd closing, env TERM/COLORTERM/locale, reap; window size before exec; no controlling tty for emulator.
- Security: no TIOCSTI reliance, serial getty auth is host responsibility, explicit handle inheritance on Windows, symlink/path canonicalization in helpers.
- Replay/null backends are mandatory for headless tests and CI. Feature/platform selection happens at compile time; code compiles on all supported targets even if some features are stubs.

## Construction manual

- Implement per-OS code in its crate; never leak OS types into session/kernel.
- Every unsafe FFI/ioctl call documents invariants and is covered by Miri/sanitizers where possible; constants and struct layouts are verified per OS/arch (Linux/macOS/BSD ioctls differ); no secrets in env/logs.
- PTY spawn must support argv/cwd/env delta/size/login-shell/integration policy; errors are typed and actionable.
- Test Windows ConPTY on the oldest supported build; document `conpty.dll` version notes; keep macOS fork-safety (posix_spawn/forkpty early); cover Unix job control and resize signals.
- Run cross-compile checks for all supported targets.

## Quality gates

- Unix PTY job control/signals/resize/EOF/termios restore; ConPTY resize/Ctrl-C/wide/close; serial replay; cross-compile checks; sanitizers/Miri on FFI tests.

## OS adapter detail

- **Unix (Linux/BSD):** `posix_openpt`/`grantpt`/`unlockpt`/`ptsname`/`openpty`; open master with `O_NOCTTY|O_CLOEXEC`; unlock `TIOCSPTLCK`, `TIOCGPTN`; child `setsid()` + `TIOCSCTTY`, `dup2` 0/1/2, `TIOCSWINSZ` before exec, close unrelated fds (`close_range`/`CLOEXEC`); signals (`SIGINT/SIGQUIT/SIGTSTP/SIGWINCH/SIGHUP/SIGCHLD`), job control/foreground pgroup tests, `TIOCPKT` packet mode, `termios2` custom baud, serial (`console=ttyS0,115200`/`ttyS0`/`hvc0`), `TIOCSTI` disabled/no reliance; env hygiene (`TERM`/`COLORTERM`/`TERM_PROGRAM`/locale/shell; no `LD_*`/`BASH_ENV`/`ENV`/`ZDOTDIR` surprises).
- **Windows:** `CreatePseudoConsole` with pipes, `UpdateProcThreadAttribute(PROC_THREAD_ATTRIBUTE_PSEUDOCONSOLE)` + `CreateProcessW(EXTENDED_STARTUPINFO_PRESENT)`, `ResizePseudoConsole`, `ClosePseudoConsole`; explicit handle inheritance/`PROC_THREAD_ATTRIBUTE_HANDLE_LIST`, job objects, close handles; `conpty.dll` version matters (newer Windows Terminal builds fix nested sessions/sixel/color queries); `ENABLE_VIRTUAL_TERMINAL_PROCESSING/INPUT`; Win32 console APIs, IME/AltGr/dead keys, DPI, DWM/clipboard.
- **macOS:** `openpty`/`posix_openpt`/`TIOCPTYGRANT`/`TIOCPTYUNLK`; fork-safety (prefer posix_spawn/forkpty early, avoid fork after threads/ObjC); Cocoa IME/clipboard/accessibility; native window helpers (titlebar/vibrancy) exposed to app hosts; Metal via wgpu in render; notarization/hardened runtime notes.
