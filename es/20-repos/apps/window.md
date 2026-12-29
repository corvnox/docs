# window
**Capa:** Host GUI de escritorio · **Depende de:** types, render, gpu, session/ipc, config, platform · **Usado por:** usuarios finales (Linux/macOS/Windows).

**Layout de código:** [RFMT](../../40-standards/05-code-structure.md).

## Árbol estructural

```text
window/
├── Cargo.toml
├── Cargo.lock
├── rust-toolchain.toml
├── README.md
├── LICENSE / NOTICE
├── deny.toml
├── .github/workflows/ci.yml
├── crates/window/
│   ├── Cargo.toml                   # winit + render/gpu + session/ipc + config + platform
│   ├── src/
│   │   ├── main.rs
│   │   ├── app/{mod.rs,state/*}     # app state/lifecycle, eventos, puente render/effects
│   │   ├── config/{mod.rs,ui.rs,effects.rs,theme.rs,skin/*,reload.rs,clipboard.rs,persist.rs}
│   │   ├── hosts/{mod.rs,linux.rs,macos.rs,windows.rs} # chrome nativo/APIs del SO
│   │   ├── ui/{mod.rs,tabs.rs,titlebar.rs,settings.rs,menu.rs,overlay.rs,canvas.rs,...}
│   │   ├── gpu/{mod.rs,compositor/*,scene/*,material/*,presenter/*,shaders/*}
│   │   ├── effects/{mod.rs,loader.rs,pipeline/*,prelude.rs,scheduler.rs,vars.rs,runtime/*,builtins/*}
│   │   ├── panes/, input/, clipboard/, session_bridge.rs, fonts_bridge.rs
│   │   └── tests/{startup.rs,decorations.rs,transparency_fallback.rs,hot_reload.rs,ime_smoke.rs}
├── assets/icons/                    # licensed icons only; fonts via system/render
├── packaging/{linux/,macos/,windows/}
├── benches/startup.rs
└── docs/README.md
```

## Qué va en cada parte

- Ciclo de vida/event loop de la app, panes/tabs/layouts, teclado/mouse/IME/atajos, titlebar nativa/custom/oculta, pedidos de transparencia/acrílico/vibrancia con fallback, settings/command palette/diálogos, notificaciones, puente de sesión (directo/daemon).
- `gpu/`: compositor offscreen RGBA premultiplicado (limpia la escena con `ui.window.opacity`, compone vistas straight-alpha source-over), pasada de chrome más blur interno de glass solo bajo el chrome, política `gpu/material` que mapea `platform::window_material` a `MaterialState`, y present pass que aplica `opacity` top-level y el alpha mode de la superficie.
- `effects/`: loader externo de `.pipeline`/`.wgsl` (bundle `<name>/<name>.pipeline` primero, plano heredado como fallback, built-in `x-trail` embebido en `builtins/x-trail/`), parser/vars/scheduler/runtime acotados; `[effects]` deshabilitado o vacío tiene coste cero y el WGSL se valida con wgpu/naga.
- `config/`: `[ui.window]` (`background`, `opacity`, `blur`, `transparent_cells`, `transparency.*`), `[ui.rendering]` (`prefer_font` default false; `box_drawing`, `block_elements`, `braille` default true controlan sprites geométricos), `[ui.tabs]` (`enabled` true por defecto; `show_new_button`, `show_close_button`; colores opcionales `strip_bg`/`active_bg`/`active_fg`/`inactive_bg`/`inactive_fg`/`accent`; reglas `[[ui.tabs.color_rules]]`), `[effects]`, más skins/temas con recarga atómica; la tab strip respeta los toggles de nueva pestaña y cierre por pestaña.

## Contratos y fronteras

- Único repo con ventana de escritorio/chrome nativo; la lógica de terminal queda en kernel/session/render; parseo de config en config; helpers de chrome del SO pueden usar crates de platform.
- Los modos de chrome y transparencia se resuelven por capacidad de SO mediante `platform::window_material` con fallback seguro; el glass interno difumina solo el contenido de la escena bajo el chrome y nunca finge blur del escritorio; reduced transparency se respeta donde la plataforma lo reporta; nunca paniquear ni encerrar al usuario en ventana inamovible; árbol de accesibilidad para pestañas/controles.
- Arranque/latencia/render no deben bloquearse por config/fuentes/plugins; hot reload aplica en vivo y conserva la última config buena; los effects se reconstruyen al cambiar la config; sin UI nativa arbitraria de plugins.
- Sin código de protocolos de terminal acá; eventos de teclado pasan por el encoder de `corvnox-input` vía session.

## Manual de construcción

- Conectar adaptadores al core; mantener `app/` chico y mover lógica de dominio a crates.
- El event loop usa `ApplicationHandler` de winit + surface wgpu; agendar frames por damage/vsync; pausar por oclusión/minimizado; manejar device loss con fallback software; arrancar con fuentes/config lazy; validar geometría de ventana contra monitores/DPI actuales con un comando de reset.
- Los modos de chrome y el comportamiento de material/transparencia siguen [Barra de título y ventana](../../30-customization/01-titlebar-window.md), [Transparencia y acrílico](../../30-customization/02-transparency-acrylic.md) y [Shaders y efectos personalizados](../../30-customization/04-shaders.md); este repo posee la implementación winit/SO, reporta material/fallback/hint resueltos, y cablea botones de pestañas y effects.
- Input/UI: IME preedit/commit/candidatos, dead keys/AltGr, touchpad/mouse/wheel, drag-drop con rutas quotadas, atajos conscientes de kitty vs input de app, copiar/pegar con protección de pegado, notificaciones/campana, settings/command palette/diálogos, árbol de accesibilidad para pestañas/controles/texto de terminal.
- Probar modos de chrome headless (Weston headless/Xvfb) y en compositores reales; validar DPI/geometría de monitores y caminos de teclado para arrastre de titlebar/tabs, resize y fullscreen; respetar ajustes de contraste/accesibilidad.
- Packaging: desktop entry systemd/AppImage por distro; bundle macOS/notarización; MSIX/winget Windows más adelante; todos los assets con licencia.
- Medir arranque/memoria/latencia en cada plataforma al release.

## Puertas de calidad

- Tests de fallback de decoración/transparencia, tests de material/glass alpha, tests de loader/parser/runtime de effects, hot reload, smoke IME, bench de arranque, smoke Weston headless/Xvfb; chequeos reales macOS/Windows antes de release.
