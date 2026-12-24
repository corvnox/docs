# corvnox-app-window

**Layer:** Desktop GUI host · **Depends on:** types, render, render-gpu, session/ipc, config, platform · **Consumed by:** end users (Linux/macOS/Windows).

**Code layout:** [RFMT](../../40-standards/05-code-structure.md).

## Structural tree

```text
corvnox-app-window/
├── Cargo.toml
├── Cargo.lock
├── rust-toolchain.toml
├── README.md
├── LICENSE / NOTICE
├── deny.toml
├── .github/workflows/ci.yml
├── crates/corvnox-app-window/
│   ├── Cargo.toml                   # winit + render/render-gpu + session/ipc + config + platform
│   ├── src/
│   │   ├── main.rs
│   │   ├── app/{mod.rs,state.rs,lifecycle.rs} # app state/lifecycle; wires adapters to core
│   │   ├── event_loop.rs            # winit ApplicationHandler; frame scheduling
│   │   ├── hosts/{mod.rs,linux.rs,macos.rs,windows.rs} # native window chrome/OS APIs
│   │   ├── chrome/{mod.rs,native.rs,client.rs,titlebar.rs,tabs.rs,controls.rs,drag.rs,wayland.rs,x11.rs,macos.rs,windows.rs}
│   │   ├── panes/{mod.rs,layout.rs,splits.rs,zoom.rs,focus.rs}
│   │   ├── input/{mod.rs,shortcuts.rs,actions.rs,ime.rs,keymap.rs}
│   │   ├── ui/{mod.rs,settings.rs,command_palette.rs,dialogs.rs,notifications.rs,accessibility.rs}
│   │   ├── session_bridge.rs        # direct SessionHost or daemon IPC client
│   │   ├── theme_bridge.rs
│   │   └── transparency.rs          # OS capability detection + fallback resolution
│   └── tests/{startup.rs,decorations.rs,transparency_fallback.rs,hot_reload.rs,ime_smoke.rs}
├── assets/icons/                    # licensed icons only; fonts via system/render
├── packaging/{linux/,macos/,windows/}
├── benches/startup.rs
└── docs/README.md
```

## What belongs where

- Desktop app lifecycle/event loop, panes/tabs/layouts, keyboard/mouse/IME/shortcuts, native/custom/hidden titlebar, transparency/acrylic/vibrancy requests with fallbacks, settings/command palette/dialogs, notifications, session bridge (direct/daemon).

## Contracts and boundaries

- Only repo with desktop windowing/native chrome pieces; terminal logic stays in kernel/session/render; config parsing in config; OS chrome helpers may use platform crates.
- Window chrome modes and transparency are resolved per OS capability with safe native fallback; never trap user in unmovable window; accessibility tree for tabs/controls.
- Startup/latency/render must not block on config/fonts/plugins; hot reload applies live and keeps last good; no arbitrary plugin native UI.
- No terminal protocol code here; key events go through `corvnox-input` encoder via session.

## Construction manual

- Wire adapters to core; keep `app/` small and move domain logic into crates.
- Event loop uses winit `ApplicationHandler` + wgpu surface; schedule frames on damage/vsync; pause on occlusion/minimize; handle device loss with software fallback; start with lazy fonts/config; validate window geometry against current monitors/DPI with a reset command.
- Chrome modes and material/transparency behavior follow [Title bar and window](../../30-customization/01-titlebar-window.md) and [Transparency and acrylic](../../30-customization/02-transparency-acrylic.md); this repo owns the winit/OS implementation and reports unsupported material with fallback.
- Input/UI: IME preedit/commit/candidates, dead keys/AltGr, touchpad/mouse/wheel, drag-drop with quoted paths, kitty-aware shortcuts vs app input, copy/paste with paste protection, notifications/bell, settings/command palette/dialogs, accessibility tree for tabs/controls/terminal text.
- Test chrome modes headless (Weston headless/Xvfb) and on real compositors; validate DPI/monitor geometry and keyboard paths for titlebar/tab drag, resize and fullscreen; honor contrast/accessibility settings.
- Packaging: systemd desktop entry/AppImage per distro; macOS bundle/notarization; Windows MSIX/winget later; all assets licensed.
- Measure startup/memory/latency on each platform in release.

## Quality gates

- Decoration/transparency fallback tests, hot reload, IME smoke, startup bench, headless Weston/Xvfb smoke; real macOS/Windows checks before release.
