# corvnox-cli

**Capa:** CLI y tooling headless para desarrolladores · **Depende de:** types, vt, kernel, session/ipc, config, render (software), SDK de extensiones · **Usado por:** usuarios, CI, tests, autores de plugins.

**Layout de código:** [RFMT](../../40-standards/05-code-structure.md).

## Árbol estructural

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

## Qué va en cada parte

- Comandos headless de replay/parse/snapshot/screenshot, cliente de control de sesión (`list/send/read/watch/spawn`), import/export/check de temas, dev de plugins (`plugin new/build/test`), doctor (fuentes/terminfo/plataforma), runners de benchmark/conformidad.

## Contratos y fronteras

- Sin ventana/GPU; usa renderer software para screenshots/golden e IPC para sesiones vivas.
- Comandos legibles por máquina (`--json`), exit codes estables, sin prompts interactivos cuando no hay TTY/stdin cerrado.
- Replay/screenshot tratan la entrada como no confiable (sin escritura automática de clipboard/enlaces/archivos; modo seguro opcional); modos de terminal restaurados.
- Los comandos de plugins llaman al SDK/host de extensions; sin atajos privilegiados que salteen capacidades.

## Manual de construcción

- Mantener un comando por módulo en `commands/`; la lógica de parseo/render queda en librerías.
- Agregar tests golden de salida/exit codes; la salida de doctor debe explicar fallas con remediación.
- Los runners de conformidad/benchmark guardan reportes JSON normalizados compartidos con CI y nunca comparan entre entornos en silencio.
- Binarios de release para Linux/macOS/Windows; completions/man pages generados.

## Puertas de calidad

- Tests snapshot CLI, tests de fixtures replay/parse, integración de cliente de control, tests de theme/doctor; comandos funcionan sin GPU/display.

## Detalle de comandos y tooling

- **Comandos (binario sugerido `corvnox`):** `replay [--snapshot|--screenshot]`, `parse`, `session list|send|read|watch|spawn`, `theme import|export|check`, `plugin new|build|test|lint`, `doctor`, `bench`, `conformance`, `terminfo export|install`, `config validate|explain`. Global `--json` (esquema estable), `--socket PATH`, `--no-color`, exit codes significativos.
- **Conformidad/bench:** runners wrapper para vttest, esctest2, tack/terminfo, ncurses-demo, notcurses-demo, matriz PTY de apps reales, vtebench/termbench y arranque `hyperfine`; los drivers QEMU/serial viven en scripts de `corvnox-app-console`.
- **Doctor:** chequea disponibilidad `TERM`/terminfo, fuentes/fontconfig/fallback, backend de plataforma (Wayland/X11/macOS/Windows/KMS), adaptador/driver GPU/fallback software, IME/input, validez de config, permisos de socket, estado de shell-integration, locale/UTF-8 y capacidades de imagen/media; cada falla incluye remediación.
