# Protocol scope and compatibility contract

Corvnox targets a precise, testable protocol surface in priority tiers. Anything not listed is either unsupported (ignored safely) or an explicit open question; never claim support without tests and fixtures.

## Priority tiers

| Tier | Surface | Required for |
|---|---|---|
| P0 | UTF-8, C0/ESC/CSI, SGR 16/256/truecolor (colon+semicolon), cursor/margins/erase/scroll/tabs, `DECSC/DECRC`/`DECSCUSR`, alt screen 47/1047/1048/1049, `RIS`/`DECSTR`, `DECRQM`, `DA1/DA2`, `DSR/CPR`, `XTVERSION`, `XTGETTCAP`, `DECRQSS`, OSC 0/1/2/4/7/8/9/9;4/10/11/12/52/133 resets, bracketed paste `?2004`, focus `?1004`, mouse 1000/1002/1003/1006, sync `?2026`, grapheme `?2027`, `XTSAVE/XTRESTORE` | Kernel/CLI/desktop MVP |
| P1 | Kitty keyboard (flags 1/2/4/8/16, push/pop/set/query, bounded stack), modifyOtherKeys fallback, IME commit, OSC 5522 typed clipboard policy, OSC 1337 images/overlay policy, Sixel, Kitty graphics (transmit/place/delete/query/chunking/zlib/placeholders/animation/compose/relative placements), OSC 133 command blocks/prompt navigation | Graphics + modern input releases |
| P2 | OSC 66 text sizing, multiple cursors, DnD/file transfer, ReGIS/Tek4014, tmux passthrough policy, tmux control mode gateway, MCP/agent control API, remote attach | Extensions/console/agent phases |

## Exact P0 protocol notes

- **Parser:** streaming DFA; OSC/DCS/APC streamed/capped; `OSC` terminates on BEL/ST, `DCS`/`APC`/`PM`/`SOS` on ST; CAN/SUB abort; params/subparams bounded and clamped; colon subparams for SGR/underline (`4:0..4:5`, `38:2::r:g:b`, `58:2::r:g:b`).
- **Colors:** SGR 30-37/40-47/90-97/100-107, `38;5`/`48;5`, `38;2`/`48;2`, bold/dim/italic/blink/reverse/hidden/strike, underline styles/colors (`58`, `59`), resets `22-29/39/49`; cells store unresolved `ColorSpec` so OSC 4/10/11/12/theme changes recolor existing content; BCE policy explicit.
- **Modes:** `?1` app cursor, `?6` origin, `?7` autowrap, `?25` cursor, `?47/1047/1048/1049` alt screen, `?69` left/right margins, `?1000/1002/1003/1004/1005/1006/1015/1016` mouse/focus, `?2004` paste, `?2026` sync, `?2027` graphemes; `DECRQM` replies use 0/1/2/3/4 semantics.
- **Queries/replies:** replies go to PTY input only, are capped/rate-limited and never loop; `DECRQCRA` disabled by default; `XTVERSION` (`CSI > 0 q` -> `DCS > | text ST`), `XTGETTCAP` (`DCS + q hex ST`), `DECRQSS`, `DA1/DA2`, `DSR/CPR`. Screen-scrape/window-size replies policy-configurable.
- **Shell/clipboard/links:** OSC 7 cwd (percent-encoded), OSC 8 hyperlinks (validated scheme, sanitized label, no auto-open), OSC 9;4 progress, OSC 133 A/B/C/D with exit code, OSC 52 read confirm/deny + write policy + size cap, OSC 5522 per-MIME policy; titles sanitized/capped; notifications rate-limited/quiet mode.
- **Reset:** `RIS` vs `DECSTR` matrix explicitly tested; reset clears keyboard stack, sync mode, mouse/paste/focus, alt screen/cursor/attrs/charset/margins; `XTSAVE/XTRESTORE` saved modes restored or ignored safely (Zellij 0.46.2 bug class).

## P1 input and graphics notes

- **Kitty keyboard:** `CSI > flags u` push, `CSI < n u` pop (bounded stack; empty pop resets), `CSI = flags ; mode u` (mode 1 set/reset all, 2 set bits, 3 reset bits), `CSI ? u` query -> `CSI ? flags u`; key reports `CSI key;shifted:base;mods:event;text u`, mods = `1+bitmask` (Shift1 Alt2 Ctrl4 Super8 Hyper16 Meta32 Caps64 Num128), events 1 press/2 repeat/3 release; functional keys per kitty spec table; compare with `kitty +kitten show_key`.
- **Mouse:** SGR 1006 `CSI < b;x;y M/m` dominant (b: buttons 0/1/2, wheel 64/65, motion 32, Shift4 Alt8 Ctrl16; release `m` includes button); X10/VT200 legacy; pixel mode optional; shift-bypass selection; wheel routing app vs scrollback.
- **Kitty graphics (APC G):** actions `a=t/T/p/d/f/a/c/q`; media `t=d/f/t/s` (file/temp restricted to terminal temp dir, shm off unless enabled); formats `f=24/32/100`; `o=z`, chunking `m=1`; size/pos `s/v`, `i`, `p`, `c/r`, `x/y`, `X/Y`, `w/h`, `z`, `C=1`, `U=1`, `q=1/2`; responses `APC G i=<id>;OK ST`/`E<code>:<msg>`; animations `a=f/a=a/a=c`; Unicode placeholders `U+10EEEE` + diacritics + SGR fg id; relative placements; quotas for bytes/dims/count/frames/time/memory.
- **Sixel:** `DCS P1;P2;P3 q <data> ST`; color registers `#Pc`/`#Pc;2;r;g;b`, raster `"Pan;Pad;Ph;Pv`, sixel chars `?..~`, `!Pn` repeat (capped), `$` CR, `-` LF; streaming decoder with dimension/color/time limits; scroll/reset/alt-screen semantics tested.
- **iTerm2:** `OSC 1337 ; File=[args] : base64 ST/BEL`; `name` base64, `size`, `width`, `height`, `preserveAspectRatio`, `inline=1`; chunked `FilePart`/`FileEnd` per docs; `inline=0` requires explicit consent/path chooser, never auto-write; filename sanitized.
- **Terminfo/env:** ship `corvnox` and `xterm-corvnox` terminfo; fallback `xterm-256color`; set `TERM`, `COLORTERM=truecolor`, `TERM_PROGRAM[_VERSION]`; SSH terminfo install helper; `XTGETTCAP` for `Tc`/`RGB`/`Smulx` etc.; tmux/zellij nested behavior tested per capability.

## Capability detection and fallback

- Detect via env hints (`TERM`, `TERM_PROGRAM`, `KITTY_WINDOW_ID`, `WEZTERM_*`, `GHOSTTY_RESOURCES_DIR`, `WT_SESSION`, `ITERM_*`), `DA1/DA2`, `XTVERSION`, `XTGETTCAP`, kitty graphics `a=q`, and user config; queries have short timeouts and never block startup; env is a hint, never an authorization.
- Image ladder: Kitty graphics -> iTerm2 -> Sixel -> half-block/quadrant Unicode -> ASCII/placeholder/alt text. Video: local media surface -> Kitty animation -> Sixel frames -> half-block -> thumbnail/disabled. Inside tmux/zellij/SSH, degrade explicitly (passthrough/policy) instead of corrupting screen.

## Compatibility verification

- Golden transcripts with chunk-split equivalence; fuzz parser/UTF-8/OSC/DCS/APC/Sixel/Kitty/iTerm2/PNG/zlib; differential vs `vte`/`libghostty-vt`/pyte/xterm/kitty/Ghostty/VTE; conformance `vttest`, `esctest2`, `tack`; real apps matrix (vim/neovim, tmux, zellij, htop, less, fzf, dialog, ncurses/notcurses-demo, ratatui/crossterm, Textual, lazygit, prompt_toolkit, shells).
- Every protocol addition updates `resources`-equivalent docs/tests, has quotas/policy and a security note; unknown/malformed sequences are ignored without panic; no protocol claim without a fixture or reference run.
