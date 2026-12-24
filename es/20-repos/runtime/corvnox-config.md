# corvnox-config

**Capa:** Configuración y temas · **Depende de:** solo `corvnox-types` · **Usado por:** apps, session, cli; los valores de política se inyectan a render/graphics/media/extensions.

**Layout de código:** [RFMT](../../40-standards/05-code-structure.md).

## Árbol estructural

```text
corvnox-config/
├── Cargo.toml
├── Cargo.lock
├── rust-toolchain.toml
├── README.md
├── LICENSE / NOTICE
├── deny.toml
├── .github/workflows/ci.yml
├── crates/corvnox-config/
│   ├── Cargo.toml                   # deps: types only; no kernel/render/app
│   ├── src/
│   │   ├── lib.rs
│   │   ├── schema/{mod.rs,general.rs,terminal.rs,ui.rs,window.rs,transparency.rs,graphics.rs,media.rs,plugins.rs,ipc.rs,keymap.rs,theme.rs}
│   │   ├── loader/{mod.rs,toml.rs,kdl.rs,yaml.rs,json.rs,include.rs}  # pluggable loaders
│   │   ├── merge.rs                 # defaults < system < user < profile < CLI < runtime
│   │   ├── validate.rs              # paths/lines errors, unknown-key warnings, strict mode
│   │   ├── hot_reload.rs            # notify debounce, off-thread parse, atomic Arc swap, last-good
│   │   ├── theme/{mod.rs,model.rs,import.rs,export.rs,contrast.rs,builtin.rs}
│   │   ├── paths.rs                 # XDG/macOS/Windows config dirs
│   │   ├── migrate.rs
│   │   ├── profiles.rs
│   │   └── cli_overrides.rs
│   ├── themes/builtin/{dark.toml,light.toml,high-contrast.toml}
│   └── tests/{schema_snapshot.rs,precedence.rs,import_export.rs,hot_reload.rs,invalid_config.rs,contrast.rs,cycles.rs}
├── fixtures/{alacritty,kitty,iterm2,wt,base16,base24,xresources,pywal}/
└── docs/README.md
```

## Qué va en cada parte

- Esquema canónico de config (ventana/titlebar/transparencia/UI/terminal/graphics/media/plugins/IPC/keymap/tema), loaders, precedencia/merge, validación, migraciones, perfiles, hot reload.
- Modelo de tema + importadores/exportadores (Alacritty, Kitty, iTerm2, Windows Terminal, base16/base24, Xresources, pywal), temas incorporados, checker de contraste.

## Contratos y fronteras

- Sin dependencias de kernel/render/app: produce un snapshot `Config` inmutable validado que consumen los dueños.
- La config no está atada a una sintaxis: TOML por defecto, loaders KDL/YAML/JSON seleccionables; Lua/Rhai confiable (fase 5) produce el mismo modelo vía trait proveedor.
- Una recarga inválida conserva la última config buena; parseo fuera del hilo de UI; debounce + swap atómico; nunca ejecutar contenido de archivos; ciclos/profundidad/tamaño de includes acotados.
- Los archivos de tema son datos no confiables: tamaño acotado, sin scripts, tokens validados; los overrides OSC de apps en runtime se superponen y resetean, nunca se persisten solos.

## Manual de construcción

- Agregar un setting nuevo: struct de esquema + validación + default + docs (EN/ES) + tests; nunca leer env/archivos ad hoc en otros crates.
- Los loaders implementan un trait; parser/writer con feature-gate; claves desconocidas warning/error con ruta.
- Los importadores mapean tokens faltantes desde defaults y preservan metadata de fuente/licencia; fixtures por formato y tests roundtrip.
- Tests de hot reload incluyen carreras, archivo inválido, archivo borrado, cambio de include, cambio de perfil, cambio de tema del SO.
- Mantener los ejemplos de docs sincronizados con los snapshots de esquema.

## Puertas de calidad

- Snapshot de esquema, matriz de precedencia, fixtures import/export, config inválida/includes/ciclos, atomicidad de hot reload, contraste; `theme check/import/export` del CLI usa este crate.

## Esquema, loaders y semántica de temas

- **Secciones del esquema:** `general` (perfil, shell, env, cwd, working dir), `terminal` (scrollback líneas/bytes, truecolor, kitty keyboard auto/on/off, sync output, cursor, campana, política copy/paste), `ui.window` (decorations/titlebar/controls/tab bar/padding/corner radius/opacity/blur/background por SO), `ui.theme` (modo auto/light/dark, nombre, overrides de paleta), `graphics` (toggles kitty/sixel/iterm2, cuotas, política temp-dir), `media` (enabled/backends/audio-off/límites), `plugins` (enabled, deny/prompt default, permisos por plugin), `ipc` (socket, scopes de clientes, MCP), `keymap`, `profiles`.
- **Loaders:** cada loader (`toml`, `kdl`, `yaml`/`json` opcionales) implementa parse/write con posiciones de error; includes/drop-ins (`conf.d/*`) son deterministas y limitados en ciclos/profundidad/tamaño; `corvnox config explain` informa la capa de origen.
- **Temas:** paleta 0-15 + overrides opcionales 16-255; colores especiales fg/bg/cursor/selección/búsqueda/underline/tokens de UI; metadata licencia/fuente/light-dark/base16-base24; fixtures por importador/exportador; el checker de contraste calcula ratios WCAG AA para texto/cursor/selección/UI; los overrides OSC en runtime son de sesión y reseteables (104/105/110-112, SGR 39/49/59).
- **Eventos de reload:** `ConfigReloaded{revision}` y `ConfigError{path,line}`; los consumidores conservan el snapshot viejo ante error; cambios de tema/apariencia del SO disparan full redraw.
