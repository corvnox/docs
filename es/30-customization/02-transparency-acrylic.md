# Transparencia, blur, Acrylic, Mica y vibrancia

La translucidez del fondo la **pide la terminal pero la concede el SO/compositor**. Corvnox detecta soporte, aplica el mejor material disponible y cae limpio a un fallback. Nunca simula blur pintando una captura vieja del escritorio.

## Superficie de config

```toml
[ui.window]
background = "acrylic"   # solid | transparent | blur | acrylic | mica | vibrancy
opacity = 0.92           # 0.0-1.0 para la capa de fondo de la terminal
blur = true              # pedir blur al compositor/SO cuando exista
transparent_cells = false # ¿permitir alpha en bg SGR? default off; truecolor no tiene alpha
```

```toml
[ui.window.transparency]
respect_reduced_transparency = true
fallback = "solid"       # solid | dim | none
[customization.windows]  # preferencia opcional de material por SO
prefer = "mica"          # mica | acrylic | blur | transparent
```

Precedencia: preferencia explícita por SO -> `background` genérico -> accesibilidad del SO (reducir transparencia) -> `solid` seguro. El modo resuelto y el motivo del fallback se muestran en settings/logs.

## Realidad por plataforma

### Windows 10/11

- **Mica / Mica Alt / Acrylic / Tabbed** son system backdrops de DWM en Windows 11 (`DWMWA_SYSTEMBACKDROP_TYPE` vía `DwmSetWindowAttribute`), con `DwmExtendFrameIntoClientArea` para extender el marco al cliente. Mica es sutil y tintado por el wallpaper; Acrylic es blur+saturación; la disponibilidad depende de build/GPU/tema.
- Windows 10 tiene Acrylic vía APIs de composición (no igual de garantizado; verificar build); fallback a solid/dim.
- El backdrop DWM exige composición/transparencia correcta en swapchain/render pass (alpha de clear, alpha premultiplicado, sin cubrir todo con opaco); titlebar/chrome custom debe cooperar.
- Respetar el ajuste de accesibilidad "Efectos de transparencia"; probar alto contraste, escritorio remoto, DPI multimonitor, modo batería/rendimiento.

### macOS

- **Vibrancia/material** vía `NSVisualEffectView` (sidebar, under-window, hudWindow, popover, etc.) detrás de la content view; `allowsVibrancy` y `titlebarAppearsTransparent` para chrome; full-size content view extiende debajo de la toolbar.
- `NSWorkspace.accessibilityDisplayShouldReduceTransparency` debe forzar material opaco/fallback. Pantalla completa, Stage Manager, Mission Control, apariencia claro/oscuro, mayor contraste y capas Metal necesitan pruebas.
- Composición de capa Metal: la superficie de la terminal debe ser transparente donde aplica el alpha de fondo; texto/glifos siguen opacos para legibilidad.

### Linux (Wayland/X11)

- **No existe un protocolo Wayland portable para blur de ventana**. Blur/acrílico depende del compositor:
  - KDE Plasma/KWin: efecto blur + reglas de ventana; protocolo/efectos blur de KWin para ventanas Wayland.
  - Compositors basados en wlroots (Sway, Hyprland, niri, river...): soporte de blur variable; Hyprland/niri exponen ajustes/reglas de blur para ventanas; los protocolos/escenas blur de wlroots evolucionan.
  - GNOME Shell/Mutter: no hay protocolo general de blur por ventana (pueden existir extensiones); ventanas transparentes funcionan, blur normalmente no.
  - Compositors X11: picom/KWin/compton pueden hacer blur detrás de ventanas ARGB (`_NET_WM_WINDOW_OPACITY`, visual ARGB).
- Corvnox pide una superficie transparente y expone pistas de config; **no** edita la config del compositor ni inyecta reglas automáticamente. Settings muestra "blur no soportado por el compositor" con instrucciones y cae a transparent/solid.
- Visual ARGB de X11 vs buffers alpha de Wayland difieren; esquinas redondeadas requieren soporte del compositor o clipping por shader; artefactos de blur/tearing al resize/escala deben probarse.

## Transparencia por celda vs por ventana

- El alpha de ventana aplica solo a la **capa de fondo** de la terminal; texto, cursor, selección e imágenes siguen legibles.
- SGR no tiene alpha; las celdas truecolor son opacas. `transparent_cells` no es estándar; si alguna vez se soporta, definir espacio de color/premultiplicación y probar con imágenes/video. Default off.
- Imágenes/video de fondo (plano de media) se componen detrás de las celdas; guard de contraste y dim opcional mantienen el texto legible.

## Accesibilidad, contraste y reglas de fallback

1. Default `respect_reduced_transparency = true`: si el SO pide reducir transparencia, usar solid/dim opaco y no aplicar blur.
2. Nunca bajar el contraste de texto/cursor debajo de guardrails configurables WCAG AA sin override explícito del usuario; ofrecer "panel opaco" para la zona del prompt/cursor o un overlay dim.
3. Temas de alto contraste fuerzan fondos opacos. Bordes de foco/selección no deben desaparecer sobre fondos translúcidos.
4. Si un efecto pedido no se soporta o falla en runtime, caer a `solid`/`dim` y registrar por qué; nunca crashear ni quedar en pantalla negra.
5. Rendimiento: blur/acrílico es trabajo GPU del compositor; pausar shaders/animaciones pesadas si está oculta; probar en GPUs integradas, compositors software y sesiones remotas.
6. Tests: detección de capacidades por SO/compositor, cambio en vivo de reduced-transparency, matriz de fallback, capturas con texto/imágenes/cursor sobre superficies transparentes/blur, chequeos de contraste.
