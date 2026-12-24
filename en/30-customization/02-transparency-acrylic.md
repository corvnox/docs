# Transparency, blur, Acrylic, Mica and vibrancy

Background translucency is requested by the terminal but **granted by the OS/compositor**. Corvnox detects support, applies the best available material, and falls back cleanly. It never fakes blur by rendering a stale screenshot of the desktop.

## Config surface

```toml
[ui.window]
background = "acrylic"   # solid | transparent | blur | acrylic | mica | vibrancy
opacity = 0.92           # 0.0-1.0 for the terminal background layer
blur = true              # request compositor/OS blur when available
transparent_cells = false # allow SGR bg alpha? default off; truecolor has no alpha
```

```toml
[ui.window.transparency]
respect_reduced_transparency = true
fallback = "solid"       # solid | dim | none
[customization.windows]  # optional per-OS material preference
prefer = "mica"          # mica | acrylic | blur | transparent
```

Precedence: explicit per-OS preference -> generic `background` -> OS accessibility (reduced transparency) -> safe `solid`. The resolved mode and fallback reason are visible in settings/logs.

## Platform reality

### Windows 10/11

- **Mica / Mica Alt / Acrylic / Tabbed** are DWM system backdrops on Windows 11 (`DWMWA_SYSTEMBACKDROP_TYPE` via `DwmSetWindowAttribute`), with `DwmExtendFrameIntoClientArea` to extend the frame into the client area. Mica is subtle wallpaper-tinted; Acrylic is blur+saturation; availability depends on build/GPU/theme.
- Windows 10 has Acrylic via composition APIs (not equally guaranteed; check build); fall back to solid/dim.
- DWM backdrop requires correct composition/transparency in the swapchain/render pass (clear alpha, premultiplied alpha, no opaque fullscreen cover); titlebar/custom chrome must cooperate.
- Respect "Transparency effects" accessibility setting; test high contrast, remote desktop, multi-monitor DPI, battery/performance mode.

### macOS

- **Vibrancy/material** via `NSVisualEffectView` (sidebar, under-window, hudWindow, popover, etc.) behind the content view; `allowsVibrancy` and `titlebarAppearsTransparent` for chrome; full-size content view extends under toolbar.
- `NSWorkspace.accessibilityDisplayShouldReduceTransparency` must force an opaque material/fallback. Full screen, Stage Manager, Mission Control, dark/light appearance, increased contrast and GPU/Metal layers need testing.
- Metal layer composition: the terminal surface must be transparent where background alpha applies; text/glyphs remain opaque for readability.

### Linux (Wayland/X11)

- There is **no portable Wayland protocol for window blur**. Blur/acrylic is compositor-specific:
  - KDE Plasma/KWin: blur effect + window rules; KWin blur protocol/effects for Wayland windows.
  - wlroots-based compositors (Sway, Hyprland, niri, river...): compositor blur support varies; Hyprland/niri expose blur settings/rules for windows; wlroots scene blur tiers/protocols evolve.
  - GNOME Shell/Mutter: no general per-window blur protocol (extensions may exist); transparent windows work, blur usually does not.
  - X11 compositors: picom/KWin/compton effects can blur behind ARGB windows (`_NET_WM_WINDOW_OPACITY`, ARGB visual).
- Corvnox requests a transparent surface and exposes config hints; it does **not** edit compositor config or inject rules automatically. Settings UI shows "blur not supported by compositor" with instructions and falls back to transparent/solid.
- X11 ARGB visual vs Wayland alpha buffers differ; rounded corners require compositor support or shader clipping; tearing/blur artifacts at resize/scale must be tested.

## Per-cell vs window transparency

- Window background alpha applies to the terminal **background layer only**; foreground text, cursor, selection and images remain readable.
- SGR has no alpha; truecolor cells are opaque. `transparent_cells` is not standard; if ever supported, define color-space/premultiplication and test with images/video. Default off.
- Background images/video (media plane) composite behind cells; contrast guard and optional dim layer keep text legible.

## Accessibility, contrast and fallback rules

1. Default `respect_reduced_transparency = true`: when the OS requests reduced transparency, use opaque solid/dim and do not blur.
2. Never reduce text/cursor contrast below configurable WCAG AA guardrails without explicit user override; offer "opaque panel" for the prompt/cursor region or a dim overlay.
3. High-contrast themes force opaque backgrounds. Focus borders/selection must not vanish on translucent backgrounds.
4. If a requested effect is unsupported or fails at runtime, fall back to `solid`/`dim` and log why; never crash or black-screen.
5. Performance: blur/acrylic is compositor GPU work; pause heavy shaders/animations when occluded; test on integrated GPUs, software compositors, remote sessions.
6. Tests: capability detection per OS/compositor, reduced-transparency switch live, fallback matrix, screenshots with text/images/cursor over transparent/blurred surfaces, contrast checks.
