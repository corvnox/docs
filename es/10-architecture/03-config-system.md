# Sistema de configuración, temas y chrome de UI

La configuración es **dato validado y recargado atómicamente**. El modelo es canónico, los loaders son enchufables y TOML es el formato por defecto para el usuario.

## Archivos y precedencia

1. Defaults compilados y versionados.
2. Archivo de sistema: `/etc/corvnox/config.toml` (o `%ProgramData%\corvnox\config.toml`).
3. Archivo de usuario: `$XDG_CONFIG_HOME/corvnox/config.toml` (`~/.config/...`; macOS `~/Library/Application Support`; Windows `%APPDATA%`).
4. Overlay de perfil (`--profile work`, archivos por host/perfil).
5. Flags CLI (`--config`, `--theme`, overrides).
6. Overrides en runtime (OSC 4/10/11/12, plugin/sesión; nunca se persisten salvo que el usuario los guarde).

El tema del SO (`light`/`dark`/`auto`) y accesibilidad (reducir movimiento, reducir transparencia, alto contraste) participan de la resolución. Los secretos no van en config (sin contraseñas/tokens); la config de plugins es namespaced y validada por esquema.

## Formatos

- Esquema canónico en `corvnox-config` (serde) con validación, errores con línea/columna, warnings de claves desconocidas, migraciones en `migrate.rs` y límites de ciclos/profundidad/tamaño para includes y drop-ins. El esquema empieza con `schema = 1` (o equivalente del loader).
- Loader por defecto: **TOML** (familiar, estricto, buenos diagnósticos). Loaders para **KDL**, YAML/JSON e importación de temas son seleccionables; el kernel no depende del formato.
- Config dinámica confiable (Lua/Rhai) es opcional (extensión nivel 1) y se evalúa en `corvnox-config`/`corvnox-extensions` con aviso de confianza total; produce el mismo modelo canónico. Sin ese opt-in, la config es dato sin ejecución de código arbitrario.
- El parseo/validación corre fuera del hilo de UI. Una recarga inválida conserva la última config buena, muestra notificación de error y registra ruta/línea; la recarga es debounced, atómica (swap de `Arc<Config>`) y sin tormentas de reload.

## Ejemplo (TOML)

```toml
[ui.window]
decorations = "none"      # native | client | none
titlebar = "tabs"         # native | hidden | tabs | custom
background = "acrylic"    # solid | transparent | blur | acrylic | mica | vibrancy
opacity = 0.92
blur = true
controls = "overlay"      # native | overlay | none

[ui.window.transparency]
respect_reduced_transparency = true
fallback = "solid"        # solid | dim | none

[terminal]
scrollback_lines = 100000
truecolor = true
kitty_keyboard = "auto"   # auto | on | off
sync_output = true

[graphics]
kitty = true
sixel = true
iterm2 = true
max_image_mib = 64
max_image_dim = 8192

[theme]
mode = "auto"             # auto | light | dark
name = "corvnox-dark"

[plugins]
enabled = true
default_policy = "deny"   # deny | prompt | allow (overrides por capacidad)
```

Cualquier clave que cambie chrome del SO se resuelve contra la capacidad de la plataforma: `acrylic` en Linux sin blur del compositor cae silenciosamente a `transparent`/`solid` y reporta el fallback en logs/UI; nunca simularlo.

## Temas

Modelo de tema: palette[0..15] + opcional 16..255, fg/bg/cursor por defecto, selección/búsqueda, tokens de underline/UI, metadata light/dark. Importadores: Alacritty TOML, Kitty conf, iTerm2 `.itermcolors`, Windows Terminal JSON, base16/base24 YAML, Xresources, pywal; exportadores para los mismos. Chequeo de contraste (WCAG AA) en CI. Las apps pueden pedir cambios OSC 4/10/11/12 para la sesión; los resets vuelven al tema del usuario; los cambios de apps no se persisten automáticamente.

## Claves de UI (barra de título, transparencia, layout)

- `decorations`, `titlebar`, `controls`, `tab_bar`, `padding`, `opacity`, `background`, `blur`, `corner_radius` (donde se soporte), `font`, `cursor`, `animations` (se respeta `prefers-reduced-motion`).
- Overrides por perfil; overrides por SO (`[ui.window.windows]`, `[ui.window.macos]`, `[ui.window.linux]`), con herencia definida y testeada.
- Ver `30-customization/01-titlebar-window.md` y `02-transparency-acrylic.md`.

## Drop-ins y helpers de resolución

- Drop-ins: `<config-dir>/conf.d/*.<ext>` cargan en orden lexicográfico después del archivo principal y antes de perfil/CLI; los `include` relativos se resuelven desde el archivo que incluye. `--config PATH` reemplaza el archivo de usuario; `--profile NAME` superpone archivos de perfil; `CORVNOX_CONFIG` es override explícito documentado solo cuando el usuario lo setea.
- `corvnox config validate` y `corvnox config explain KEY` imprimen el valor resuelto y su origen (default/sistema/usuario/perfil/CLI/runtime). Claves desconocidas warning (o error en modo estricto) con ruta; claves deprecadas warning con reemplazo y notas de migración.
- Orden de resolución para temas/UI: defaults compilados -> config usuario/sistema -> perfil -> light/dark/auto del SO y accesibilidad (reducir movimiento/transparencia/alto contraste) -> overrides OSC en runtime (solo sesión, reseteables). Nunca persistir overrides de apps automáticamente; registrar motivos de fallback para titlebar/transparencia no soportados.

## Invariantes y tests

- Sin chrome hardcodeado: barra de título, transparencia, blur y acrílico son decisiones de config con fallbacks por SO.
- Tests: snapshots de esquema, matriz de precedencia, fixtures de import/export, config inválida, ciclos de include, carreras de hot reload, contraste, fallback de titlebar/transparencia por SO.
