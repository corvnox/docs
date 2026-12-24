# Estado del arte — terminales, protocolos y consolas de arranque (2026-12-23)

Base de evidencia para las decisiones de Corvnox: los ecosistemas que una terminal modular nueva debe igualar o mejorar deliberadamente, según release notes/docs upstream y revisión de código del 2026-12-23. Re-verificar versiones antes de fijarlas.

## Emuladores de terminal

| Proyecto (snapshot) | Stack | Qué prueba / lección para Corvnox |
|---|---|---|
| kitty 0.51.1 (2026-11-23) | C + Python kittens, OpenGL | Líder de protocolo: Kitty graphics (animación, placeholders Unicode, placements relativos), teclado kitty, OSC 66 text sizing, clipboard OSC 5522, DnD, remote control, watchers, shaders custom, sesiones/ventanas docked. Perf 0.49: UTF-8 SIMD, ASCII por lotes, prefetch de scrollback, parseo CSI barato, blend SIMD de imágenes, caché HarfBuzz de runs cortos. |
| Ghostty 1.4.0 (2026-10-27) | Zig GUI nativa + `libghostty`/`libghostty-vt` C/Zig | 100% spec de Kitty graphics incl. animación/placements relativos; parseo SIMD (~16x en 64 MiB); compresión de scrollback 70-90% típico; clipboard OSC 5522; `+ssh`; tmux control mode; librería VT separada para embebido. También muestra el riesgo de seguridad en graphics/tmux/links/paste/shell integration. |
| Alacritty 0.17.0 (2026-04-06) | Rust, OpenGL | Emulador mínimo rápido: sin tabs/splits/imágenes; `alacritty_terminal` reutilizable; config TOML; protocolo de teclado kitty; prueba disciplina de alcance y núcleo chico. |
| WezTerm 20240203 estable + nightly | Rust, wgpu | Config y plugins Lua, multiplexor integrado local/SSH/TLS, imágenes iTerm2 + `imgcat`, Kitty graphics (parcial), Sixel experimental; nightly activo; DECRQCRA deshabilitado por defecto (anti screen-scraping). |
| Rio 0.5.32 (2026-11-15) | Rust, WebGPU (`sugarloaf`) | Emulador WebGPU nativo; iTerm2 + Kitty graphics + Sixel; teclado kitty; splits, wide color gamut, shaders retro; `librio`/Rio-VT reutilizable. |
| Contour 0.8.x | C++23, OpenGL | Muy completo: sesiones daemon, bloques de comando (OSC 133), Sixel + Kitty graphics incl. animación + ReGIS, extensiones WASM de status line, API de control/CLI tipada, servidor MCP (`contour mcp`), gateway de tmux control-mode, config YAML + Settings UI. |
| foot 1.29.0 | C, Wayland nativo, software (pixman/fcft) | Terminal Wayland chico y rápido; modo servidor (`foot --server` + `footclient`), Sixel, updates sincronizados, underlines con estilo, IME `text-input-v3`, shell integration. |
| VTE 0.84.3 (GNOME) | C, GTK | Motor compartido por GNOME Terminal 3.60.0, GNOME Console 51.0 y Ptyxis; el código incluye soporte Sixel (`WITH_SIXEL`), amplia cobertura OSC; modelo de widget GTK embebible. |
| Windows Terminal 1.25/1.26 (2026-12-22) | C++/C#/XAML, ConPTY | Baseline de Windows: Sixel desde 1.22 (consola reescrita), protocolo de teclado kitty desde 1.25, perfiles/fragmentos/acciones JSON, integración ConPTY + conhost; fixes de seguridad Sixel/VT en 1.25/1.26. |
| iTerm2 3.7.10 (dic 2026) | macOS, Metal/AppKit | Baseline UX macOS: imágenes inline OSC 1337 (`imgcat`), API Python, perfiles/triggers, integración tmux; OSC 1337 lo reutilizan WezTerm/Rio/addons de xterm.js. |
| tmux 3.8a (2026-12-09) | C, cliente/servidor | Benchmark de mux: panes flotantes/modales, temas (light/dark + nombres de color), layouts JSON subset, eventos OSC 133, monitores de control mode, scrollbars auto-hide, clear-on-attach. También lección de seguridad (control mode, passthrough). |
| zellij 0.46.2 (2026-12-23) | Rust, plugins WASM | Runtime de plugins con permisos, layouts/resurrección, cliente web/app desktop, `zellij pipe`/`events`, shaping RTL árabe, fixes de sanitización de bracketed paste, fixes XTSAVE/XTRESTORE. |
| xterm / st / rxvt-unicode / mlterm | C/C++ | Oráculos de compatibilidad: xterm sixel/ReGIS/Tek4014; st parches mínimos; urxvt extensiones Perl; mlterm multilingüe/bidi. |

## Estado de protocolos (lo que el usuario moderno espera)

- **Gráficos:** Kitty graphics lidera (Ghostty 1.4 completo, kitty referencia, Rio/Contour/WezTerm parcial/full); Sixel es el fallback legado más extendido (xterm, VTE, foot, Windows Terminal, Contour, Rio, WezTerm exp); iTerm2 OSC 1337 es de-facto en macOS/WezTerm/Rio/xterm.js. Alacritty no tiene.
- **Entrada:** protocolo de teclado kitty (push/pop/set/query; flags 1/2/4/8/16; event types/alternate keys/text) adoptado por kitty, Ghostty, WezTerm, Alacritty, Rio, Contour, Windows Terminal 1.25+; xterm modifyOtherKeys es solo fallback.
- **Render/UX:** salida sincronizada `?2026`, clustering de grafemas `?2027`, underlines con estilo/color (`4:x`, `58`), truecolor, enlaces OSC 8, cwd OSC 7, marcas de shell OSC 133, progreso OSC 9;4, clipboard OSC 52 (política), clipboard tipado OSC 5522 (kitty/Ghostty 1.4), hyperlinks, notificaciones, shell integration.
- **Sesiones/mux:** mux/servidores de sesión integrados son comunes (WezTerm mux, kitty sessions, Contour daemon, Zellij, tmux control mode); los límites de protocolo anidado (gráficos/clipboard/teclado por tmux/zellij/SSH) siguen siendo una carga de compatibilidad real.

## Consolas de arranque e instaladores

- VT del kernel + fbcon + agetty sigue siendo el fallback universal; la consola serial (`console=ttyS0,115200` + serial getty) es el camino headless. Cadena: GRUB/systemd-boot/Limine/rEFInd/syslinux -> kernel -> initramfs (mkinitcpio/dracut/booster) -> switch_root -> systemd-vconsole-setup -> getty -> login/instalador.
- Las consolas KMS de userspace (kmscon con libtsm/libdrm/libseat/libxkbcommon/unifont/FreeType) existen pero son nicho; fbterm es legacy/sin mantenimiento. Un host de consola moderno y modular es diferenciador.
- Stacks TUI de instaladores: archinstall 4.5 = Python >=3.14 + Textual >=8.2.8 (JSON config/creds, librería); Subiquity = Python 3.14 + urwid; d-i Debian = debconf + dialog/whiptail/newt; YaST openSUSE = Ruby + libyui (ncurses/Qt); Anaconda = Python (GTK/Qt, TUI simpleline, dirección Web UI); Calamares 3.4.x = C++/Qt6 (Codeberg); Void = shell + dialog; Alpine = BusyBox ash; FreeBSD bsdinstall = bsddialog; OpenBSD = prompts; NetBSD sysinst = curses; X Linux = Bash + `xauto=1`/cidata.
- Restricciones: 80x25/serial, sin compositor/GPU/fontconfig daemon/DBus/red, RAM limitada del live (COW 256 MiB default en archiso), prompts de LUKS/resume/fsck, layout de teclado antes de GUI, shell de recuperación/emergencia.

## Adoptado por Corvnox

1. Kernel puro mínimo (types/vt/kernel) + adaptadores reemplazables; tests headless primero.
2. Base xterm-256color, luego teclado/gráficos kitty, Sixel, imágenes iTerm2; detección de capacidades y escalera de fallback explícitas.
3. Extensiones por capacidades (declarativo -> scripting confiable -> WASM -> fuera de proceso), sin ABI nativa de terceros.
4. Plano de media enchufable en vez de empuje de frames ad hoc; fallbacks de protocolo si no hay superficie local.
5. Chrome configurable (titlebar nativa/oculta/tabs/custom, transparencia/acrílico/Mica/vibrancia por SO) con fallbacks de accesibilidad.
6. Host de consola básica que comparte core/renderer software para instaladores/recuperación/serial; validado en QEMU.
7. Defaults seguros, cuotas, fuzzing y compuertas de rendimiento medido (latencia/throughput/memoria/arranque).

## Deliberadamente no copiado

Sin kernel de SO, sin clon de tmux, sin reproductor de video/DRM/streaming completo, sin ABI nativa/marketplace de plugins antes de firma y revisión de capacidades, sin afirmaciones de protocolo sin verificar, sin asumir "GPU = baja latencia" sin medir.
