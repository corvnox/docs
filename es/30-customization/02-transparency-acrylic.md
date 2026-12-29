# Transparencia, blur, Acrylic, Mica y vibrancia

La translucidez del fondo la **pide la terminal pero la concede el SO/compositor**. Corvnox detecta la capacidad, aplica el mejor material disponible y cae limpio a un fallback. Nunca simula blur pintando una captura vieja del escritorio.

## Superficie de config

```toml
opacity = 0.92              # multiplicador global top-level, 0.2..=1.0 (present pass)

[ui.window]
background = "acrylic"      # solid | transparent | blur | acrylic | mica | vibrancy
opacity = 0.92              # alpha de la capa de fondo, 0.0..=1.0
blur = true                 # pedir blur al compositor/SO cuando exista
transparent_cells = false   # SGR no tiene alpha; default false

[ui.window.transparency]
respect_reduced_transparency = true
fallback = "solid"          # solid | dim | none
# prefer = "mica"           # override opcional del modo de fondo
```

Precedencia: `prefer` (si está) pisa `background` -> sin `prefer`, `blur = true` promueve un `background` no vendor a `blur` -> reduced transparency reemplaza el pedido por `fallback` -> chequeo de capacidad (un material no soportado aún puede usar `blur` genérico si se pidió y está soportado) -> `fallback`. El material resuelto, el motivo del fallback y el hint se registran una vez por cambio (`window material: requested=... applied=...`).

## Realidad por plataforma

### Windows 10/11

- Los backdrops DWM están implementados en `platform` (`cfg(windows)`): `Mica` mapea a `DWMWA_SYSTEMBACKDROP_TYPE = DWMSBT_MAINWINDOW`; `Blur`/`Acrylic` mapean a `DWMSBT_TRANSIENTWINDOW` y extienden el marco al área cliente (`DwmExtendFrameIntoClientArea`), vía `DwmSetWindowAttribute`.
- DWM no ofrece transparencia plana ni vibrancia: `Transparent`/`Vibrancy` resuelven a `solid` con motivo. Un `HWND` nulo o una llamada DWM rechazada resetea backdrop/marco y cae a `solid`; el adaptador nunca paniquea.
- El backdrop exige composición correcta (alpha de clear/premultiplicado, sin cubrir todo con opaco) y chrome que coopere; probar escritorio remoto, DPI multimonitor y alto contraste. La descripción de Windows hoy no reporta señal de reduced transparency.

### macOS

- La vibrancia nativa AppKit (`NSVisualEffectView`/`NSGlassEffectView`) está **pendiente**; no se llama FFI Objective-C. El adaptador reporta que no hay soporte de vibrancia y devuelve `solid` opaco con `fallback=macos-material-backend-pending` y un hint, nunca un material falso.
- El contrato de plataforma queda listo para un backend futuro; reduced transparency y controles de accesibilidad siguen en falso/sin probar hasta que aterrice.

### Linux (Wayland/X11)

- Wayland no tiene protocolo portable de blur por ventana; el blur real es del compositor. Hyprland y KWin se detectan con `compositor_blur` y soportan `blur`/blur genérico con sus propias reglas (Corvnox muestra el hint y nunca edita la config del compositor ni inyecta reglas). GNOME/Mutter, Sway y Wayland genérico tienen transparencia pero **sin blur**: el resolver cae según la política y reporta el hint.
- X11 da transparencia; el blur necesita un compositing manager opcional como picom o compton (se muestra hint) que Corvnox no configura.
- Reduced transparency no tiene señal portable en Linux por variables de entorno: Linux siempre reporta `reduced_transparency = false`.

## Alpha por píxel y glass interno

- Los panes son capas reales straight-alpha por píxel: la capa de fondo es translúcida y texto, cursor y selección quedan opacos. Las vistas se componen con source-over (`One / OneMinusSrcAlpha`) en una escena RGBA premultiplicada; el swapchain prefiere `PreMultiplied` (fiable en Wayland/Linux), luego `PostMultiplied`, luego `Inherit`; solo Pre/Post explícitos cuentan como transparentes, y una superficie opaca fuerza alpha a `1.0`.
- `ui.window.opacity` limpia la capa de fondo; `opacity` top-level multiplica el present pass final. Ambos se clampan y se fuerzan a `1.0` si la superficie es opaca o si reduced transparency elige un fallback solid opaco.
- El glass/acrílico propio de Corvnox es un blur interno del contenido de la escena **solo bajo el chrome** (una pasada de cobertura de chrome difumina la escena nítida y compone el chrome encima). No difumina el escritorio, nunca captura una captura falsa del escritorio, y solo corre si el material resuelto o el blur explícito lo piden.
- SGR no tiene alpha y las celdas truecolor son opacas, así que `transparent_cells` es false por defecto y los fondos de celda quedan opacos en el camino de salida actual.

## Accesibilidad, contraste y reglas de fallback

1. `respect_reduced_transparency = true` por defecto: cuando la plataforma reporta reduced transparency, el resolver usa el `fallback` configurado (`solid` o `dim` si hay transparencia) y desactiva el glass interno.
2. Nunca bajar el contraste de texto/cursor debajo de guardrails configurables WCAG AA sin override explícito del usuario; ofrecer panel opaco para la zona del prompt/cursor o overlay dim.
3. Temas de alto contraste fuerzan fondos opacos; bordes de foco y selección no deben desaparecer sobre superficies translúcidas.
4. Si un efecto pedido no se soporta o falla en runtime, caer a `solid`/`dim`, registrar motivo y hint, y nunca crashear ni quedar en pantalla negra.
5. Rendimiento: el blur del compositor es trabajo GPU del compositor y el glass interno está acotado; pausar efectos pesados si está oculta; probar GPUs integradas, compositors software y sesiones remotas.
6. Tests: detección de capacidad por SO/compositor, matriz de reduced-transparency, reporte de fallback/hint, composición alpha por píxel y glass, chequeos de contraste.
