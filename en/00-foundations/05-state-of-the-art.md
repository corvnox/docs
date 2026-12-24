# State of the art — terminals, protocols and boot consoles (2026-12-23)

Evidence base for Corvnox's choices: the ecosystems a new modular terminal must match or deliberately improve, from upstream release notes/docs and source checks on 2026-12-23. Re-verify versions before pinning.

## Terminal emulators

| Project (snapshot) | Stack | What it proves / lesson for Corvnox |
|---|---|---|
| kitty 0.51.1 (2026-11-23) | C + Python kittens, OpenGL | Protocol leader: Kitty graphics (animation, Unicode placeholders, relative placements), kitty keyboard, OSC 66 text sizing, OSC 5522 clipboard, DnD, remote control, watchers, custom shaders, sessions/docked windows. 0.49 perf work: SIMD UTF-8, batched ASCII, scrollback prefetch, cheap CSI parsing, SIMD image blend, short-run HarfBuzz cache. |
| Ghostty 1.4.0 (2026-10-27) | Zig native GUI + C/Zig `libghostty`/`libghostty-vt` | 100% Kitty graphics spec incl. animation/relative placements; SIMD graphics parse (~16x on 64 MiB); scrollback compression 70-90% typical; Kitty clipboard OSC 5522; `+ssh`; tmux control mode; separate VT library for embedding. Also shows security risk of graphics/tmux/links/paste/shell integration. |
| Alacritty 0.17.0 (2026-04-06) | Rust, OpenGL | Minimal fast emulator: no tabs/splits/images; reusable `alacritty_terminal`; TOML config; kitty keyboard protocol; proves scope discipline and a small core. |
| WezTerm 20240203 stable + nightly | Rust, wgpu | Lua config + Lua plugins, built-in multiplexer local/SSH/TLS, iTerm2 images + `imgcat`, Kitty graphics (partial), Sixel experimental; nightly is active; DECRQCRA disabled by default (screen-scrape protection). |
| Rio 0.5.32 (2026-11-15) | Rust, WebGPU (`sugarloaf`) | WebGPU-native emulator; iTerm2 + Kitty graphics + Sixel; Kitty keyboard; splits, wide color gamut, retro shaders; reusable `librio`/Rio-VT. |
| Contour 0.8.x | C++23, OpenGL | Feature-dense: daemon sessions, command blocks (OSC 133), Sixel + Kitty graphics incl. animation + ReGIS, WASM status-line extensions, typed control API/CLI, MCP server (`contour mcp`), tmux control-mode gateway, YAML config + Settings UI. |
| foot 1.29.0 | C, Wayland-native, software (pixman/fcft) | Tiny, fast Wayland-only terminal; server mode (`foot --server` + `footclient`), Sixel, synchronized updates, styled underlines, IME `text-input-v3`, shell integration. |
| VTE 0.84.3 (GNOME) | C, GTK | Shared engine for GNOME Terminal 3.60.0, GNOME Console 51.0 and Ptyxis; source contains Sixel support (`WITH_SIXEL`), broad OSC coverage; GTK widget embedding model. |
| Windows Terminal 1.25/1.26 (2026-12-22) | C++/C#/XAML, ConPTY | Windows platform baseline: Sixel since 1.22 (rewritten console host), Kitty keyboard protocol since 1.25, JSON profiles/fragments/actions, ConPTY + conhost integration; Sixel/VT security fixes through 1.25/1.26. |
| iTerm2 3.7.10 (Dec 2026) | macOS, Metal/AppKit | macOS UX baseline: OSC 1337 inline images (`imgcat`), Python API, profiles/triggers, tmux integration; OSC 1337 is reused by WezTerm/Rio/xterm.js addons. |
| tmux 3.8a (2026-12-09) | C, client/server | Mux benchmark: floating/modal panes, themes (light/dark + color names), JSON-subset layouts, OSC 133 events, control-mode monitors, auto-hide scrollbars, clear-on-attach. Also a security lesson (control mode, passthrough). |
| zellij 0.46.2 (2026-12-23) | Rust, WASM plugins | Plugin runtime with permissions, layouts/resurrection, web client/desktop app, `zellij pipe`/`events`, RTL Arabic shaping, bracketed-paste sanitization fixes, XTSAVE/XTRESTORE fixes. |
| xterm / st / rxvt-unicode / mlterm | C/C++ | Compatibility oracles: xterm sixel/ReGIS/Tek4014; st minimal patches; urxvt Perl extensions; mlterm multilingual/bidi. |

## Protocol state (what modern users expect)

- **Graphics:** Kitty graphics is feature leader (Ghostty 1.4 full, kitty reference, Rio/Contour/WezTerm partial/full); Sixel is the widest legacy fallback (xterm, VTE, foot, Windows Terminal, Contour, Rio, WezTerm exp); iTerm2 OSC 1337 is de-facto on macOS/WezTerm/Rio/xterm.js. Alacritty has none.
- **Input:** Kitty keyboard protocol (push/pop/set/query; flags 1/2/4/8/16; event types/alternate keys/text) adopted by kitty, Ghostty, WezTerm, Alacritty, Rio, Contour, Windows Terminal 1.25+; xterm modifyOtherKeys is fallback only.
- **Rendering/UX:** synchronized output `?2026`, grapheme clustering `?2027`, styled/colored underlines (`4:x`, `58`), truecolor, OSC 8 links, OSC 7 cwd, OSC 133 shell marks, OSC 9;4 progress, OSC 52 clipboard (policy), OSC 5522 typed clipboard (kitty/Ghostty 1.4), hyperlinks, notifications, shell integration.
- **Sessions/mux:** built-in mux/session servers are common (WezTerm mux, kitty sessions, Contour daemon, Zellij, tmux control mode); nested protocol limits (graphics/clipboard/keyboard through tmux/zellij/SSH) remain a real compatibility burden.

## Boot, console and installer state

- Kernel VT + fbcon + agetty remains the universal fallback; serial console (`console=ttyS0,115200` + serial getty) is the headless path. Boot chain: GRUB/systemd-boot/Limine/rEFInd/syslinux -> kernel -> initramfs (mkinitcpio/dracut/booster) -> switch_root -> systemd-vconsole-setup -> getty -> login/installer.
- Userspace KMS consoles (kmscon using libtsm/libdrm/libseat/libxkbcommon/unifont/FreeType) exist but are niche; fbterm is legacy/unmaintained. A modern modular console host is a differentiator.
- Installer TUI stacks: archinstall 4.5 = Python >=3.14 + Textual >=8.2.8 (JSON config/creds, library); Subiquity = Python 3.14 + urwid; Debian d-i = debconf + dialog/whiptail/newt; openSUSE YaST = Ruby + libyui (ncurses/Qt); Anaconda = Python (GTK/Qt, simpleline TUI, Web UI direction); Calamares 3.4.x = C++/Qt6 (Codeberg); Void = shell + dialog; Alpine = BusyBox ash; FreeBSD bsdinstall = bsddialog; OpenBSD = prompts; NetBSD sysinst = curses; X Linux = Bash + `xauto=1`/cidata.
- Constraints: 80x25/serial, no compositor/GPU/fontconfig daemon/DBus/network, limited live RAM (archiso COW 256 MiB default), LUKS/resume/fsck prompts, keyboard layout before GUI, recovery/emergency shell.

## Adopted by Corvnox

1. Minimal pure kernel (types/vt/kernel) + replaceable adapters; headless tests first.
2. xterm-256color baseline, then Kitty keyboard/graphics, Sixel, iTerm2 images; explicit capability detection and fallback ladders.
3. Capability-based extensions (declarative -> trusted scripting -> WASM -> out-of-process), no native third-party ABI.
4. Pluggable media plane instead of ad-hoc frame pushing; protocol fallbacks when local surface is unavailable.
5. Config-driven chrome (titlebar native/hidden/tabs/custom, transparency/acrylic/Mica/vibrancy per OS) with accessibility fallbacks.
6. Bare-console host sharing core/software renderer for installers/recovery/serial; QEMU-validated.
7. Secure defaults, quotas, fuzzing and measured performance gates (latency/throughput/memory/startup).

## Deliberately not copied

No OS kernel, no tmux feature clone, no full video player/DRM/streaming, no native plugin ABI/marketplace before signing and capability review, no unverified protocol claims, no "GPU = low latency" assumptions without measurement.
