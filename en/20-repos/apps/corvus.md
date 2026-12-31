# corvus
**Layer:** Desktop GUI app (complementary to `window`) · **Depends on:** session, render, kernel, input, graphics, ssh, fonts, skins, platform, window host kit · **Consumed by:** end users (Linux first).

**Code layout:** [RFMT](../../40-standards/05-code-structure.md).

## Structural tree

```text
corvus/
├── Cargo.toml / Cargo.lock / rust-toolchain.toml / deny.toml
├── README.md / LICENSE / NOTICE
├── packaging/{corvus.desktop,corvus.svg}
├── src/
│   ├── main.rs / lib.rs             # thin CLI and crate wiring
│   ├── cli/                         # --smoke/--config/--state/--open parsing
│   ├── model/                       # tabs, free split tree + drag math, sidebar,
│   │                                # pane specs, tab widget contract, context,
│   │                                # palette catalog, profiles, sanitization
│   ├── config/                      # validated TOML schema, XDG paths, atomic save
│   ├── state/                       # separate persisted state (0600, bounded)
│   ├── theme/                       # Berlin + presets + resolved RGB tokens
│   ├── ssh/                         # profile store, strict argv preview, helper
│   ├── terminal/                    # spawn, PaneRuntime, render, metrics, graphics, export
│   ├── ui/                          # palette, fonts, hit map, paint model, paint
│   ├── app/                         # state, actions, input, modals, persistence,
│   │                                # smoke verification, paint model builder
│   └── host/                        # winit event loop + wgpu presenter wiring
└── tests/                           # paint smoke, PTY, daemon IPC, fake SSH
```

## What belongs where

- App lifecycle, minimalist workspace/terminal-tab/split chrome, theme panel,
  SSH manager modal, command palette and context menus.
- Hierarchy: top workspace tabs -> per-workspace terminal tabs -> free split
  panes; workspaces persist separately from config and survive restart.
- Corvnox terminal panes: direct `SessionBridge` PTY/tab/split runtime using
  `corvnox-session`, `corvnox-kernel`, `corvnox-input`, `corvnox-render` and
  bounded `corvnox-graphics` stores/layers for Kitty, Sixel and iTerm2 images.
- Terminal tab widget contract: snapshot metadata (title/accent/cwd/kind/
  profile/status/attention/progress/pin) plus actions (`select/close/rename/
  pin/move/detach`).
- Separate Corvus config (`$XDG_CONFIG_HOME/corvnox/corvus/config.toml`) and
  state (`$XDG_STATE_HOME/corvnox/corvus/state.toml`).

## UI, themes and interaction

- Hierarchical sidebar: collapsible WORKSPACES tree with chevron, accent dot,
  terminal/pane counts, attention/progress, active row, nested terminal rows
  (kind/profile/cwd/status/pin), empty workspace "+ Nueva terminal" row, quick
  actions, search across workspaces/terminals with auto-expand without losing
  saved collapse, keyboard tree navigation, inline rename (F2/double-click),
  resizable width and persisted collapse state.
- Grouped live theme panel (39 surface/text/border/state tokens): presets
  Berlin/London/Dracula/Solarized Dark, hover/pressed/focus/drop/attention/
  progress/disabled states, divider hover/active colors + visual width/radius,
  solid/gradient backgrounds; WCAG AA contrast tests (text >=4.5:1,
  indicators >=3:1).
- Drag and drop: reorder workspaces/tabs, move terminal tabs across workspaces
  or into split edges keeping the same pane/PTY alive, sidebar folder/SSH/
  profile drops (SSH opens pending, never auto-connects), OS path drops to
  sidebar favorite, workspace tab or quoted-paste confirmation, overlay and Esc
  cancel. Configurable `[shortcuts]` chords with conflict validation, persisted
  logical window size and platform adapter (XDG/AppData/Application Support,
  Ctrl/Cmd primary modifier).

## Contracts and boundaries

- Never implement VT/protocol/PTY logic here; terminals are real Corvnox panes.
- No `unsafe` (`#![forbid(unsafe_code)]`), RFMT <=100-line source files,
  wiring-only `mod.rs`.
- Config/state are untrusted data: bounded size, symlink rejection, strict
  schemas (`deny_unknown_fields`), sanitized titles/labels/cwd, atomic `0600`.
- SSH uses `corvnox-ssh` strict argv (`StrictHostKeyChecking=yes`), never stores
  secrets, requires confirmation before connecting and restored SSH panes stay
  pending (no auto-connect); helper absence falls back/hides the panel.
- Free recursive splits have no fixed grid or 4-pane cap; limits are the
  configurable `max_panes` plus minimum usable pane drag clamps.

## Construction manual

- Reuse `window`'s public GPU presenter, canvas/font kit and `SessionBridge`
  rather than duplicating the engine; keep UI layout/paint inside `corvus`.
- Every feature must be visible and testable; `--smoke` must fail when sidebar,
  tabs, dividers, borders or terminal surfaces are not painted.
- Keep cursor animation options mapped to `corvnox-render` blink styles and
  honour reduced-motion; keep mouse cell mapping on shared metrics.

## Quality gates

- `fmt --check`, `clippy --all-targets -- -D warnings`, `cargo test`,
  `cargo build --release`, `corvus --smoke` (`CORVUS_SMOKE_OK`).
- Unit tests for model/config/state/theme/SSH/contrast/platform; integration
  tests for painted smoke (sidebar/workspace/drop overlay), sidebar tree,
  drag/drop PTY preservation, real PTY input/render, session daemon IPC and
  fake `ssh` (`CORVNOX_SSH_BIN`).
- Security checks: corrupt/hostile/oversized state, symlink rejection, unsafe
  profile names, no secrets in state/logs, confirmations.
