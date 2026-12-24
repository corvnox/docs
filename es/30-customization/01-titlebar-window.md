# Barra de título y decoración de ventana

El chrome de ventana es una **decisión de config con fallbacks por SO**, no un marco hardcodeado. El usuario puede conservar decoraciones nativas, ocultar la barra de título, usar la tira de pestañas como barra de título o dibujar controles completamente propios.

## Superficie de config

```toml
[ui.window]
decorations = "none"     # native | client | none
titlebar = "tabs"        # native | hidden | tabs | custom
controls = "overlay"     # native | overlay | none  (ubicación close/max/min)
tab_bar = "top"          # top | bottom | left | right | hidden
drag_region = "tabs"     # tabs | titlebar | empty-area | none
double_click = "maximize" # maximize | minimize | none
corner_radius = 10       # donde se soporte; 0 = recto
padding = 8
```

Los overrides por SO heredan de `[ui.window]`:

```toml
[ui.window.linux]
decorations = "client"   # depende de compositor Wayland/X11
[ui.window.macos]
titlebar = "hidden"
[ui.window.windows]
titlebar = "tabs"
```

## Modos

- **`native`:** decoraciones del SO/servidor (SSD): GTK/Wayland `xdg-decoration`, KWin/Mutter/Sway, barra de Cocoa, área no cliente de Win32. Lo más seguro para accesibilidad, snapping, arrastre, menús del sistema.
- **`client`:** decoraciones del cliente (CSD): la app dibuja su barra/controles. Fallback de Wayland cuando el compositor no decora; requiere regiones de hit-test para arrastre/resize, mover/redimensionar por teclado, menú de ventana, Snap Layouts (Windows), ubicación de botones tipo semáforo (macOS).
- **`none` + `titlebar = "hidden"`:** terminal borderless a pantalla completa del área útil. Aun así debe ofrecer: región de arrastre, bordes/handles de resize, atajos de teclado para mover/redimensionar/minimizar/maximizar/cerrar, menú de ventana accesible y forma de mostrar controles al hover/foco. Nunca encerrar al usuario en una ventana inamovible.
- **`titlebar = "tabs"`:** la tira de pestañas ocupa el área de la barra de título; el título de la pestaña activa actúa como título de ventana; el área vacía arrastra la ventana; los controles se superponen o van al final; doble clic = maximizar (configurable).
- **`custom`:** tira/etiqueta/controles dibujados con tokens de tema; más libertad de layout, mayor carga de testing por plataforma.

## Notas por plataforma

- **Linux/Wayland:** negociación `xdg-decoration`; si el compositor dibuja SSD varía. CSD requiere `xdg-shell` + hit-test de `wl_pointer` y requests `xdg_toplevel.move`/`resize`. Escala fraccional y bordes redondeados (`wp_viewporter`/compositor) necesitan pruebas por compositor (KDE, GNOME, Sway/wlroots, Hyprland, niri). El menú global/IME/ubicación de ventana candidata deben seguir funcionando.
- **Linux/X11:** `_MOTIF_WM_HINTS`/CSD de GTK/hints EWMH para ventanas sin decoración, `_NET_WM_MOVERESIZE` para arrastre/resize; los compositores pueden agregar sombras/bordes. XWayland se comporta como X11.
- **macOS:** barra de `NSWindow` transparente/full-size content view, titlebar oculta con botones semáforo (`titlebarAppearsTransparent`), `titleVisibility = .hidden`, constraints de safe-area/toolbar, pantalla completa nativa, Stage Manager, `NSTitlebarAccessoryViewController` para pestañas; los botones semáforo deben seguir accesibles (arriba a la izquierda) o haber alternativas de teclado.
- **Windows 10/11:** `WM_NCCALCSIZE`/frame custom, `DwmExtendFrameIntoClientArea`, soporte de Snap Layouts, hit-testing `WM_NCHITTEST`, cambios de DPI, menú de sistema con Alt+Espacio, bordes de alto contraste, esquinas redondeadas (DWM Win11). La titlebar oculta debe preservar Snap Layouts y accesibilidad (`IAccessible`/UIA window pattern).

## Reglas de accesibilidad y seguridad

1. Todo modo oculto/custom debe ser operable solo con teclado (mover, redimensionar, maximizar, cerrar, pestañas, ventanas).
2. Respetar ajustes del SO: reducir transparencia, alto contraste, mostrar scrollbars siempre, descubrimiento por lector de pantalla de los controles; exponer titlebar/pestañas en el árbol de accesibilidad.
3. La geometría guardada se valida contra monitores/DPI actuales; desconectar un monitor o cambiar escala nunca deja la ventana fuera de pantalla; existe comando de reset.
4. Si el compositor/SO no soporta una función, se cae a decoraciones nativas y se reporta; nunca fallar el arranque por un modo de decoración no disponible.
5. Tests: Linux Wayland (Weston/wlroots headless + compositores reales), X11 (Xvfb), macOS, Windows; resize/drag/maximize/restore/fullscreen/DPI; el modo por defecto en el primer arranque es `native`.
