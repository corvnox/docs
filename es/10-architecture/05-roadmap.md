# Roadmap — fases y puertas de salida

Cada fase termina con un entregable usable y una puerta; no adelantar trabajo no esencial de la fase siguiente. Los repos están en `20-repos/`.

## Estado local (2026-12-24)

El staging local tiene repos de Fase 1/2 y docs en progreso; los ADRs/andamiaje CI de Fase 0 no están completos. Los tests golden y de propiedades del kernel pasan (27 archivos de test, 114 tests); fuzz, baselines de conformidad externos, la matriz PTY de apps reales y benchmarks están pendientes.

## Fase 0 — Decisiones y andamiaje

- Escribir ADRs: licencia, layout de repos, parser (`vte` + oráculo `libghostty-vt`), stack de render, formato de config, runtime de plugins.
- Crear el meta repo `corvnox` con docs, templates, workflows CI reutilizables; crear repos vacíos de Fase 1.
- Armar harness de transcripciones golden y targets de fuzz.
- **Puerta:** ADRs aprobados; CI (fmt/clippy/test/deny/deps) verde sobre esqueleto; README de docs completo.

## Fase 1 — Kernel sin ventana (semanas 1-4)

- `corvnox-types`, `corvnox-text`, `corvnox-vt`, `corvnox-input`, `corvnox-kernel`, `corvnox-cli` (replay/snapshot headless).
- Cobertura de parser/secuencias, semántica de pantalla, SGR/colores, ancho/grafemas Unicode, resize/reflow, codificación de entrada (legado + Kitty + mouse/pegado/foco), OSC 7/8/52(política)/133/9;4.
- **Puerta:** corpus golden (corte en cada byte), fuzz limpio, baseline vttest/esctest2/tack, tests PTY con apps reales (vim, less, htop, fzf, dialog, tmux), benchmarks headless publicados.

## Fase 2 — MVP terminal de escritorio (semanas 4-10)

- `corvnox-platform` (Unix primero; replay/pty + termios/señales/SIGWINCH), `corvnox-render` (contrato + software + motor de texto), `corvnox-render-gpu` (wgpu), `corvnox-session` (modo directo, tabs/splits), `corvnox-config`, `corvnox-app-window` (Linux X11/Wayland).
- Modos de barra de título (nativa/oculta/tabs/custom) y hot reload de config; copiar/pegar; mouse; temas; helper de terminfo; truecolor.
- **Puerta:** usable a diario en Linux; restauración de termios/modos tras salir/crash; presupuestos de arranque/latencia/memoria/frame medidos; importación de temas; sin violaciones de dependencias.

## Fase 3 — Gráficos y costura de media (semanas 8-14)

- `corvnox-graphics`: image store/cuotas; iTerm2 OSC 1337; Sixel streaming; Kitty graphics (transmit/place/delete/query/chunking/zlib/placeholders; animación/compose/placements relativos en segunda pasada).
- Trait de `corvnox-media` + preview local de imagen/GIF/APNG + escalera de fallback; detección de capacidades; tests tmux/zellij/SSH.
- **Puerta:** matriz `kitten icat`/`img2sixel`/`imgcat`, fixtures hostiles/fuzz, evicción de memoria, presupuestos de rendimiento, revisión de seguridad.

## Fase 4 — Sesiones, daemon, IPC (semanas 12-18)

- Workspace `corvnox-session`: session/tabs/panes/layout/persistencia, `corvnox-ipc` protocolo/auth/eventos/tipos MCP, `corvnox-daemon` (servicio de usuario systemd, detach/reattach, attach remoto stdio/SSH), scripts de shell integration.
- Bloques de comando/navegación de prompts OSC 133; permisos por cliente/read-only/own-pane; log de auditoría.
- **Puerta:** detach/reattach sobrevive crash del cliente; tests auth/permisos/fuzz de IPC; tests de API de control + CLI; sin regresión de latencia en modo directo.

## Fase 5 — Extensiones y personalización (semanas 16-24)

- `corvnox-extensions`: API de plugins 1.0 (WIT), host Wasmtime/Extism, bróker de capacidades, manifests/firma/CLI dev, ejemplos; puente JSON-RPC fuera de proceso; primera versión de ABI C `corvnox-ffi`.
- Packs declarativos, hooks de config Lua/Rhai confiables, command palette/workflows; plugins de primera parte (status/git/bloques de comando/media preview) hacen dogfooding.
- **Puerta:** tests de compatibilidad de API (N/N-1), aislamiento de denegación/timeout/crash, sin expansión de permisos al actualizar, docs/tutoriales, revisión de seguridad.

## Fase 6 — Media/video (semanas 20-28)

- `corvnox-media`: plano de media local (`MediaRenderer`/`MediaSession`/`MediaSurface`), backend FFmpeg opcional (feature-gated/fuera de proceso), decode por hardware más adelante, audio opcional apagado por defecto, pausa al ocultar, cuotas, transportes fallback.
- **Puerta:** preview/reproducción local, media hostil, mediciones CPU/GPU/bandwidth, reduced motion/accesibilidad, sin promesas de HD por PTY.

## Fase 7 — Consola, multiplataforma, ecosistema (continuo)

- `corvnox-app-console` (KMS/DRM + software + evdev/XKB; instalador/recuperación/serial; tests QEMU), plataforma macOS/Windows + chrome nativa/IME, `corvnox-app-web`, ingeniería de release, gobernanza de registro/marketplace cuando esté listo.
- **Puerta:** evidencia VM boot/instalador/serial, smoke tests macOS/Windows, builds reproducibles firmadas/SBOM, reportes de conformidad/benchmarks publicados.

## No-objetivos permanentes

Sin kernel de SO; sin media DRM/streaming; sin clon de tmux; sin ABI nativa de plugins de terceros; sin control TCP remoto por defecto; sin afirmaciones de rendimiento sin medir.
