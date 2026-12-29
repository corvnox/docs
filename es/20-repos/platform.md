# platform

**Capa:** Adaptadores de SO y PTY · **Depende de:** types · **Usado por:** session, apps, features de plataforma.

**Layout de código:** [RFMT](../40-standards/05-code-structure.md).

## Árbol estructural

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
│   ├── lib.rs                    # cableado + re-exports públicos
│   ├── window_material/{mod.rs,types.rs,resolve.rs,platform.rs}
│   │                             # request/resolución portable de material + sonda de capacidad
│   ├── pty/{mod.rs,traits.rs,spawn.rs,replay.rs,null.rs,size.rs,error.rs}
│   │                             # contratos neutrales al SO; replay/null para tests
│   ├── unix/{mod.rs,pty.rs,termios.rs,ioctl.rs,signals.rs,serial.rs,xkb.rs,clipboard.rs,spawn.rs,window_material.rs}
│   │                             # backend Linux/BSD; unsafe permitido con SAFETY
│   ├── windows/{mod.rs,conpty.rs,win32.rs,console_mode.rs,handles.rs,clipboard.rs,ime.rs,dpi.rs,window_material.rs}
│   └── macos/{mod.rs,pty.rs,cocoa.rs,clipboard.rs,ime.rs,accessibility.rs,window_material.rs}
├── tests/{unix_pty_job_control.rs,conpty_smoke.rs,serial_replay.rs,restore_modes.rs}
├── benches/pty_roundtrip.rs
└── docs/README.md
```

## Qué va en cada parte

- Contratos `PtyBackend`/`PtyHandle` e implementaciones replay/null; Unix PTY/termios/ioctls/señales/serial/XKB/clipboard; Windows ConPTY/consola Win32/IME/DPI/clipboard; macOS PTY/helpers Cocoa/IME/clipboard/accesibilidad.
- `window_material`: `WindowMaterial` portable (`solid`, `transparent`, `blur`, `acrylic`, `mica`, `vibrancy`), `MaterialRequest`/`MaterialResolution`, precedencia de resolución (`prefer` -> `background`/`blur` -> reduced transparency -> capacidad -> `fallback`), hints y motivos de fallback. Adaptadores por SO: sonda de entorno Linux (`Compositor` Hyprland/KWin/Mutter/Sway/Wayland/X11; sin editar reglas), backdrops DWM de Windows, contrato pendiente de macOS.

## Contratos y fronteras

- Único repositorio (además de FFI) donde se permite `unsafe`; cada bloque tiene `// SAFETY:` y tests; sin dependencia de UI de kernel/render/session.
- Higiene de spawn: CLOEXEC, setsid/TIOCSCTTY, cierre de fds, env TERM/COLORTERM/locale, reap; tamaño de ventana antes de exec; sin tty de control para el emulador.
- Seguridad: sin depender de TIOCSTI, la autenticación del serial getty es responsabilidad del host, herencia de handles explícita en Windows, canonicalización de symlinks/rutas en helpers.
- Los backends replay/null son obligatorios para tests headless y CI. La selección de feature/plataforma es en compilación; el código compila en todos los targets soportados aunque algunas features sean stubs.
- Los adaptadores de material nunca paniquean: handles nulos, llamadas del SO rechazadas y materiales no soportados devuelven fallback `solid` opaco con motivo estático y hint; Linux nunca proclama reduced transparency portable, y el blur del compositor es del compositor.

## Manual de construcción

- Implementar el código por SO en su crate; nunca filtrar tipos del SO hacia session/kernel.
- Cada llamada unsafe FFI/ioctl documenta invariantes y se cubre con Miri/sanitizers cuando se pueda; constantes y layouts de structs se verifican por SO/arch (los ioctls difieren entre Linux/macOS/BSD); sin secretos en env/logs.
- El spawn de PTY debe soportar argv/cwd/env delta/size/login-shell/política de integración; los errores son tipados y accionables.
- Probar ConPTY en el build más viejo soportado de Windows; documentar notas de versión de `conpty.dll`; mantener fork-safety en macOS (posix_spawn/forkpty temprano); cubrir job control y señales de resize en Unix.
- Correr chequeos de cross-compile para todos los targets soportados.

## Puertas de calidad

- PTY Unix con job control/señales/resize/EOF/restore de termios; ConPTY resize/Ctrl-C/wide/close; replay serial; chequeos cross-compile; sanitizers/Miri en tests FFI.

## Detalle de adaptadores de SO

- **Unix (Linux/BSD):** `posix_openpt`/`grantpt`/`unlockpt`/`ptsname`/`openpty`; abrir master con `O_NOCTTY|O_CLOEXEC`; unlock `TIOCSPTLCK`, `TIOCGPTN`; hijo `setsid()` + `TIOCSCTTY`, `dup2` 0/1/2, `TIOCSWINSZ` antes de exec, cerrar fds no relacionados (`close_range`/`CLOEXEC`); señales (`SIGINT/SIGQUIT/SIGTSTP/SIGWINCH/SIGHUP/SIGCHLD`), job control/pgroup foreground, `TIOCPKT` packet mode, `termios2` baud custom, serial (`console=ttyS0,115200`/`ttyS0`/`hvc0`), `TIOCSTI` deshabilitado/sin depender de él; higiene de env (`TERM`/`COLORTERM`/`TERM_PROGRAM`/locale/shell; sin sorpresas `LD_*`/`BASH_ENV`/`ENV`/`ZDOTDIR`).
- **Windows:** `CreatePseudoConsole` con pipes, `UpdateProcThreadAttribute(PROC_THREAD_ATTRIBUTE_PSEUDOCONSOLE)` + `CreateProcessW(EXTENDED_STARTUPINFO_PRESENT)`, `ResizePseudoConsole`, `ClosePseudoConsole`; herencia explícita de handles/`PROC_THREAD_ATTRIBUTE_HANDLE_LIST`, job objects, cerrar handles; la versión de `conpty.dll` importa (builds nuevos de Windows Terminal arreglan sesiones anidadas/sixel/consultas de color); `ENABLE_VIRTUAL_TERMINAL_PROCESSING/INPUT`; APIs de consola Win32, IME/AltGr/dead keys, DPI, clipboard. `window_material` implementa backdrops DWM (`cfg(windows)`): Mica -> `DWMSBT_MAINWINDOW`, Blur/Acrylic -> `DWMSBT_TRANSIENTWINDOW` más extensión de marco vía `DwmSetWindowAttribute`/`DwmExtendFrameIntoClientArea`; transparencia plana y vibrancia caen a solid.
- **macOS:** `openpty`/`posix_openpt`/`TIOCPTYGRANT`/`TIOCPTYUNLK`; fork-safety (preferir posix_spawn/forkpty temprano, evitar fork después de threads/ObjC); IME/clipboard/accesibilidad Cocoa; `window_material` por ahora expone solo el contrato y devuelve un fallback solid honesto (`NATIVE_BACKEND_AVAILABLE = false`); la vibrancia nativa `NSVisualEffectView`/`NSGlassEffectView` está pendiente; Metal vía wgpu en render; notas de notarización/hardened runtime.
