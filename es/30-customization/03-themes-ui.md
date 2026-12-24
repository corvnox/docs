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

- **Chrome:** modos de barra de título/tab bar, padding, corner radius, opacidad/acrílico (según soporte del SO), fuente/espaciado de celdas, forma/blink del cursor, animaciones (respetar reduced motion).
- **Render de celdas:** política bold-as-bright, estilos italic/underline, color de underline, ligaduras on/off (sin romper el mapeo de celdas), familias de fuentes emoji/fallback, glifos propios de cajas/bloques, transparencia/imágenes de fondo.
- **Shaders:** presets declarativos opcionales validados por el host (sin acceso a archivos/red; uniforms/tiempo limitados; errores de compilación desactivan el efecto) para fondo/cursor/campana. Los shaders custom son código del usuario: advertir, validar subconjunto de API, aislar fallas; no correr shaders arbitrarios sin límites.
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
