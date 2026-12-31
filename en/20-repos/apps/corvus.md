# corvus
**Layer:** Desktop GUI app (complementary to `window`) · **Depends on:** session, render, kernel, input, graphics, ssh, fonts, skins, platform, window host kit · **Consumed by:** end users (Linux first; Windows/macOS host parity).

**Code layout:** [RFMT](../../40-standards/05-code-structure.md).
## Structural tree
```text
corvus/
├── Cargo.toml / Cargo.lock / rust-toolchain.toml / deny.toml
├── README.md / LICENSE / NOTICE / packaging/{corvus.desktop,corvus.svg}
├── src/
│   ├── main.rs / lib.rs / cli/     # thin CLI and crate wiring
│   ├── model/ config/ state/       # hierarchy, validated TOML, 0600 state + layouts
│   ├── theme/ ssh/ i18n/           # presets/tokens/contrast/TOML; strict SSH; EN/ES
│   ├── terminal/                   # spawn, PaneRuntime, render, metrics, graphics
│   ├── ui/                         # palette, fonts, icons, motion, a11y, layout, hit, paint
│   ├── app/                        # actions, input, drag/drop, layouts, modals, smoke
│   ├── platform/                   # OS paths, modifiers, material/capability matrix
│   └── host/                       # winit + wgpu host adapter
└── tests/                          # smoke, sidebar, drag/drop, overflow, a11y, keyboard,
                                    # layouts/paste, theme panel, PTY, daemon, fake SSH
```
## What belongs where
- App lifecycle, minimalist chrome (workspace bar, per-workspace terminal tab
  strip, free split panes), sidebar tree, theme panel, SSH manager, palette,
  context menus and stacked toasts.
- Hierarchy: workspace tabs -> terminal tabs -> free split panes; workspaces,
  collapse, sidebar width, window size and saved layouts persist in separate
  state; SSH panes restore pending and never auto-connect.
- Config/state: `$XDG_CONFIG_HOME/corvnox/corvus/config.toml`,
  `$XDG_STATE_HOME/corvnox/corvus/state.toml` (AppData/Application Support on
  other hosts); bounded, strict `deny_unknown_fields`, atomic `0600`.
- Real Corvnox panes reuse `corvnox-session`, `corvnox-kernel`, `corvnox-input`,
  `corvnox-render` and bounded `corvnox-graphics` (Kitty/Sixel/iTerm2 images).
- i18n: all visible UI text comes from EN/ES catalog keys; `language = "en"`
  default (`"es"`, explicit `"auto"`), missing keys fall back to EN and new
  languages add catalog files without UI refactors.
- Platform boundary: `platform/` owns XDG/AppData/Application Support paths,
  Ctrl/Cmd mapping, reduced transparency, solid fallback and Linux/Windows/macOS
  material/capability matrix (Mica/Acrylic, vibrancy, DPI, fonts, safe areas).
## UI, themes and interaction
- Typography/icons: title/body/small scale, medium/strong weights on active tabs/
  workspaces/rows, tabular counters, own vector icon set (no emoji/improvised
  shapes); hover/pressed/selected/focused/disabled/attention, targets >=24x24.
- Sidebar: tree guides, 120 ms chevron animation (instant reduced motion), active
  surface+accent+weight, compact header actions, thin scrollbar with wheel
  scrolling, `ui.density` (comfortable/compact), search auto-expand, inline
  rename, persisted workspace accents.
- Bars: workspace bar and terminal strip support horizontal overflow with wheel/
  trackpad scroll, edge fades and active visibility; terminal strip shows icons,
  weighted titles, attention/pin/progress/pane-count badges and close; status
  bar shows active workspace/tab, cwd, panes/zoom, preset, SSH helper, truncation.
- Motion: 120-160 ms ease-out transform/opacity only (hover, chevron, overlays,
  drag ghost, toasts), no loops or first-paint animation; reduced motion honored.
- Drag & drop: workspace/tab reorder, cross-workspace/split moves keeping PTY,
  sidebar folder/SSH/profile drops, OS paths with quoted-paste confirmation,
  insertion lines, drop zones, ghost, Esc cancel; `[shortcuts]` validated chords.
- Clipboard: `Ctrl+Shift+V` (configurable) pastes bounded clipboard text only
  after explicit confirmation; DnD paths and SSH also confirm.
- Theme panel 2.0: live preview mockup, inline WCAG contrast, preset swatches
  (Berlin/London/Dracula/Solarized Dark/Nord/Paper), collapsible token groups,
  numeric opacity/radius/divider controls, bounded TOML import/export (16 KiB),
  save/revert/reset and `theme.high_contrast` opaque fallback.
- Overlays: consistent modals with focus trap/restore and internal scroll,
  scrollable palette/context/SSH/theme lists, localized menus, stacked toasts
  with icon/fade; pane placeholders for pending/exited/detached states.
- Accessibility: semantic tree (Tree/TreeItem expanded/selected, TabList/Tab/
  TabPanel, Terminal, Dialog, Menu, buttons, status) with localized accessible
  names; full keyboard traversal and focus snapshot restore.
- Saved layouts: named per-workspace snapshots (tabs, split trees, ratios, pane
  specs) with save/restore/delete, validation and state persistence; restored
  SSH panes stay pending.
## Contracts and limits
- Never implement VT/protocol/PTY logic here; terminals are real Corvnox panes.
- No `unsafe` (`#![forbid(unsafe_code)]`), RFMT <=100-line files, wiring-only
  `mod.rs`; OS adapters stay under `platform/`/`host/`.
- Config/state/themes/layouts are untrusted: bounded sizes, symlink rejection,
  strict schemas, sanitized text, atomic `0600`, no secrets/clipboard in state;
  theme import capped and validated before preview.
- SSH uses strict argv (`StrictHostKeyChecking=yes`), stores no secrets,
  confirms connects and hides/falls back without a helper.
- UI/model/tokens/paint/layout/hit/drag stay platform-free; hosts adapt only
  windowing, input, DnD, clipboard, materials, decorations, fonts and paths.
- Native CSD materials are host-side with opaque solid fallback; Linux defaults
  to native decorations and honors reduced motion/transparency.
## Construction manual and gates
- Reuse `window`'s GPU presenter, canvas/font kit and `SessionBridge`; keep UI
  layout/paint in `corvus` using `Palette` tokens only.
- Every feature must be visible and reachable by shortcut/palette/context/click;
  `--smoke` fails if bars, sidebar, dividers, borders, surfaces or drop overlay
  are not painted.
- Keep cursor options mapped to `corvnox-render` blink styles and reduced motion;
  honor DPI/scale changes and shared cell metrics.
- Gates: `cargo fmt --all -- --check`, `cargo clippy --all-targets -- -D warnings`,
  `cargo test`, `cargo build --release`,
  `WAYLAND_DISPLAY=wayland-1 ./target/release/corvus --smoke` (`CORVUS_SMOKE_OK`),
  `python3 docs/scripts/check-docs.py`.
- Tests: model/config/state/theme contrast/exchange/i18n parity/SSH/platform
  material matrix; painted smoke, sidebar tree, drag/drop PTY, overflow/scroll,
  a11y roles/targets, keyboard-only flow, theme import/export, saved layouts,
  clipboard paste, real PTY, daemon IPC, fake `ssh` (`CORVNOX_SSH_BIN`).
