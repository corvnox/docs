# corvus
**Capa:** App GUI de escritorio (complementaria a `window`) · **Depende de:** session, render, kernel, input, graphics, ssh, fonts, skins, platform, kit de host de window · **Consumido por:** usuarios finales (Linux primero).

**Estructura de código:** [RFMT](../../40-standards/05-code-structure.md).

## Árbol estructural

```text
corvus/
├── Cargo.toml / Cargo.lock / rust-toolchain.toml / deny.toml
├── README.md / LICENSE / NOTICE
├── packaging/{corvus.desktop,corvus.svg}
├── src/
│   ├── main.rs / lib.rs             # CLI fina y cableado del crate
│   ├── cli/                         # parseo --smoke/--config/--state/--open
│   ├── model/                       # pestañas, árbol libre de splits + arrastre,
│   │                                # sidebar, specs de panel, contrato de widget
│   │                                # de pestañas, contexto, paleta, perfiles
│   ├── config/                      # esquema TOML validado, rutas XDG, guardado
│   ├── state/                       # estado persistido aparte (0600, acotado)
│   ├── theme/                       # Berlin + presets + tokens RGB resueltos
│   ├── ssh/                         # almacén de perfiles, argv estricto, helper
│   ├── terminal/                    # spawn, PaneRuntime, render, métricas, graphics, export
│   ├── ui/                          # paleta, fuentes, hit map, modelo y pintado
│   ├── app/                         # estado, acciones, input, modales,
│   │                                # persistencia, smoke, constructor de modelo
│   └── host/                        # bucle winit + presentador wgpu
└── tests/                           # smoke de pintado, PTY, daemon IPC, SSH falso
```

## Qué pertenece a cada sitio

- Ciclo de la app, chrome de sidebar/pestañas/splits, panel de temas, modal de
  gestión SSH, paleta de comandos y menús contextuales.
- Paneles de terminal Corvnox reales: runtime directo con `SessionBridge`
  usando `corvnox-session`, `corvnox-kernel`, `corvnox-input`, `corvnox-render`
  y almacenes/capas acotados de `corvnox-graphics` para imágenes Kitty, Sixel e
  iTerm2.
- Contrato del widget de pestañas: snapshot (título/acento/cwd/tipo/perfil/
  estado/atención/progreso/fijado) y acciones (seleccionar/cerrar/renombrar/
  fijar/mover/detach).
- Config de Corvus aparte (`$XDG_CONFIG_HOME/corvnox/corvus/config.toml`) y
  estado (`$XDG_STATE_HOME/corvnox/corvus/state.toml`).

## Contratos y límites

- Nunca implementa lógica VT/protocolo/PTY aquí; las terminales son paneles
  Corvnox reales.
- Sin `unsafe` (`#![forbid(unsafe_code)]`), RFMT archivos <=100 líneas y `mod.rs`
  solo de cableado.
- Config/estado son datos no confiables: tamaño acotado, rechazo de symlinks,
  esquemas estrictos (`deny_unknown_fields`), títulos/etiquetas/cwd saneados y
  escritura atómica `0600`.
- SSH usa argv estricto de `corvnox-ssh` (`StrictHostKeyChecking=yes`), nunca
  guarda secretos, pide confirmación antes de conectar y los paneles SSH
  restaurados quedan pendientes (sin autoconexión); si falta el helper se oculta
  o usa el fallback.
- Los splits libres recursivos no tienen grid fijo ni límite de 4 paneles; los
  límites son `max_panes` configurable y los mínimos de pane al arrastrar.

## Manual de construcción

- Reutiliza el presentador GPU público, canvas/fuentes y `SessionBridge` de
  `window` en vez de duplicar el motor; el layout/pintado vive en `corvus`.
- Cada funcionalidad debe ser visible y testeable; `--smoke` debe fallar si no
  se pintan sidebar, pestañas, separadores, bordes o superficies de terminal.
- Mantén las opciones de cursor mapeadas a los estilos de parpadeo de
  `corvnox-render`, respeta reduced-motion y usa las métricas compartidas.

## Gates de calidad

- `fmt --check`, `clippy --all-targets -- -D warnings`, `cargo test`,
  `cargo build --release`, `corvus --smoke` (`CORVUS_SMOKE_OK`).
- Tests unitarios de modelo/config/estado/tema/SSH; integración de smoke
  pintado, PTY real con input/render, IPC del daemon de sesión y SSH falso
  (`CORVNOX_SSH_BIN`).
- Seguridad: estado corrupto/hostil/sobredimensionado, rechazo de symlinks,
  nombres de perfil inseguros, sin secretos en estado/logs, confirmaciones.
