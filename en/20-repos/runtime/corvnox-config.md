# corvnox-config

**Layer:** Configuration and themes · **Depends on:** `corvnox-types` only · **Consumed by:** apps, session, cli; policy values are injected into render/graphics/media/extensions.

**Code layout:** [RFMT](../../40-standards/05-code-structure.md).

## Structural tree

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

## What belongs where

- Canonical config schema (window/titlebar/transparency/UI/terminal/graphics/media/plugins/IPC/keymap/theme), loaders, precedence/merge, validation, migrations, profiles, hot reload.
- Theme model + importers/exporters (Alacritty, Kitty, iTerm2, Windows Terminal, base16/base24, Xresources, pywal), built-in themes, contrast checker.

## Contracts and boundaries

- No kernel/render/app dependencies: produce a validated immutable `Config` snapshot consumed by owners.
- Config is not hardwired to one syntax: TOML default, KDL/YAML/JSON loaders selectable; trusted Lua/Rhai (phase 5) produces the same canonical model via a provider trait.
- Invalid reload keeps last good config; parsing off UI thread; debounce + atomic swap; never execute file content; include cycles/depth/size bounded.
- Theme files are untrusted data: bounded size, no scripts, validate tokens; app runtime OSC overrides are layered and resettable, never persisted automatically.

## Construction manual

- Add a new setting: schema struct + validation + default + docs (EN/ES) + tests; never read env/files ad hoc in other crates.
- Loaders implement one trait; parser/writer are feature-gated; unknown keys warn/error with path.
- Importers map missing tokens from defaults and preserve source/license metadata; fixtures per format and roundtrip tests.
- Hot reload tests include races, invalid file, deleted file, include change, profile switch, OS theme change.
- Keep config docs examples in sync with schema snapshots.

## Quality gates

- Schema snapshot, precedence matrix, import/export fixtures, invalid config/includes/cycles, hot reload atomicity, contrast checks; CLI `theme check/import/export` uses this crate.

## Schema, loaders and theme semantics

- **Schema sections:** `general` (profile, shell, env, cwd, working dir), `terminal` (scrollback lines/bytes, truecolor, kitty keyboard auto/on/off, sync output, cursor, bell, copy/paste policy), `ui.window` (decorations/titlebar/controls/tab bar/padding/corner radius/opacity/blur/background per OS), `ui.theme` (mode auto/light/dark, name, palette overrides), `graphics` (kitty/sixel/iterm2 toggles, quotas, temp-dir policy), `media` (enabled/backends/audio-off/limits), `plugins` (enabled, default deny/prompt, per-plugin permissions), `ipc` (socket, client scopes, MCP), `keymap`, `profiles`.
- **Loaders:** each loader (`toml`, `kdl`, optional `yaml`/`json`) implements parse/write with error positions; includes/drop-ins (`conf.d/*`) are deterministic and cycle/depth/size-limited; `corvnox config explain` reports the source layer.
- **Themes:** palette 0-15 + optional 16-255 overrides; special colors fg/bg/cursor/selection/search/underline/UI tokens; metadata license/source/light-dark/base16-base24; fixtures per importer/exporter; contrast checker computes WCAG AA ratios for text/cursor/selection/UI; runtime OSC overrides are session-scoped and resettable (104/105/110-112, SGR 39/49/59).
- **Reload events:** `ConfigReloaded{revision}` and `ConfigError{path,line}`; consumers keep the old snapshot on error; theme/OS appearance changes trigger a full redraw.
