# Temas, colores y personalización de UI

La personalización no se limita a colores ANSI. Corvnox expone un modelo canónico de tema y tokens de chrome derivados del tema; toda superficie (celdas, pestañas, titlebar, status, menús, diálogos, widgets de plugins) consume los mismos tokens.

## Modelo de tema

- `palette[0..15]` (normal/bright), overrides opcionales `[16..255]`; fg/bg por defecto, cursor fg/bg, selección fg/bg, búsqueda, gutters de prompt/shell.
- Tokens de UI: tab bar (activa/inactiva/atención/badge), chrome de ventana, bordes/splits, scrollbar, menú/input, hover de enlace, notificación/progreso, focus ring.
- Metadata: nombre, autor, URL fuente, licencia, modo light/dark, mapeo base16/base24; metadata de contraste.
- El orden de resolución vive en [Sistema de config](../10-architecture/03-config-system.md); los overrides OSC en runtime son solo de sesión y reseteables con OSC 104/110-112/39/49, nunca persistidos automáticamente.

## Importación y exportación

| Formato | Importar | Exportar |
|---|---|---|
| Corvnox TOML | sí | sí |
| Alacritty TOML (`[colors]`) | sí | sí |
| Kitty `.conf` (`foreground`/`background`/`color0..`) | sí | sí |
| iTerm2 `.itermcolors` (plist) | sí | sí |
| Windows Terminal JSON scheme | sí | sí |
| base16 / base24 YAML | sí | sí |
| Xresources (`*foreground`, etc.) | sí | sí |
| pywal JSON | sí | sí |

Los importadores validan tamaños/tipos, mapean tokens faltantes desde defaults, preservan metadata de fuente/licencia y nunca ejecutan contenido del archivo. Los temas exportados incluyen nombre/versión estables y reporte de contraste opcional.

## Superficies de personalización

- **Chrome:** modos de barra de título/tab bar, padding, corner radius, opacidad/acrílico de `[ui.window]` (según soporte del SO; ver [Transparencia y acrílico](02-transparency-acrylic.md)), `[ui.tabs]` `enabled` (default true; false oculta la barra de pestañas y sus botones), `show_new_button` y `show_close_button` para ocultar el botón de nueva pestaña o los cierres por pestaña (default true), overrides `#rrggbb` opcionales `strip_bg`, `active_bg`, `active_fg`, `inactive_bg`, `inactive_fg`, `accent` (por defecto heredan tema/skin) `[[ui.tabs.color_rules]]` (reglas ordenadas con wildcards `match_title`/`match_cwd` y colores por pestaña activa/inactiva/accent; ganan reglas posteriores y override manual), fuente/espaciado de celdas, forma/blink del cursor, animaciones (respetar reduced motion).
- **Render de celdas:** política bold-as-bright, estilos italic/underline, color de underline, ligaduras on/off (sin romper el mapeo de celdas), familias de fuentes emoji/fallback, transparencia/imágenes de fondo. `[ui.rendering]` (`prefer_font` default false; `box_drawing`, `block_elements`, `braille` default true) controla los sprites geométricos de `U+2500..=257F`, `U+2580..=259F` y `U+2800..=28FF`: por defecto los sprites ganan a la fuente, `prefer_font = true` prefiere el glifo de la fuente con sprites como fallback, y desactivar un toggle cae al glifo de la fuente/bitmap. Las sombras usan dithering en coordenadas globales, los trazos de caja escalan por eje y los puntos braille usan `div_ceil(2)` de alto.
- **Shaders:** `[effects]` carga pipelines WGSL externos (límites verificados, validados por wgpu/naga, sin acceso a archivos/red, shaders inválidos se omiten con aviso) más el built-in `x-trail`; ver [Shaders y efectos personalizados](04-shaders.md).
- **Plugins:** status items, docks/sidebars, popovers, entradas de paleta, keybindings, paneles de settings vía API del host (`10-architecture/04-plugin-model.md`), renderizados con tokens del tema y etiquetas de procedencia.
- **Workflows/command palette:** workflows declarativos YAML/TOML, prompts con parámetros, keybindings, overrides por perfil.

## Reglas de accesibilidad y calidad

1. Los temas por defecto cumplen WCAG AA para texto, cursor, selección y controles; `corvnox-config`/CLI incluyen chequeo de contraste y CI renderiza una tarjeta de prueba de color.
2. Alto contraste, reduced motion, reduced transparency y variantes color-blind-safe son de primera clase; ningún estado se comunica solo por color.
3. Fuentes/temas/iconos requieren licencia/procedencia en `NOTICE`; no empaquetar assets sin licencia; los directorios de temas del usuario son datos no confiables (tamaño/profundidad acotados, sin ejecución de código).
4. Las transiciones light/dark/auto disparan redibujado completo y recolorean celdas existentes (las celdas guardan `ColorSpec` sin resolver, no solo RGB).
5. El sistema de temas vive en `corvnox-config` (modelo, import/export, validación); `corvnox-render` resuelve tokens; las apps nunca parsean archivos de tema directamente.
6. El hot reload es atómico; un tema inválido conserva el último tema bueno y muestra error con ruta/línea.
7. Tests: fixtures de import/export por formato, roundtrip, chequeos de contraste, tokens faltantes/extra, archivos malformados, override/reset OSC en runtime, captura de UI/test-card en light/dark/high-contrast.

## Superficie de temas de la app Corvus

Corvus expone 39 tokens de chrome validados y 6 presets (Berlin, London,
Dracula, Solarized Dark, Nord, Paper) en su panel de temas en vivo: mockup de
preview, contraste WCAG inline, swatches, grupos colapsables, controles
numéricos de opacidad/radio/divisor, importar/exportar TOML acotado (16 KiB,
atómico 0600), guardar/revertir/reset, acentos por workspace (`#rrggbb`) y
estados opacos con `theme.high_contrast`.
