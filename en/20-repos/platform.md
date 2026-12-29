# platform

**Layer:** OS and PTY adapters · **Depends on:** types · **Consumed by:** session, apps, platform features.

**Code layout:** [RFMT](../40-standards/05-code-structure.md).

## Structural tree

```text
platform/
├── Cargo.toml
├── Cargo.lock
├── rust-toolchain.toml
├── README.md
├── LICENSE / NOTICE
├── deny.toml
├── .github/workflows/ci.yml
├── src/
│   ├── lib.rs                    # wiring + public re-exports
│   ├── window_material/{mod.rs,types.rs,resolve.rs,platform.rs}
│   │                             # portable material request/resolution + capability probe
│   ├── pty/{mod.rs,traits.rs,spawn.rs,replay.rs,null.rs,size.rs,error.rs}
│   │                             # OS-neutral contracts; replay/null for tests
│   ├── unix/{mod.rs,pty.rs,termios.rs,ioctl.rs,signals.rs,serial.rs,xkb.rs,clipboard.rs,spawn.rs,window_material.rs}
│   │                             # Linux/BSD backend; unsafe allowed with SAFETY
│   ├── windows/{mod.rs,conpty.rs,win32.rs,console_mode.rs,handles.rs,clipboard.rs,ime.rs,dpi.rs,window_material.rs}
│   └── macos/{mod.rs,pty.rs,cocoa.rs,clipboard.rs,ime.rs,accessibility.rs,window_material.rs}
├── tests/{unix_pty_job_control.rs,conpty_smoke.rs,serial_replay.rs,restore_modes.rs}
├── benches/pty_roundtrip.rs
└── docs/README.md
```

## What belongs where

- `PtyBackend`/`PtyHandle` contracts and replay/null implementations; Unix PTY/termios/ioctls/signals/serial/XKB/clipboard; Windows ConPTY/Win32 console/IME/DPI/clipboard; macOS PTY/Cocoa helpers/IME/clipboard/accessibility.
- `window_material`: portable `WindowMaterial` (`solid`, `transparent`, `blur`, `acrylic`, `mica`, `vibrancy`), `MaterialRequest`/`MaterialResolution`, resolution precedence (`prefer` -> `background`/`blur` -> reduced transparency -> capability -> `fallback`), hints and fallback reasons. Per-OS adapters: Linux env probe (`Compositor` Hyprland/KWin/Mutter/Sway/Wayland/X11; no rule editing), Windows DWM backdrops, macOS pending contract.

## Contracts and boundaries

- Only repository (besides FFI) where `unsafe` is allowed; every block has `// SAFETY:` and tests; no kernel/render/session UI dependency.
- Spawn hygiene: CLOEXEC, setsid/TIOCSCTTY, fd closing, env TERM/COLORTERM/locale, reap; window size before exec; no controlling tty for emulator.
- Security: no TIOCSTI reliance, serial getty auth is host responsibility, explicit handle inheritance on Windows, symlink/path canonicalization in helpers.
- Replay/null backends are mandatory for headless tests and CI. Feature/platform selection happens at compile time; code compiles on all supported targets even if some features are stubs.
- Window material adapters never panic: null handles, rejected OS calls and unsupported materials return an opaque `solid` fallback with a static reason and hint; Linux never claims portable reduced transparency, and compositor blur is owned by the compositor.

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
- **Windows:** `CreatePseudoConsole` with pipes, `UpdateProcThreadAttribute(PROC_THREAD_ATTRIBUTE_PSEUDOCONSOLE)` + `CreateProcessW(EXTENDED_STARTUPINFO_PRESENT)`, `ResizePseudoConsole`, `ClosePseudoConsole`; explicit handle inheritance/`PROC_THREAD_ATTRIBUTE_HANDLE_LIST`, job objects, close handles; `conpty.dll` version matters (newer Windows Terminal builds fix nested sessions/sixel/color queries); `ENABLE_VIRTUAL_TERMINAL_PROCESSING/INPUT`; Win32 console APIs, IME/AltGr/dead keys, DPI, clipboard. `window_material` implements DWM backdrops (`cfg(windows)`): Mica -> `DWMSBT_MAINWINDOW`, Blur/Acrylic -> `DWMSBT_TRANSIENTWINDOW` plus frame extension via `DwmSetWindowAttribute`/`DwmExtendFrameIntoClientArea`; plain transparency and vibrancy fall back to solid.
- **macOS:** `openpty`/`posix_openpt`/`TIOCPTYGRANT`/`TIOCPTYUNLK`; fork-safety (prefer posix_spawn/forkpty early, avoid fork after threads/ObjC); Cocoa IME/clipboard/accessibility; `window_material` currently exposes only the contract and returns an honest solid fallback (`NATIVE_BACKEND_AVAILABLE = false`); native `NSVisualEffectView`/`NSGlassEffectView` vibrancy is pending; Metal via wgpu in render; notarization/hardened runtime notes.
