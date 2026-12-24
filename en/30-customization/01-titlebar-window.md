# Title bar and window decoration

The window chrome is a **config decision with OS fallbacks**, not a hardcoded frame. Users can keep native decorations, hide the title bar, use the tab strip as title bar, or draw fully custom controls.

## Config surface

```toml
[ui.window]
decorations = "none"     # native | client | none
titlebar = "tabs"        # native | hidden | tabs | custom
controls = "overlay"     # native | overlay | none  (close/max/min placement)
tab_bar = "top"          # top | bottom | left | right | hidden
drag_region = "tabs"     # tabs | titlebar | empty-area | none
double_click = "maximize" # maximize | minimize | none
corner_radius = 10       # where supported; 0 = square
padding = 8
```

Per-OS overrides inherit from `[ui.window]`:

```toml
[ui.window.linux]
decorations = "client"   # Wayland/X11 compositor dependent
[ui.window.macos]
titlebar = "hidden"
[ui.window.windows]
titlebar = "tabs"
```

## Modes

- **`native`:** OS/server-side decorations (SSD): GTK/Wayland `xdg-decoration`, KWin/Mutter/Sway, Cocoa title bar, Win32 non-client area. Safest for accessibility, snapping, drag, system menus.
- **`client`:** client-side decorations (CSD): the app draws its own bar/controls. Wayland fallback when the compositor does not decorate; requires hit-test regions for drag/resize, keyboard move/resize, window menu, snap layouts (Windows), traffic-light placement (macOS).
- **`none` + `titlebar = "hidden"`:** borderless full-bleed terminal. Must still provide: drag region, resize handles/edges, keyboard shortcuts for move/resize/minimize/maximize/close, accessible window menu, and a way to show controls on hover/focus. Never trap the user in an unmovable window.
- **`titlebar = "tabs"`:** tab strip occupies the titlebar area; active tab title acts as window title; empty area drags window; controls overlay or sit at the end; double click = maximize (configurable).
- **`custom`:** drawn tab/label/controls with theme tokens; more layout freedom, higher platform testing burden.

## Platform notes

- **Linux/Wayland:** `xdg-decoration` negotiation; whether SSD is drawn varies by compositor. CSD requires `xdg-shell` + proper `wl_pointer` hit-test and `xdg_toplevel.move`/`resize` requests. Fractional scale and rounded corners (`wp_viewporter`/compositor) need per-compositor testing (KDE, GNOME, Sway/wlroots, Hyprland, niri). Global menu/IME/candidate window placement must still work.
- **Linux/X11:** `_MOTIF_WM_HINTS`/GTK CSD/EWMH hints for undecorated windows, `_NET_WM_MOVERESIZE` for drag/resize; compositors may add shadows/borders. XWayland behaves as X11.
- **macOS:** `NSWindow` titlebar transparency/full-size content view, hidden titlebar with traffic lights (`titlebarAppearsTransparent`), `titleVisibility = .hidden`, safe-area/toolbar constraints, native full screen, Stage Manager, `NSTitlebarAccessoryViewController` for tabs; traffic lights must remain reachable (top-left) or provide keyboard alternatives.
- **Windows 10/11:** `WM_NCCALCSIZE`/custom frame, `DwmExtendFrameIntoClientArea`, Snap Layouts support, `WM_NCHITTEST` hit-testing, DPI changes, system menu on Alt+Space, high-contrast borders, rounded corners (Win11 DWM). Hidden titlebar must preserve Snap Layouts and a11y (`IAccessible`/UIA window pattern).

## Accessibility and safety rules

1. Every hidden/custom chrome mode must be reachable keyboard-only (move, resize, maximize, close, tabs, windows).
2. Respect OS settings: reduced transparency, high contrast, always show scrollbars, screen-reader discovery of window controls; expose titlebar/tabs in the accessibility tree.
3. Saved window geometry validates against current monitors/DPI; unplugged display or scale change never leaves the window off-screen; reset command exists.
4. Compositor/OS unsupported features fall back to native decorations and report it; never fail to launch because a decoration mode is unavailable.
5. Tests: Linux Wayland (headless Weston/wlroots + real compositors), X11 (Xvfb), macOS, Windows; resize/drag/maximize/restore/fullscreen/DPI; default mode is `native` for first runs.
