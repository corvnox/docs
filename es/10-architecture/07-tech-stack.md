# Stack tecnológico — crates Rust y plataformas (snapshot 2026-12-23)

El stack se elige para que el kernel quede liviano, los adaptadores sean reemplazables y las dependencias pesadas queden detrás de features/repos. Las versiones son el snapshot verificado; fijar exactas en PRs y re-verificar upstream antes de adoptar. Se listan alternativas para que ningún crate sea una dependencia sin examinar.

## Toolchain y política de repositorio

- Rust edición 2024, `rustc 1.100.0` al snapshot (paquete Arch); declarar MSRV en cada `Cargo.toml`; `rust-toolchain.toml` fijado; Rio 0.5.32 también usa MSRV 1.100.0. `Cargo.lock` commiteado para apps/binarios y reproducibilidad CI de librerías.
- Deps de workspace fijadas en raíz; crates pesados/inestables (`wgpu`, `winit`, `wasmtime`) fijados exactos y actualizados con revisión de changelog; rangos semver solo para utilitarios estables chicos. Sin duplicar versiones mayores sin ADR.
- `cargo-deny` (licencias/advisories/fuentes/duplicados), `cargo-audit`, higiene con `cargo-machete`/`cargo-udeps`; licencias según ADR-0003.

## Core y texto

| Área | Crate (snapshot) | Rol / decisión |
|---|---|---|
| Parser | `vte 0.15.0` | Empezar acá: DFA por tabla, chico, probado; solo parser; revisar streaming/buffers APC/DCS/OSC. |
| Oráculo/embed | `libghostty-vt` (tag `vt-1.1.0`) | Librería VT de Ghostty (Zig/ABI C, MIT); oráculo diferencial ahora, parser embebible después; revisar ABI/build/alcance. |
| Alternativas | `termwiz 0.23.3`, `alacritty_terminal 0.26.0`, `vt100 0.18.1` | `termwiz`: parser+screen+widgets; `alacritty_terminal`: grid/term/tty/vi sin imágenes (Apache-2.0); `vt100`: tests/herramientas chicas. |
| Unicode | `unicode-width 0.2.3`, `unicode-segmentation 1.14.0`, `unicode-bidi 0.3.18` | Ancho, clusters de grafemas, bidi; fijar versión de datos Unicode; la política de ancho/emoji es propia. |
| Shaping/raster | `rustybuzz 0.20.1`, `swash 0.2.11`, `fontdue 0.9.5`, `ab_glyph 0.2.33`, `cosmic-text 0.19.0` | Reutilizar shaping/fallback; división de runs de terminal/mapeo de ligaduras/cachés son de `corvnox-render`. HarfBuzz C solo si se exige paridad. |
| Imágenes | `png 0.18.1`, `zune-png 0.5.4`, `image 0.25.10` | Decoders de protocolo con topes de dimensión/descompresión; códecs con feature-gate; nunca cargar entrada no confiable sin cuotas. |

## Escritorio, plataforma y PTY

| Área | Crate/API (snapshot) | Rol / decisión |
|---|---|---|
| Ventana/GPU | `winit 0.30.13`, `wgpu 31.0.1` | Windowing multiplataforma + wgpu (Vulkan/Metal/DX12/GL/WebGPU); renderer software es fallback obligatorio; GL-only vía `glow`/`glutin` solo justificado. |
| PTY | `portable-pty 0.9.0` | Candidato PTY Unix + ConPTY Windows; crate de plataforma propio para termios2/TIOCPKT/serial. |
| Unix | `rustix 1.1.7`, `nix 0.32.0`, `libc 0.2.192` | Syscalls/termios/señales/ioctls; aislar `unsafe` en `platform/src/unix/` con `// SAFETY:` (paquete `corvnox-platform`). |
| Windows | `windows-sys 0.101.0` | ConPTY (`CreatePseudoConsole`/`ResizePseudoConsole`/`ClosePseudoConsole`/`PROC_THREAD_ATTRIBUTE_PSEUDOCONSOLE`), consola Win32/IME/DPI/clipboard/DWM; importa `conpty.dll` nuevo. |
| macOS | ecosistema Cocoa/AppKit/`objc2`, CoreText/Metal vía wgpu | `openpty`/`posix_openpt`, posix_spawn/fork safety, IME/clipboard/accesibilidad, APIs `NSVisualEffectView`/titlebar. |
| Host de consola | `libdrm`/DRM dumb buffers, `libinput`/evdev, `libxkbcommon`, `libseat`/logind/seatd, FreeType/PSF/Unifont | Consola KMS con fallback KMS->fbcon->serial; fuente bitmap incorporada; sin compositor/fontconfig daemon. |
| Media | FFmpeg de sistema (feature-gated/fuera de proceso), `cpal` opcional | Plano de media local; FFmpeg fuera del core; aislamiento por proceso/sandbox; audio apagado por defecto; códecs/patentes revisados. |

## Runtime, config, extensiones

| Área | Crate (snapshot) | Rol / decisión |
|---|---|---|
| Config | `serde 1.0.230`, `toml 1.2.3`, opcional `kdl 6.7.1`, `ron 0.12.3`, `notify 9.0.1` | TOML default pero loader enchufable; validación/hot reload/swap atómico; import/export de temas; config sin dependencia de kernel/render. |
| CLI/IPC | `clap 4.6.10`, `tracing 0.1.45`, `tokio 1.55.0` (solo bordes), `mio 1.2.6`/`polling 3.12.0` opcional | Control/eventos locales versionados; colas acotadas; async solo en bordes daemon/IPC/media; core síncrono. |
| Plugins | `wasmtime 52.0.1` (component model/WASI 0.2/WIT), `extism 1.42.0`, `wasmer 7.6.0` (alternativa) | Runtime de plugins no confiables con fuel/epoch/memoria y bróker de capacidades; `mlua 0.12.3`/`rhai 1.27.0` solo scripting confiable de config; evitar ABI nativa de terceros con `abi_stable 0.11.3`. |
| FFI | header estilo `cbindgen` + `catch_unwind`; sin ABI Rust estable | Embebido ABI C (repo `extensions`, paquete `corvnox-ffi`); handles opacos, funciones versionadas, sin unwind por FFI. |
| TUI (UI/CLI propio) | `ratatui 0.30.2`, `crossterm 0.29.0` | Opcional para settings/UI de plugins/herramientas; nunca para emular terminal. Evitar `tui 0.19.0`; `termion 4.0.6` solo Unix. |

## Tooling de calidad

`insta 1.49.0` (transcripciones golden), `proptest 1.12.0` (propiedades reflow/damage/parser), `criterion 0.8.2` / `divan 0.1.21` (benches), `cargo-nextest`, `cargo-fuzz`/libFuzzer (parser/decoders/IPC/plugin host), `cargo-mutants`, `cargo-semver-checks` (libs públicas), `cargo-hack` (matriz de features), `cargo-bloat`, `hyperfine` (arranque), `samply`/Tracy/puffin/RenderDoc, Miri/ASan/UBSan para unsafe/FFI/C.

## Reglas de decisión

1. Reutilizar crates maduros para fuentes/shaping, códecs de imagen, PTY, abstracción GPU, serialización; propios: pantalla/gráficos/política de plugins/plano de media.
2. Alternativas intercambiables (parser, renderer, runtime de plugins, decoder de media) deben seguir siendo posibles detrás de traits/features; sin dependencia del core en crates pesados.
3. Revisión de licencia/seguridad/cumplimiento antes de agregar dependencias; features para códecs/plataformas/plugins opcionales; el build por defecto queda chico.
