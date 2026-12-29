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
opacity = 0.92            # multiplicador global top-level, 0.2..=1.0

[ui.window]
background = "acrylic"    # solid | transparent | blur | acrylic | mica | vibrancy
opacity = 0.92            # alpha de la capa de fondo, 0.0..=1.0
blur = true
transparent_cells = false # SGR no tiene alpha; default off

[ui.window.transparency]
respect_reduced_transparency = true
fallback = "solid"        # solid | dim | none
# prefer = "mica"         # override opcional de background

[ui.rendering]
prefer_font = false       # true prefiere glifos de fuente; sprites como fallback
box_drawing = true        # sprites geométricos: U+2500..=257F
block_elements = true     # U+2580..=259F
braille = true            # U+2800..=28FF

[effects]
enabled = true
shaders = ["x-trail"]     # máx 16 nombres; [] = coste cero
animation_step_ms = 8     # 1..=1000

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

Cualquier clave que cambie chrome del SO se resuelve contra la capacidad de la plataforma: `acrylic` en Linux sin blur del compositor resuelve a `blur` genérico cuando existe o al `fallback` configurado (`solid`/`dim`), reportando motivo y hint del compositor en logs/UI; nunca simularlo.

## Temas

Modelo de tema: palette[0..15] + opcional 16..255, fg/bg/cursor por defecto, selección/búsqueda, tokens de underline/UI, metadata light/dark. Importadores: Alacritty TOML, Kitty conf, iTerm2 `.itermcolors`, Windows Terminal JSON, base16/base24 YAML, Xresources, pywal; exportadores para los mismos. Chequeo de contraste (WCAG AA) en CI. Las apps pueden pedir cambios OSC 4/10/11/12 para la sesión; los resets vuelven al tema del usuario; los cambios de apps no se persisten automáticamente.

## Claves de UI (barra de título, transparencia, layout)

- Claves implementadas de `[ui.window]`: `background`, `opacity`, `blur`, `transparent_cells`, más `[ui.window.transparency]` (`respect_reduced_transparency`, `fallback`, `prefer` opcional); `opacity` top-level es el multiplicador global `0.2..=1.0`.
- `[ui.rendering]` (`prefer_font` default `false`; `box_drawing`, `block_elements`, `braille` default `true`) controla sprites geométricos: los tres toggles activan sprites para box drawing `U+2500..=257F`, block elements/sombras `U+2580..=259F` y braille `U+2800..=28FF`; `prefer_font = true` prefiere el glifo de la fuente y deja los sprites como fallback. `[ui.tabs]` (`enabled` default `true` `[[ui.tabs.color_rules]]` (reglas ordenadas con wildcards `match_title`/`match_cwd` y colores por pestaña activa/inactiva/accent; ganan reglas posteriores y override manual), `show_new_button`, `show_close_button`, `#rrggbb` opcionales `strip_bg`/`active_bg`/`active_fg`/`inactive_bg`/`inactive_fg`/`accent`) y `[effects]` (ver [Shaders y efectos personalizados](../30-customization/04-shaders.md)).
- Overrides por perfil; el comportamiento por SO se resuelve por capacidad en `platform::window_material`, no con claves de config duplicadas.
- Ver [Barra de título y ventana](../30-customization/01-titlebar-window.md) y [Transparencia y acrílico](../30-customization/02-transparency-acrylic.md).

## Drop-ins y helpers de resolución

- Drop-ins: `<config-dir>/conf.d/*.<ext>` cargan en orden lexicográfico después del archivo principal y antes de perfil/CLI; los `include` relativos se resuelven desde el archivo que incluye. `--config PATH` reemplaza el archivo de usuario; `--profile NAME` superpone archivos de perfil; `CORVNOX_CONFIG` es override explícito documentado solo cuando el usuario lo setea.
- `corvnox config validate` y `corvnox config explain KEY` imprimen el valor resuelto y su origen (default/sistema/usuario/perfil/CLI/runtime). Claves desconocidas warning (o error en modo estricto) con ruta; claves deprecadas warning con reemplazo y notas de migración.
- Orden de resolución para temas/UI: defaults compilados -> config usuario/sistema -> perfil -> light/dark/auto del SO y accesibilidad (reducir movimiento/transparencia/alto contraste) -> overrides OSC en runtime (solo sesión, reseteables). Nunca persistir overrides de apps automáticamente; registrar motivos de fallback para titlebar/transparencia no soportados.

## Invariantes y tests

- Sin chrome hardcodeado: barra de título, transparencia, blur y acrílico son decisiones de config con fallbacks por SO.
- Tests: snapshots de esquema, matriz de precedencia, fixtures de import/export, config inválida, ciclos de include, carreras de hot reload, contraste, fallback de titlebar/transparencia por SO.
