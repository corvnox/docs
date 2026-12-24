# Themes, colors and UI customization

Customization is not limited to ANSI colors. Corvnox exposes a canonical theme model and theme-driven chrome tokens; every UI surface (terminal cells, tabs, titlebar, status, menus, dialogs, plugin widgets) consumes the same tokens.

## Theme model

- `palette[0..15]` (normal/bright), optional overrides `[16..255]`; default fg/bg, cursor fg/bg, selection fg/bg, search hit, prompt/shell gutters.
- UI tokens: tab bar (active/inactive/attention/badge), window chrome, borders/splits, scrollbar, menu/input, link hover, notification/progress, focus ring.
- Metadata: name, author, source URL, license, light/dark mode, base16/base24 mapping; contrast metadata.
- Resolution order lives in [Config system](../10-architecture/03-config-system.md); runtime OSC overrides are session-only and resettable via OSC 104/110-112/39/49, never persisted automatically.

## Import and export

| Format | Import | Export |
|---|---|---|
| Corvnox TOML | yes | yes |
| Alacritty TOML (`[colors]`) | yes | yes |
| Kitty `.conf` (`foreground`/`background`/`color0..`) | yes | yes |
| iTerm2 `.itermcolors` (plist) | yes | yes |
| Windows Terminal JSON scheme | yes | yes |
| base16 / base24 YAML | yes | yes |
| Xresources (`*foreground`, etc.) | yes | yes |
| pywal JSON | yes | yes |

Importers validate sizes/types, map missing tokens from defaults, preserve source/license metadata, and never execute file content. Exported themes include a stable name/version and optional contrast report.

## UI customization surfaces

- **Chrome:** title bar/tab bar modes, padding, corner radius, opacity/acrylic (subject to OS support), font/cell spacing, cursor shape/blink, animations (honor reduced motion).
- **Cell rendering:** bold-as-bright policy, italic/underline styles, underline color, ligatures on/off (must not break cell mapping), emoji/fallback font families, built-in box/block glyphs, transparency/background images.
- **Shaders:** optional declarative shader presets validated by host (no file/network access; limited uniforms/time; compile errors disable effect) for background/cursor/bell effects. Custom shaders are user-provided code: warn, validate API subset, isolate failure; do not run arbitrary system shaders without limits.
- **Plugins:** status items, docks/sidebars, popovers, palette entries, keybindings, settings panels via host API (`10-architecture/04-plugin-model.md`), rendered with theme tokens and provenance labels.
- **Workflows/command palette:** declarative YAML/TOML workflows, parameter prompts, keybindings, per-profile overrides.

## Accessibility and quality rules

1. Default themes meet WCAG AA for text, cursor, selection and UI controls; `corvnox-config`/CLI ships a contrast checker and CI renders a color test card.
2. High contrast, reduced motion, reduced transparency and color-blind-safe variants are first-class; no state conveyed by color alone.
3. Fonts/themes/icons require license/provenance in `NOTICE`; do not bundle unlicensed assets; user theme directories are untrusted data (bounded size/depth, no code execution).
4. Light/dark/auto transitions trigger a full redraw and recolor existing cells (cells store unresolved `ColorSpec`, not only RGB).
5. Theme system lives in `corvnox-config` (model, import/export, validation); `corvnox-render` resolves tokens; apps never parse theme files directly.
6. Hot reload is atomic; invalid theme files keep the last good theme and show an error with path/line.
7. Tests: import/export fixtures for every format, roundtrip, contrast checks, missing/extra tokens, malformed files, runtime OSC override/reset, screenshot of UI/test-card in light/dark/high-contrast.
