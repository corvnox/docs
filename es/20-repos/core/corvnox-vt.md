# corvnox-vt

**Capa:** Primitivas de protocolo/texto · **Depende de:** `corvnox-types` · **Usado por:** `corvnox-kernel`, `corvnox-cli`, web core.

**Layout de código:** [RFMT](../../40-standards/05-code-structure.md).

## Árbol estructural

```text
corvnox-vt/
├── Cargo.toml
├── Cargo.lock
├── rust-toolchain.toml
├── README.md
├── LICENSE / NOTICE
├── deny.toml
├── .github/workflows/ci.yml
├── crates/
│   ├── corvnox-vt/                 # streaming parser only; no screen state
│   │   ├── Cargo.toml
│   │   ├── src/
│   │   │   ├── lib.rs
│   │   │   ├── parser/{mod.rs,state.rs,table.rs,transition.rs,action.rs}
│   │   │   ├── params.rs           # bounded params/subparams, clamp, colon syntax
│   │   │   ├── sequence.rs         # CSI/ESC/DCS/OSC/APC framing rules
│   │   │   ├── sink.rs             # Perform-like callbacks (streaming, no buffering)
│   │   │   ├── utf8.rs             # incremental decoder across chunks
│   │   │   ├── charset.rs          # G0/G1/SI/SO, DEC Special Graphics
│   │   │   └── limits.rs           # ParserLimits: caps for strings/params/payloads
│   │   └── tests/{chunking.rs,nul_cancel.rs,limits.rs,payload_stream.rs}
│   └── corvnox-text/               # text policy: graphemes, width, bidi
│       ├── Cargo.toml
│       ├── src/{lib.rs,grapheme.rs,width.rs,bidi.rs,cluster.rs}
│       ├── src/tables/{mod.rs, ...} # generated Unicode data, pinned version
│       └── tests/{width_emoji.rs,grapheme.rs,bidi.rs,mode2027.rs}
├── tests/golden/                   # byte-stream fixtures + expected actions
├── fuzz/{fuzz_parser.rs,fuzz_utf8.rs,fuzz_text.rs}
├── benches/{parser.rs,unicode.rs}
└── docs/README.md
```

## Qué va en cada parte

- Parser DFA, framing CSI/ESC/OSC/DCS/APC, parseo acotado de parámetros, UTF-8 incremental, charsets DEC, límites de parser y callbacks de sink streaming.
- Política de texto Unicode: clusters de grafemas (UAX #29; modo 2027 opt-in), ancho (ambiguo/CJK/emoji/VS/ZWJ/keycap/tag), marcas combinantes, niveles/runs bidi e IDs de clusters internados; tablas fijadas a una versión de Unicode; amigable con `no_std + alloc`.

## Contratos y fronteras

- El parser no sabe nada de pantallas, colores, imágenes, clipboard ni kitty graphics; los handlers de protocolo reciben acciones/datos semánticos.
- Los payloads (OSC/DCS/APC) se streamean a callbacks del sink o buffers acotados; sin asignación sin límite; strings desconocidos se drenan de forma segura.
- Sin SO/render/async/reloj/unsafe; solo `corvnox-types` y tablas Unicode verificadas (sin códecs de imagen).

## Manual de construcción

- Mantener las tablas del parser generadas/verificadas contra la familia VT500; agregar tests por cada secuencia tocada.
- Las fixtures golden alimentan bytes completos, chunks de 1 byte y cortes aleatorios; estado/acciones finales deben ser idénticos.
- Las tablas de ancho/grafemas/bidi se generan de una versión Unicode fijada; las actualizaciones son diffs revisables + snapshots.

## Puertas de calidad

- Tests golden, fuzz limpio, baseline de benchmarks, `cargo test` con vectores Unicode; sin pánicos/violaciones de límites.

## Detalle de parser y texto

- **Estados:** familia Paul Williams VT500: Ground, Escape, EscapeIntermediate, CsiEntry/CsiParam/CsiIntermediate/CsiIgnore, DcsEntry/DcsParam/DcsIntermediate/DcsPassthrough/DcsIgnore, OscString, SosPmApcString; acciones Print/Execute/Csi/Esc/Hook/Put/Unhook/OscStart/OscPut/OscEnd/ApcStart/ApcPut/ApcEnd; tabla generada y testeada.
- **Límites:** máx params/subparams/longitud de dígitos, clamping, cap de OSC, cap streaming de DCS/APC, drenaje de strings desconocidos, reglas de aborto CAN/SUB/ESC; comportamiento C1 solo fuera de UTF-8; sin allocs en el fast path de ground.
- **Oráculos de referencia:** `vte 0.15.0` (inicio), diferencial con `libghostty-vt` (tag `vt-1.1.0`), comparaciones con `termwiz`/`alacritty_terminal`/`vt100`/pyte/xterm/kitty/Ghostty/VTE; diferencias intencionales registradas en `conformance-deviations.md`.
