# Configuration system, themes and UI chrome

Configuration is **data, validated and atomically reloaded**. The model is canonical, loaders are pluggable, and TOML is the default user-facing format.

## Files and precedence

1. Built-in defaults (compiled, versioned).
2. System file: `/etc/corvnox/config.toml` (or `%ProgramData%\corvnox\config.toml`).
3. User file: `$XDG_CONFIG_HOME/corvnox/config.toml` (`~/.config/...`; macOS `~/Library/Application Support`; Windows `%APPDATA%`).
4. Profile overlay (`--profile work`, per-host/profile files).
5. CLI flags (`--config`, `--theme`, overrides).
6. Runtime overrides (OSC 4/10/11/12, plugin/session; never persisted unless the user saves them).

OS theme (`light`/`dark`/`auto`) and accessibility settings (reduce motion, reduce transparency, high contrast) participate in resolution. Secrets never belong in config (no passwords/tokens); plugin config is namespaced and schema-checked.

## Formats

- Canonical schema in `corvnox-config` (serde) with validation, line/column errors, unknown-key warnings, migrations in `migrate.rs`, and cycle/depth/size limits for includes and drop-ins. Schema starts with `schema = 1` (or loader-equivalent).
- Default loader: **TOML** (familiar, strict, good diagnostics). Loaders for **KDL**, YAML/JSON and theme imports are selectable; the kernel never depends on the format.
- Trusted dynamic config (Lua/Rhai) is optional (level 1 extension) and evaluated in `corvnox-config`/`corvnox-extensions` with a full-trust warning; it produces the same canonical config model. Without that opt-in, config is data with no arbitrary code execution.
- Parsing/validation runs off the UI thread. Invalid reload keeps the last good config, shows an error notification and logs path/line; reload is debounced, atomic (`Arc<Config>` swap) and free of reload storms.

## Example (TOML)

```toml
opacity = 0.92            # top-level global multiplier, 0.2..=1.0

[ui.window]
background = "acrylic"    # solid | transparent | blur | acrylic | mica | vibrancy
opacity = 0.92            # background layer alpha, 0.0..=1.0
blur = true
transparent_cells = false # SGR has no alpha; default off

[ui.window.transparency]
respect_reduced_transparency = true
fallback = "solid"        # solid | dim | none
# prefer = "mica"         # optional override of background

[ui.rendering]
prefer_font = false       # true prefers font glyphs; sprites are fallback
box_drawing = true        # geometric sprites: U+2500..=257F
block_elements = true     # U+2580..=259F
braille = true            # U+2800..=28FF

[effects]
enabled = true
shaders = ["x-trail"]     # max 16 names; [] = zero cost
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
default_policy = "deny"   # deny | prompt | allow (per capability overrides)
```

Any key that changes OS chrome is resolved against platform capability: `acrylic` on Linux without compositor blur resolves to generic `blur` when available or to the configured `fallback` (`solid`/`dim`), reporting the fallback reason and compositor hint in logs/UI; never fake it.

## Themes

Theme model: palette[0..15] + optional 16..255, default fg/bg/cursor, selection/search, underline/UI tokens, light/dark metadata. Importers: Alacritty TOML, Kitty conf, iTerm2 `.itermcolors`, Windows Terminal JSON, base16/base24 YAML, Xresources, pywal; exporters for the same. Contrast check (WCAG AA) in CI. Apps can request OSC 4/10/11/12 changes for the session; resets return to user theme; app changes are never persisted automatically.

## UI keys (title bar, transparency, layout)

- Implemented `[ui.window]` keys: `background`, `opacity`, `blur`, `transparent_cells`, plus `[ui.window.transparency]` (`respect_reduced_transparency`, `fallback`, optional `prefer`); top-level `opacity` is the `0.2..=1.0` global multiplier.
- `[ui.rendering]` (`prefer_font` default `false`; `box_drawing`, `block_elements`, `braille` default `true`) controls geometric sprites: the three toggles enable sprites for box drawing `U+2500..=257F`, block elements/shades `U+2580..=259F`, and braille `U+2800..=28FF`; `prefer_font = true` prefers the font glyph and keeps sprites as fallback. `[ui.tabs]` (`enabled` default `true` `[[ui.tabs.color_rules]]` (ordered `match_title`/`match_cwd` wildcards with per-tab active/inactive/accent colors; later rules and manual override win), `show_new_button`, `show_close_button`, optional `#rrggbb` `strip_bg`/`active_bg`/`active_fg`/`inactive_bg`/`inactive_fg`/`accent`) and `[effects]` (see [Custom shaders and effects](../30-customization/04-shaders.md)).
- Per-profile overrides; per-OS behavior is resolved by capability in `platform::window_material`, not by duplicate config keys.
- See [Title bar and window](../30-customization/01-titlebar-window.md) and [Transparency and acrylic](../30-customization/02-transparency-acrylic.md).

## Drop-ins and resolution helpers

- Drop-ins: `<config-dir>/conf.d/*.<ext>` load in lexicographic order after the main file and before profile/CLI; relative `include` paths resolve from the including file. `--config PATH` overrides the user file; `--profile NAME` layers profile files; `CORVNOX_CONFIG` is an explicit documented override only when set by the user.
- `corvnox config validate` and `corvnox config explain KEY` print the resolved value and its source (default/system/user/profile/CLI/runtime). Unknown keys warn (or error in strict mode) with path; deprecated keys warn with replacement and migration notes.
- Themes/UI resolution order: compiled defaults -> user/system config -> profile -> OS light/dark/auto and accessibility (reduce motion/transparency/high contrast) -> runtime OSC overrides (session only, resettable). Never persist app overrides automatically; log fallback reasons for unsupported titlebar/transparency modes.

## Invariants and tests

- No hardcoded chrome: title bar, transparency, blur and acrylic are config decisions with OS fallbacks.
- Tests: schema snapshots, precedence matrix, import/export fixtures, invalid config, include cycles, hot-reload races, contrast checks, titlebar/transparency fallback per OS.
