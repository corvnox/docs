# Transparency, blur, Acrylic, Mica and vibrancy

Background translucency is requested by the terminal but **granted by the OS/compositor**. Corvnox detects capability, applies the best available material and falls back cleanly. It never fakes blur with a screenshot of the desktop.

## Config surface

```toml
opacity = 0.92              # top-level global multiplier, 0.2..=1.0 (present pass)

[ui.window]
background = "acrylic"      # solid | transparent | blur | acrylic | mica | vibrancy
opacity = 0.92              # background layer alpha, 0.0..=1.0
blur = true                 # request compositor/OS blur where available
transparent_cells = false   # SGR has no alpha; default false

[ui.window.transparency]
respect_reduced_transparency = true
fallback = "solid"          # solid | dim | none
# prefer = "mica"           # optional background-mode override
```

Precedence: `prefer` (when set) overrides `background` -> without `prefer`, `blur = true` upgrades a non-vendor `background` to `blur` -> reduced transparency replaces the request with `fallback` -> capability check (an unsupported material may still use generic `blur` when requested and supported) -> `fallback`. The resolved material, fallback reason and hint are logged once per change (`window material: requested=... applied=...`).

## Platform reality

### Windows 10/11

- DWM backdrops are implemented in `platform` (`cfg(windows)`): `Mica` maps to `DWMWA_SYSTEMBACKDROP_TYPE = DWMSBT_MAINWINDOW`; `Blur`/`Acrylic` map to `DWMSBT_TRANSIENTWINDOW` and extend the frame into the client area (`DwmExtendFrameIntoClientArea`), via `DwmSetWindowAttribute`.
- DWM has no plain-transparency or vibrancy backdrop: `Transparent`/`Vibrancy` resolve to `solid` with a reason. A null `HWND` or a rejected DWM call resets backdrop/frame and falls back to `solid`; the adapter never panics.
- The backdrop needs correct composition (clear/premultiplied alpha, no opaque full-screen cover) and cooperating chrome; test remote desktop, multi-monitor DPI and high contrast. The Windows description currently reports no reduced-transparency signal.

### macOS

- Native AppKit vibrancy (`NSVisualEffectView`/`NSGlassEffectView`) is **pending**; no Objective-C FFI is called. The adapter reports no vibrancy support and returns opaque `solid` with `fallback=macos-material-backend-pending` and a hint, never a fake material.
- The platform contract is in place for a future backend; reduced transparency and accessibility checks remain false/untested until it lands.

### Linux (Wayland/X11)

- Wayland has no portable per-window blur protocol; real blur is owned by the compositor. Hyprland and KWin are detected as `compositor_blur` and support `blur`/generic blur via their own rules (Corvnox shows the hint and never edits compositor config or injects rules). GNOME/Mutter, Sway and generic Wayland have transparency but **no blur**: the resolver falls back per policy and reports the hint.
- X11 provides transparency; blur needs an optional compositing manager such as picom or compton (hint shown), which Corvnox does not configure.
- Reduced transparency has no portable Linux signal through environment variables: Linux always reports `reduced_transparency = false`.

## Per-pixel alpha and internal glass

- Panes are real per-pixel straight-alpha layers: the background layer is translucent while text, cursor and selection stay opaque. Views composite with source-over (`One / OneMinusSrcAlpha`) into a premultiplied RGBA scene; the swapchain prefers `PreMultiplied` (reliable on Wayland/Linux), then `PostMultiplied`, then `Inherit`; only explicit Pre/Post count as transparent, and an opaque surface forces alpha to `1.0`.
- `ui.window.opacity` clears the background layer; the top-level `opacity` multiplies the final present pass. Both are clamped and forced to `1.0` when the surface is opaque or reduced transparency selects an opaque solid fallback.
- Corvnox's own glass/acrylic is an internal blur of scene content **only under the chrome** (a chrome-coverage pass blurs the sharp scene and composites chrome over it). It does not blur the desktop, never captures a fake desktop screenshot, and runs only when the resolved material or explicit blur requests it.
- SGR has no alpha and truecolor cells are opaque, so `transparent_cells` defaults to false and cell backgrounds stay opaque in the current output path.

## Accessibility, contrast and fallback rules

1. `respect_reduced_transparency = true` by default: when the platform reports reduced transparency, the resolver uses the configured `fallback` (`solid` or `dim` when transparency is supported) and disables internal glass.
2. Never reduce text/cursor contrast below configurable WCAG AA guardrails without explicit user override; offer an opaque panel for the prompt/cursor region or a dim overlay.
3. High-contrast themes force opaque backgrounds; focus borders and selection must not vanish on translucent surfaces.
4. If a requested effect is unsupported or fails at runtime, fall back to `solid`/`dim`, log the reason and hint, and never crash or black-screen.
5. Performance: compositor blur is compositor GPU work and internal glass is bounded; pause heavy effects when occluded; test integrated GPUs, software compositors and remote sessions.
6. Tests: capability detection per OS/compositor, reduced-transparency matrix, fallback/hint reporting, per-pixel alpha and glass composition, contrast checks.
