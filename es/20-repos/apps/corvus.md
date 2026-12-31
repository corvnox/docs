# corvus
**Capa:** App GUI de escritorio (complementaria a `window`) · **Depende de:** session, render, kernel, input, graphics, ssh, fonts, skins, platform, kit de host de window · **Consumido por:** usuarios finales (Linux primero; paridad de host Windows/macOS).

**Estructura de código:** [RFMT](../../40-standards/05-code-structure.md).
## Árbol estructural
```text
corvus/
├── Cargo.toml / Cargo.lock / rust-toolchain.toml / deny.toml
├── README.md / LICENSE / NOTICE / packaging/{corvus.desktop,corvus.svg}
├── src/
│   ├── main.rs / lib.rs / cli/     # CLI fina y cableado del crate
│   ├── model/ config/ state/       # jerarquía, TOML validado, estado 0600 + layouts
│   ├── theme/ ssh/ i18n/           # presets/tokens/contraste/TOML; SSH; EN/ES
│   ├── terminal/                   # spawn, PaneRuntime, render, métricas, graphics
│   ├── ui/                         # paleta, fuentes, iconos, motion, a11y, layout, hit, paint
│   ├── app/                        # acciones, input, drag/drop, layouts, modales, smoke
│   ├── platform/                   # rutas por SO, modificadores, materiales/capacidades
│   └── host/                       # adaptador host winit + wgpu
└── tests/                          # smoke, sidebar, drag/drop, overflow, a11y, teclado, layouts/pegado, temas, PTY, daemon, SSH
```
## Qué pertenece a cada sitio
- Ciclo de la app, chrome minimalista (barra de workspaces, strip de pestañas
  por workspace, splits libres), sidebar, temas, SSH, paleta, contexto y toasts.
- Jerarquía: pestañas de workspace -> pestañas de terminal -> splits libres;
  workspaces, colapso, ancho de sidebar, tamaño de ventana y layouts guardados
  persisten en estado aparte; SSH restaura pendiente y nunca autoconocta.
- Config/estado: `$XDG_CONFIG_HOME/corvnox/corvus/config.toml` y
  `$XDG_STATE_HOME/corvnox/corvus/state.toml` (AppData/Application Support);
  acotados, estrictos `deny_unknown_fields`, atómicos `0600`.
- Paneles Corvnox reales reutilizan `corvnox-session`, `corvnox-kernel`,
  `corvnox-input`, `corvnox-render` y `corvnox-graphics` acotado (Kitty/Sixel/iTerm2).
- i18n: todo texto visible sale de claves EN/ES; `language = "en"` por defecto
  (`"es"`, `"auto"`), claves ausentes caen a EN y nuevos idiomas son catálogos.
- Frontera de plataforma: `platform/` posee rutas XDG/AppData/Application Support, mapeo Ctrl/Cmd, reduced transparency, fallback sólido y matriz de materiales/capacidades Linux/Windows/macOS (Mica/Acrylic, vibrancy, DPI, fuentes, safe areas).
## UI, temas e interacción
- Tipografía/iconos: escala title/body/small, pesos medium/strong en pestañas/
  workspaces/filas activas, contadores tabulares, set vectorial propio (sin emoji
  ni formas improvisadas); hover/pressed/selected/focused/disabled/attention,
  targets >=24x24.
- Sidebar: guías de árbol, chevron animado 120 ms (instantáneo reduced motion),
  superficie+acento+peso activos, acciones compactas en cabecera, scrollbar fina
  con rueda, `ui.density` (comfortable/compact), búsqueda auto-expandible, rename
  inline y acentos por workspace persistidos.
- Barras: barra de workspaces y strip de terminales con overflow horizontal real
  (rueda/trackpad), fades de borde y activo visible; el strip muestra iconos,
  títulos con peso, badges atención/pin/progreso/paneles y cierre; la status bar
  muestra workspace/tab activos, cwd, paneles/zoom, preset, helper SSH y truncado.
- Motion: 120-160 ms ease-out solo transform/opacidad (hover, chevron, overlays,
  ghost de drag, toasts), sin loops ni animación en primer paint; reduced motion
  respetado.
- Drag & drop: reordenar workspaces/tabs, mover tabs entre workspaces/splits
  conservando PTY, drops de carpetas/SSH/perfiles del sidebar, rutas del SO con
  confirmación de pegado citado, líneas de inserción, drop zones, ghost y Esc;
  `[shortcuts]` con validación de sintaxis/conflictos.
- Portapapeles: `Ctrl+Shift+V` (configurable) pega texto acotado solo tras
  confirmación explícita; rutas DnD y SSH también confirman.
- Panel de temas 2.0: mockup preview, contraste WCAG inline, swatches de presets
  (Berlin/London/Dracula/Solarized Dark/Nord/Paper), grupos colapsables, numéricos
  opacidad/radio/divisor, importar/exportar TOML (16 KiB), guardar/revertir/reset
  y `theme.high_contrast` opaco.
- Overlays: modales con foco atrapado/restaurado y scroll interno, listas con
  scroll en palette/contexto/SSH/temas, menús localizados, toasts apilados con
  icono/fade; placeholders para paneles pendientes/finalizados/separados.
- Accesibilidad: árbol semántico (Tree/TreeItem expanded/selected, TabList/Tab/
  TabPanel, Terminal, Dialog, Menu, botones, status) con nombres accesibles
  localizados; recorrido completo por teclado y restauración de foco.
- Layouts guardados: instantáneas con nombre por workspace (tabs, árbol de
  splits, proporciones, specs) con guardar/restaurar/eliminar, validación y
  persistencia; los paneles SSH restaurados quedan pendientes.
## Contratos y límites
- Nunca implementa lógica VT/protocolo/PTY aquí; las terminales son paneles
  Corvnox reales.
- Sin `unsafe` (`#![forbid(unsafe_code)]`), RFMT <=100 líneas, `mod.rs` cableado; SO en `platform/`/`host/`.
- Config/estado/temas/layouts no confiables: tamaños acotados, sin symlinks,
  esquemas estrictos, texto saneado, atómico `0600`, sin secretos; tema <=16 KiB validado.
- SSH usa argv estricto (`StrictHostKeyChecking=yes`), no guarda secretos,
  confirma conexiones y oculta/usa fallback si falta el helper.
- UI/modelo/tokens/paint/layout/hit/drag son independientes de plataforma; los
  hosts adaptan solo ventana, input, DnD, portapapeles, materiales, decoración,
  fuentes y rutas.
- Los materiales CSD nativos son host-side con fallback sólido opaco; Linux usa
  decoraciones nativas por defecto y respeta reduced motion/transparency.
## Manual de construcción y gates
- Reutiliza presentador GPU, canvas/fuentes y `SessionBridge` de `window`; el
  layout/pintado vive en `corvus` y pinta solo con tokens `Palette`.
- Cada funcionalidad debe ser visible y accesible por atajo/paleta/contexto/click;
  `--smoke` falla si no se pintan barras, sidebar, divisores, bordes, superficies
  u overlay de drop.
- Mantén opciones de cursor mapeadas a `corvnox-render` y reduced motion; respeta
  DPI/escala y métricas de celda compartidas.
- Gates: `cargo fmt --all -- --check`, `cargo clippy --all-targets -- -D warnings`,
  `cargo test`, `cargo build --release`,
  `WAYLAND_DISPLAY=wayland-1 ./target/release/corvus --smoke` (`CORVUS_SMOKE_OK`),
  `python3 docs/scripts/check-docs.py`.
- Tests: modelo/config/estado/contraste de temas/intercambio/paridad i18n/SSH/
  matriz de materiales; smoke pintado, árbol sidebar, drag/drop PTY, overflow/
  scroll, roles/targets a11y, recorrido solo teclado, import/export de temas,
  layouts guardados, pegado de portapapeles, PTY real, IPC del daemon, SSH falso.
