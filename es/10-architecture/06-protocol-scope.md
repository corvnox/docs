# Alcance de protocolos y contrato de compatibilidad

Corvnox apunta a una superficie de protocolos precisa y testeable, por niveles de prioridad. Lo que no está listado es no soportado (se ignora de forma segura) o una pregunta abierta explícita; nunca afirmar soporte sin tests y fixtures.

## Niveles de prioridad

| Nivel | Superficie | Requerido para |
|---|---|---|
| P0 | UTF-8, C0/ESC/CSI, SGR 16/256/truecolor (colon+semicolon), cursor/márgenes/erase/scroll/tabs, `DECSC/DECRC`/`DECSCUSR`, pantalla alternativa 47/1047/1048/1049, `RIS`/`DECSTR`, `DECRQM`, `DA1/DA2`, `DSR/CPR`, `XTVERSION`, `XTGETTCAP`, `DECRQSS`, OSC 0/1/2/4/7/8/9/9;4/10/11/12/52/133 y resets, bracketed paste `?2004`, foco `?1004`, mouse 1000/1002/1003/1006, sync `?2026`, grafemas `?2027`, `XTSAVE/XTRESTORE` | MVP kernel/CLI/desktop |
| P1 | Teclado kitty (flags 1/2/4/8/16, push/pop/set/query, pila acotada), fallback modifyOtherKeys, IME commit, política de clipboard tipado OSC 5522, imágenes/overlay OSC 1337 con política, Sixel, Kitty graphics (transmit/place/delete/query/chunking/zlib/placeholders/animación/compose/placements relativos), bloques de comando/navegación de prompts OSC 133 | Releases de gráficos + input moderno |
| P2 | OSC 66 text sizing, múltiples cursores, DnD/file transfer, ReGIS/Tek4014, política de tmux passthrough, gateway de tmux control mode, API de control MCP/agentes, attach remoto | Fases de extensiones/consola/agentes |

## Notas exactas de protocolo P0

- **Parser:** DFA streaming; OSC/DCS/APC con streaming/cap; `OSC` termina en BEL/ST, `DCS`/`APC`/`PM`/`SOS` en ST; CAN/SUB abortan; params/subparams acotados y clampeados; subparams con colon para SGR/underline (`4:0..4:5`, `38:2::r:g:b`, `58:2::r:g:b`).
- **Colores:** SGR 30-37/40-47/90-97/100-107, `38;5`/`48;5`, `38;2`/`48;2`, bold/dim/italic/blink/reverse/hidden/strike, estilos/colores de underline (`58`, `59`), resets `22-29/39/49`; las celdas guardan `ColorSpec` sin resolver para que OSC 4/10/11/12/tema recoloreen contenido existente; política BCE explícita.
- **Modos:** `?1` app cursor, `?6` origin, `?7` autowrap, `?25` cursor, `?47/1047/1048/1049` alt screen, `?69` márgenes izq/der, `?1000/1002/1003/1004/1005/1006/1015/1016` mouse/foco, `?2004` paste, `?2026` sync, `?2027` grafemas; `DECRQM` responde con semántica 0/1/2/3/4.
- **Queries/replies:** las respuestas van solo a la entrada del PTY, acotadas/rate-limited y sin loops; `DECRQCRA` apagado por defecto; `XTVERSION` (`CSI > 0 q` -> `DCS > | text ST`), `XTGETTCAP` (`DCS + q hex ST`), `DECRQSS`, `DA1/DA2`, `DSR/CPR`. Replies de screen-scrape/window-size configurables por política.
- **Shell/clipboard/links:** OSC 7 cwd (percent-encoded), OSC 8 hyperlinks (esquema validado, etiqueta saneada, sin auto-open), OSC 9;4 progress, OSC 133 A/B/C/D con exit code, OSC 52 lectura confirmar/denegar + política de escritura + tope, OSC 5522 por MIME; títulos saneados/acotados; notificaciones rate-limited/modo silencioso.
- **Reset:** matriz `RIS` vs `DECSTR` testeada explícitamente; reset limpia pila de teclado, modo sync, mouse/paste/foco, alt screen/cursor/attrs/charset/márgenes; `XTSAVE/XTRESTORE` restaura o ignora de forma segura (clase de bug de Zellij 0.46.2).

## Notas P1 de entrada y gráficos

- **Teclado kitty:** `CSI > flags u` push, `CSI < n u` pop (pila acotada; pop vacío resetea), `CSI = flags ; mode u` (mode 1 set/reset todo, 2 set bits, 3 reset bits), `CSI ? u` query -> `CSI ? flags u`; reportes `CSI key;shifted:base;mods:event;text u`, mods = `1+bitmask` (Shift1 Alt2 Ctrl4 Super8 Hyper16 Meta32 Caps64 Num128), eventos 1 press/2 repeat/3 release; teclas funcionales según tabla de la spec de kitty; comparar con `kitty +kitten show_key`.
- **Mouse:** SGR 1006 `CSI < b;x;y M/m` dominante (b: botones 0/1/2, rueda 64/65, motion 32, Shift4 Alt8 Ctrl16; release `m` incluye botón); legado X10/VT200; modo píxeles opcional; shift-bypass para selección; ruteo de rueda app vs scrollback.
- **Kitty graphics (APC G):** acciones `a=t/T/p/d/f/a/c/q`; media `t=d/f/t/s` (archivo/temp restringidos al temp dir de la terminal, shm off salvo habilitar); formatos `f=24/32/100`; `o=z`, chunking `m=1`; tamaño/pos `s/v`, `i`, `p`, `c/r`, `x/y`, `X/Y`, `w/h`, `z`, `C=1`, `U=1`, `q=1/2`; respuestas `APC G i=<id>;OK ST`/`E<code>:<msg>`; animación `a=f/a=a/a=c`; placeholders Unicode `U+10EEEE` + diacríticos + SGR fg id; placements relativos; cuotas de bytes/dims/count/frames/tiempo/memoria.
- **Sixel:** `DCS P1;P2;P3 q <data> ST`; registros `#Pc`/`#Pc;2;r;g;b`, raster `"Pan;Pad;Ph;Pv`, chars sixel `?..~`, `!Pn` repeat (acotado), `$` CR, `-` LF; decoder streaming con límites de dimensión/color/tiempo; scroll/reset/alt-screen testeados.
- **iTerm2:** `OSC 1337 ; File=[args] : base64 ST/BEL`; `name` base64, `size`, `width`, `height`, `preserveAspectRatio`, `inline=1`; chunks `FilePart`/`FileEnd` según docs; `inline=0` requiere consentimiento/path chooser explícito, nunca auto-escritura; filename saneado.
- **Terminfo/env:** incluir terminfo `corvnox` y `xterm-corvnox`; fallback `xterm-256color`; setear `TERM`, `COLORTERM=truecolor`, `TERM_PROGRAM[_VERSION]`; helper de instalación de terminfo por SSH; `XTGETTCAP` para `Tc`/`RGB`/`Smulx`; comportamiento anidado en tmux/zellij probado por capacidad.

## Detección de capacidades y fallback

- Detectar por pistas de env (`TERM`, `TERM_PROGRAM`, `KITTY_WINDOW_ID`, `WEZTERM_*`, `GHOSTTY_RESOURCES_DIR`, `WT_SESSION`, `ITERM_*`), `DA1/DA2`, `XTVERSION`, `XTGETTCAP`, `a=q` de kitty graphics y config del usuario; queries con timeouts cortos que nunca bloquean el arranque; env es pista, nunca autorización.
- Escalera de imágenes: Kitty graphics -> iTerm2 -> Sixel -> half-block/quadrant Unicode -> ASCII/placeholder/alt. Video: superficie local -> animación Kitty -> frames Sixel -> half-block -> thumbnail/deshabilitado. Dentro de tmux/zellij/SSH, degradar explícitamente (passthrough/política) en vez de corromper pantalla.

## Verificación de compatibilidad

- Transcripciones golden con equivalencia de cortes; fuzz parser/UTF-8/OSC/DCS/APC/Sixel/Kitty/iTerm2/PNG/zlib; diferencial vs `vte`/`libghostty-vt`/pyte/xterm/kitty/Ghostty/VTE; conformidad `vttest`, `esctest2`, `tack`; matriz de apps reales (vim/neovim, tmux, zellij, htop, less, fzf, dialog, ncurses/notcurses-demo, ratatui/crossterm, Textual, lazygit, prompt_toolkit, shells).
- Cada protocolo nuevo actualiza docs/tests equivalentes, tiene cuotas/política y nota de seguridad; secuencias desconocidas/malformadas se ignoran sin pánico; sin afirmar protocolo sin fixture o corrida de referencia.
