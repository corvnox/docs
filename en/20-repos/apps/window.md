# window
**Layer:** Desktop GUI host · **Depends on:** types, render, gpu, session/ipc, config, platform · **Consumed by:** end users (Linux/macOS/Windows).

**Code layout:** [RFMT](../../40-standards/05-code-structure.md).

## Structural tree

```text
window/
├── Cargo.toml
├── Cargo.lock
├── rust-toolchain.toml
├── README.md
├── LICENSE / NOTICE
├── deny.toml
├── .github/workflows/ci.yml
├── crates/window/
│   ├── Cargo.toml                   # winit + render/gpu + session/ipc + config + platform
│   ├── src/
│   │   ├── main.rs
│   │   ├── app/{mod.rs,state/*}     # app state/lifecycle, events, render/effects bridge
│   │   ├── config/{mod.rs,ui.rs,effects.rs,theme.rs,skin/*,reload.rs,clipboard.rs,persist.rs}
│   │   ├── hosts/{mod.rs,linux.rs,macos.rs,windows.rs} # native window chrome/OS APIs
│   │   ├── ui/{mod.rs,tabs.rs,titlebar.rs,settings.rs,menu.rs,overlay.rs,canvas.rs,...}
│   │   ├── gpu/{mod.rs,compositor/*,scene/*,material/*,presenter/*,shaders/*}
│   │   ├── effects/{mod.rs,loader.rs,pipeline/*,prelude.rs,scheduler.rs,vars.rs,runtime/*,builtins/*}
│   │   ├── panes/, input/, clipboard/, session_bridge.rs, fonts_bridge.rs
│   │   └── tests/{startup.rs,decorations.rs,transparency_fallback.rs,hot_reload.rs,ime_smoke.rs}
├── assets/icons/                    # licensed icons only; fonts via system/render
├── packaging/{linux/,macos/,windows/}
├── benches/startup.rs
└── docs/README.md
```

## What belongs where

- Desktop app lifecycle/event loop, panes/tabs/layouts, keyboard/mouse/IME/shortcuts, native/custom/hidden titlebar, transparency/acrylic/vibrancy requests with fallbacks, settings/command palette/dialogs, notifications, session bridge (direct/daemon).
- `gpu/`: offscreen premultiplied RGBA compositor (clears the scene at `ui.window.opacity`, composites straight-alpha views source-over), chrome pass plus internal glass blur under chrome only, `gpu/material` policy mapping `platform::window_material` into `MaterialState`, and a presenter pass that applies top-level `opacity` and the surface alpha mode.
- `effects/`: external `.pipeline`/`.wgsl` loader (folder bundle `<name>/<name>.pipeline` first, legacy flat fallback, built-in `x-trail` embedded in `builtins/x-trail/`), bounded parser/vars/scheduler/runtime; `[effects]` disabled or empty has zero cost and WGSL is validated by wgpu/naga.
- `config/`: `[ui.window]` (`background`, `opacity`, `blur`, `transparent_cells`, `transparency.*`), `[ui.rendering]` (`prefer_font` default false; `box_drawing`, `block_elements`, `braille` default true control geometric sprites), `[ui.tabs]` (`enabled` default true; `show_new_button`, `show_close_button`; optional `strip_bg`/`active_bg`/`active_fg`/`inactive_bg`/`inactive_fg`/`accent` colors; `[[ui.tabs.color_rules]]`), `[effects]`, plus skins/themes with atomic reload; tab strip honors the new-tab and per-tab close toggles.

## Contracts and boundaries

- Only repo with desktop windowing/native chrome pieces; terminal logic stays in kernel/session/render; config parsing in config; OS chrome helpers may use platform crates.
- Window chrome modes and transparency are resolved per OS capability through `platform::window_material` with safe fallback; internal glass blurs scene content under chrome only and never fakes desktop blur; reduced transparency is honored where the platform reports it; never panic or trap the user in an unmovable window; accessibility tree for tabs/controls.
- Startup/latency/render must not block on config/fonts/plugins; hot reload applies live and keeps last good; effects rebuild on config change; no arbitrary plugin native UI.
- No terminal protocol code here; key events go through `corvnox-input` encoder via session.

## Construction manual

- Wire adapters to core; keep `app/` small and move domain logic into crates.
- Event loop uses winit `ApplicationHandler` + wgpu surface; schedule frames on damage/vsync; pause on occlusion/minimize; handle device loss with software fallback; start with lazy fonts/config; validate window geometry against current monitors/DPI with a reset command.
- Chrome modes and material/transparency behavior follow [Title bar and window](../../30-customization/01-titlebar-window.md), [Transparency and acrylic](../../30-customization/02-transparency-acrylic.md) and [Custom shaders and effects](../../30-customization/04-shaders.md); this repo owns the winit/OS implementation, reports resolved material/fallback/hint, and wires tab buttons and effects.
- Input/UI: IME preedit/commit/candidates, dead keys/AltGr, touchpad/mouse/wheel, drag-drop with quoted paths, kitty-aware shortcuts vs app input, copy/paste with paste protection, notifications/bell, settings/command palette/dialogs, accessibility tree for tabs/controls/terminal text.
- Test chrome modes headless (Weston headless/Xvfb) and on real compositors; validate DPI/monitor geometry and keyboard paths for titlebar/tab drag, resize and fullscreen; honor contrast/accessibility settings.
- Packaging: systemd desktop entry/AppImage per distro; macOS bundle/notarization; Windows MSIX/winget later; all assets licensed.
- Measure startup/memory/latency on each platform in release.

## Quality gates

- Decoration/transparency fallback tests, material/glass alpha tests, effect loader/parser/runtime tests, hot reload, IME smoke, startup bench, headless Weston/Xvfb smoke; real macOS/Windows checks before release.
