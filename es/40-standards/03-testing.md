# Testing y conformidad

La corrección en una terminal son miles de comportamientos pequeños. Los tests son por capas, automatizados y atados a specs/referencias. Ningún cambio se termina sin test en la capa adecuada.

## Capas

| Capa | Qué prueba | Herramientas |
|---|---|---|
| Unit | Transiciones del parser, UTF-8, ancho/grafemas, grid, SGR, encoding de entrada, config, cuotas/códecs | `cargo test`, `proptest`, `insta` |
| Transcripciones golden | Byte stream → snapshot de pantalla: celdas/grafemas/attrs/modos/cursor/scrollback/marcas/imágenes | serializador propio + `insta` |
| Diferencial | Mismo stream vs engine/terminal de referencia: `vte`, `libghostty-vt`, xterm/kitty/Ghostty/VTE | harness; contenedores/VMs |
| Suites de conformidad | vttest, esctest2, tack/terminfo, demos ncurses/notcurses | scripts/contenedores |
| Integración PTY | Shells/apps reales en PTY: teclas, resize, job control, señales, exit, restauro de termios | harness replay/`portable-pty`, tipo expect |
| Renderer golden píxeles | Escenas del renderer software; paridad GPU offscreen; damage == full redraw | fuentes fijas, `image`, wgpu offscreen/llvmpipe |
| Matriz de apps reales | vim/neovim, tmux, zellij, htop, less, fzf, dialog, ncurses-demo, notcurses-demo, demo ratatui/crossterm, app Textual, lazygit/Bubble Tea, REPL prompt_toolkit, bash/zsh/fish/nushell/pwsh + starship/p10k, `img2sixel`/`chafa`/`kitten icat`/`imgcat`, replays `script`/`asciinema` | harness PTY + compositor headless (Weston/wlroots/Xvfb); WSLg para WSL |
| Fuzzing | Parser, UTF-8, OSC/DCS/APC, sixel, kitty, iTerm2, PNG/zlib, config/temas, IPC, plugin host, shell integration | `cargo-fuzz`/libFuzzer, corpus continuo, ASan/UBSan, Miri |
| Rendimiento | Throughput, latencia, frame time, memoria, arranque, imagen/media | criterion/divan, vtebench/termbench, hyperfine, profilers |
| VM/sistema | Consola KMS, boot, instalador TUI, serial, xauto/autoinstall, QEMU BIOS/UEFI | QEMU/OVMF, logs seriales, cidata |
| Plugin/media | Compat API N/N-1, permisos, denegación/timeout/crash; códecs/controles/media hostil | capability broker mock, decoder sandbox, fixtures |
| Accesibilidad | Árbol AT-SPI/UIA/AX, solo teclado, contraste, reduced motion/transparency | herramientas AT de plataforma, chequeos manuales |

## Reglas de transcripción golden (kernel)

- Serializar: cols/rows, cursor, visible/shape, modos, márgenes/tabs, charsets, cursor guardado, overrides de paleta, scrollback con flags de wrap, marcas/OSC 133, metadata/placements de imágenes, attrs/clusters/continuaciones.
- **Corte de chunk:** cada stream del corpus alimentado completo, byte a byte y en cortes aleatorios debe dar el mismo estado final.
- Casos obligatorios: cursor/márgenes/origen/pending wrap, wide char en margen/overwrite, erase/insert/delete/scroll, tabs/save/restore/alt-screen, matriz RIS/DECSTR, XTSAVE/XTRESTORE, SGR colon/semicolon/underline/reverse/BCE, OSC 4/10/11/12 set/query/reset, políticas OSC 7/8/52/5522/133/9;4/1337, sync `?2026` hold/timeout/flush, modo `?2027`, teclado kitty push/pop/set/query/flags/límite de pila/encoding, mouse 1000/1002/1003/1006, foco, bracketed paste, respuestas DECRQM/DA/DSR/XTVERSION/XTGETTCAP/DECRQSS (acotadas/rate-limited), secuencias desconocidas/malformadas ignoradas, params/payloads enormes rechazados, Sixel/Kitty graphics (acciones, chunking, zlib, placeholders, animación/compose/placements relativos) con fixtures de cuota/hostiles, iTerm2 inline/chunked, resize/scroll/alt-screen/delete/evicción de imágenes.
- Casos límite: runs largos de dígitos/overflow, params vacíos, subparams con colon, C0 dentro de strings, CAN/SUB, UTF-8 inválido, colas incompletas, abortos CAN/SUB, NUL/DEL, combinantes iniciales, ZWJ/VS16/regional/keycap/tag, estrés zero-width.

## Fuzzing y propiedades

- Targets: `parser_feed`, `utf8_grapheme`, `osc_payload`, `dcs_sixel`, `apc_kitty`, `iterm_image`, `png_image`, `config_import`, `ipc_frame`, `plugin_host_call`, `shell_integration_value`, `media_container`.
- Propiedades: equivalencia de cortes del parser; identidad/invariantes de reflow; damage incremental == full redraw; selección/copia wide/ZWJ/wrapped; invariantes de cuotas de imagen; tablas de encode/decode de entrada; sin pánico, tiempo/memoria acotados, sin dimensiones negativas/celdas huérfanas.
- Fuzzing continuo (OSS-Fuzz o self-hosted) con ASan/UBSan en C/FFI; minimizar crashes y agregar tests de regresión.
- Fuzz diferencial vs `vte`/`libghostty-vt`/pyte/xterm/kitty/Ghostty/VTE; mantener el planificado `conformance-deviations.md` para diferencias intencionales.

## Tests de renderer y graphics

- Píxeles golden del renderer software para ASCII/CJK/emoji/combinantes/ligaduras/paleta/truecolor/underline/reverse/cursor/selección/sixel/kitty/iTerm2; paridad GPU vs software donde sea posible.
- Equivalencia de damage tras secuencias aleatorias: timeout de sync 2026, blit de scroll, cambio de paleta/tema/fuente/DPI, evicción de atlas/imagen, resize.
- Fixtures de graphics: `kitten icat` PNG/RGB/RGBA/zlib/GIF animado/placeholders/delete/query; `img2sixel`/`chafa`; `imgcat`; transparencia/aspect/scroll de sixel; mux (tmux/zellij) y SSH; imágenes/rutas/frames hostiles; cuotas/evicción de memoria.

## Matriz CI

- **PR:** fmt, clippy `-D warnings`, subset unit/golden, subset PTY, píxeles golden del renderer (software + wgpu adaptador software), tests config/temas, tests de políticas de seguridad, `cargo-deny`/audit, chequeo de dirección de dependencias y confinamiento de unsafe, subset de feature matrix, build cross-platform.
- **Nightly/semanal:** conformidad completa, matriz de apps reales (Weston headless/Xvfb, VMs/runners macOS/Windows), dumps diferenciales, corpus de fuzz, benchmarks/tendencias, soak de memoria, boot/instalador/serial en VM, SDK de plugins, matriz de media, smoke de accesibilidad.
- **Release:** builds de todas las plataformas (Linux x86_64/aarch64, macOS arm64/x86_64, Windows x86_64/aarch64), artefactos reproducibles/firmados, SBOM, reporte de conformidad/benchmarks, checklist de seguridad, upgrade/regresión desde versión anterior, instalación limpia.

## Higiene

Fijar toolchain, fuentes, locale, zona horaria, tamaño, `TERM`, config, tema y versiones de apps; sin red en tests salvo tests de red explícitos; limpiar procesos hijos/PTYs/recursos GPU; fallas imprimen screen dump; cada fix lleva test de regresión; cada protocolo nuevo lleva fixture + fuzz + test de política + actualización de docs.

## Tooling, chequeos y salidas concretas

- **Entorno/tooling:** `cargo nextest`, `cargo-mutants` para tests de parser/screen, Miri en tests unitarios unsafe/FFI, `cargo-semver-checks`/`cargo-hack`/`cargo-deny` en CI, spans de `tracing` y artefactos de bench. QEMU/OVMF BIOS+UEFI con serial `-nographic`/`console=ttyS0` y cidata; Weston/wlroots headless o Xvfb para tests de ventana; WSLg para WSL.
- **Chequeos de docs:** `scripts/check-docs.py` (planificado en `corvnox`) valida que cada doc tenga <=100 líneas, paridad de rutas EN/ES, sin links locales rotos, sin docs huérfanos (cada doc alcanzable desde su subíndice de sección) y que el índice principal enlace solo a subíndices de sección. Tests/CI fallan ante violaciones.
- **Salidas CI:** artefactos por corrida (reportes golden, resúmenes de conformidad, distribuciones de benchmark, logs de memoria/arranque, transcripciones seriales QEMU); las fallas incluyen screen snapshots y comandos de reproducción; corpus de fuzz y tendencias de benchmark seguidos en el tiempo.
