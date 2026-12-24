# corvnox-app-window

**Capa:** Host GUI de escritorio · **Depende de:** types, render, render-gpu, session/ipc, config, platform · **Usado por:** usuarios finales (Linux/macOS/Windows).

**Layout de código:** [RFMT](../../40-standards/05-code-structure.md).

## Árbol estructural

```text
corvnox-app-window/
├── Cargo.toml
├── Cargo.lock
├── rust-toolchain.toml
├── README.md
├── LICENSE / NOTICE
├── deny.toml
├── .github/workflows/ci.yml
├── crates/corvnox-app-window/
│   ├── Cargo.toml                   # winit + render/render-gpu + session/ipc + config + platform
│   ├── src/
│   │   ├── main.rs
│   │   ├── app/{mod.rs,state.rs,lifecycle.rs} # app state/lifecycle; wires adapters to core
│   │   ├── event_loop.rs            # winit ApplicationHandler; frame scheduling
│   │   ├── hosts/{mod.rs,linux.rs,macos.rs,windows.rs} # native window chrome/OS APIs
│   │   ├── chrome/{mod.rs,native.rs,client.rs,titlebar.rs,tabs.rs,controls.rs,drag.rs,wayland.rs,x11.rs,macos.rs,windows.rs}
│   │   ├── panes/{mod.rs,layout.rs,splits.rs,zoom.rs,focus.rs}
│   │   ├── input/{mod.rs,shortcuts.rs,actions.rs,ime.rs,keymap.rs}
│   │   ├── ui/{mod.rs,settings.rs,command_palette.rs,dialogs.rs,notifications.rs,accessibility.rs}
│   │   ├── session_bridge.rs        # direct SessionHost or daemon IPC client
│   │   ├── theme_bridge.rs
│   │   └── transparency.rs          # OS capability detection + fallback resolution
│   └── tests/{startup.rs,decorations.rs,transparency_fallback.rs,hot_reload.rs,ime_smoke.rs}
├── assets/icons/                    # licensed icons only; fonts via system/render
├── packaging/{linux/,macos/,windows/}
├── benches/startup.rs
└── docs/README.md
```

## Qué va en cada parte

- Ciclo de vida/event loop de la app, panes/tabs/layouts, teclado/mouse/IME/atajos, titlebar nativa/custom/oculta, pedidos de transparencia/acrílico/vibrancia con fallback, settings/command palette/diálogos, notificaciones, puente de sesión (directo/daemon).

## Contratos y fronteras

- Único repo con ventana de escritorio/chrome nativo; la lógica de terminal queda en kernel/session/render; parseo de config en config; helpers de chrome del SO pueden usar crates de platform.
- Los modos de chrome y transparencia se resuelven por capacidad de SO con fallback nativo seguro; nunca encerrar al usuario en ventana inamovible; árbol de accesibilidad para pestañas/controles.
- Arranque/latencia/render no deben bloquearse por config/fuentes/plugins; hot reload aplica en vivo y conserva la última config buena; sin UI nativa arbitraria de plugins.
- Sin código de protocolos de terminal acá; eventos de teclado pasan por el encoder de input del kernel vía session.

## Manual de construcción

- Conectar adaptadores al core; mantener `app/` chico y mover lógica de dominio a crates.
- El event loop usa `ApplicationHandler` de winit + surface wgpu; agendar frames por damage/vsync; pausar por oclusión/minimizado; manejar device loss con fallback software; arrancar con fuentes/config lazy; validar geometría de ventana contra monitores/DPI actuales con un comando de reset.
- Los modos de chrome y el comportamiento de material/transparencia siguen [Barra de título y ventana](../../30-customization/01-titlebar-window.md) y [Transparencia y acrílico](../../30-customization/02-transparency-acrylic.md); este repo posee la implementación winit/SO y reporta material no soportado con fallback.
- Input/UI: IME preedit/commit/candidatos, dead keys/AltGr, touchpad/mouse/wheel, drag-drop con rutas quotadas, atajos conscientes de kitty vs input de app, copiar/pegar con protección de pegado, notificaciones/campana, settings/command palette/diálogos, árbol de accesibilidad para pestañas/controles/texto de terminal.
- Probar modos de chrome headless (Weston headless/Xvfb) y en compositores reales; validar DPI/geometría de monitores y caminos de teclado para arrastre de titlebar/tabs, resize y fullscreen; respetar ajustes de contraste/accesibilidad.
- Packaging: desktop entry systemd/AppImage por distro; bundle macOS/notarización; MSIX/winget Windows más adelante; todos los assets con licencia.
- Medir arranque/memoria/latencia en cada plataforma al release.

## Puertas de calidad

- Tests de fallback de decoración/transparencia, hot reload, smoke IME, bench de arranque, smoke Weston headless/Xvfb; chequeos reales macOS/Windows antes de release.
