# corvnox-vt

**Capa:** Primitivas de protocolo/texto · **Depende de:** `corvnox-text` · **Usado por:** `corvnox-kernel`, `corvnox-cli`, web core.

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
│   └── corvnox-vt/                 # solo parser streaming; sin estado de pantalla
│       ├── Cargo.toml              # deps: corvnox-text
│       ├── src/
│       │   ├── lib.rs
│       │   ├── parser/{mod.rs,state.rs,table.rs,transition.rs,action.rs}
│       │   ├── params.rs           # params/subparams acotados, clamp, sintaxis colon
│       │   ├── sequence.rs         # reglas de framing CSI/ESC/DCS/OSC/APC
│       │   ├── sink.rs             # callbacks tipo Perform (streaming, sin buffer)
│       │   ├── utf8.rs             # decoder incremental entre chunks (vía text)
│       │   ├── charset.rs          # G0/G1/SI/SO, DEC Special Graphics
│       │   ├── limits.rs           # ParserLimits: topes de strings/params/payloads
│       │   └── tests/{apc.rs,csi.rs,common.rs,dcs.rs,escape.rs,fuzz.rs,osc.rs,utf8.rs}
├── tests/golden/                   # objetivo: fixtures de bytes + acciones esperadas
├── fuzz/{fuzz_parser.rs,fuzz_utf8.rs}
├── benches/{parser.rs,unicode.rs}  # objetivo
└── docs/README.md
```

## Qué va en cada parte

- Parser DFA, framing CSI/ESC/OSC/DCS/APC, parseo acotado de parámetros, UTF-8 incremental, charsets DEC, límites de parser y callbacks de sink streaming.
- La política de texto Unicode vive en [corvnox-text](corvnox-text.md): grafemas/clusters, ancho e IDs de clusters internados; `vt` consume su decoder y APIs de ancho.

## Contratos y fronteras

- El parser no sabe nada de pantallas, colores, imágenes, clipboard ni kitty graphics; los handlers de protocolo reciben acciones/datos semánticos.
- Los payloads (OSC/DCS/APC) se streamean a callbacks del sink o buffers acotados; sin asignación sin límite; strings desconocidos se drenan de forma segura.
- Sin SO/render/async/reloj/unsafe; depende solo de `corvnox-text` (sin códecs de imagen).

## Manual de construcción

- Mantener las tablas del parser generadas/verificadas contra la familia VT500; agregar tests por cada secuencia tocada.
- Las fixtures golden alimentan bytes completos, chunks de 1 byte y cortes aleatorios; estado/acciones finales deben ser idénticos.
- Las tablas de texto y el comportamiento de clusters pertenecen a `corvnox-text`; mantener fixtures del parser alineados con sus invariantes de splits.

## Puertas de calidad

- Tests golden, fuzz limpio, baseline de benchmarks, `cargo test` con vectores Unicode; sin pánicos/violaciones de límites.

## Detalle de parser y texto

- **Estados:** familia Paul Williams VT500: Ground, Escape, EscapeIntermediate, CsiEntry/CsiParam/CsiIntermediate/CsiIgnore, DcsEntry/DcsParam/DcsIntermediate/DcsPassthrough/DcsIgnore, OscString, SosPmApcString; acciones Print/Execute/Csi/Esc/Hook/Put/Unhook/OscStart/OscPut/OscEnd/ApcStart/ApcPut/ApcEnd; tabla generada y testeada.
- **Límites:** máx params/subparams/longitud de dígitos, clamping, cap de OSC, cap streaming de DCS/APC, drenaje de strings desconocidos, reglas de aborto CAN/SUB/ESC; comportamiento C1 solo fuera de UTF-8; sin allocs en el fast path de ground.
- **Oráculos de referencia:** `vte 0.15.0` (inicio), diferencial con `libghostty-vt` (tag `vt-1.1.0`), comparaciones con `termwiz`/`alacritty_terminal`/`vt100`/pyte/xterm/kitty/Ghostty/VTE; diferencias intencionales registradas en el planificado `conformance-deviations.md`.
