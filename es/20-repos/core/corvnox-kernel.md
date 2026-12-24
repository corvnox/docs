# corvnox-kernel

**Capa:** Kernel mínimo confiable de terminal · **Depende de:** `corvnox-types`, `corvnox-text`, `corvnox-vt` · **Usado por:** render, session/daemon, cli, web core; graphics consume payloads/descriptores crudos enrutados por session vía eventos de `types`.

**Layout de código:** [RFMT](../../40-standards/05-code-structure.md).

El staging local actual es un crate raíz único (`Cargo.toml`, `src/`, `tests/`); el árbol de abajo es el split objetivo del workspace.

## Árbol estructural

```text
corvnox-kernel/
├── Cargo.toml
├── Cargo.lock
├── rust-toolchain.toml
├── README.md
├── LICENSE / NOTICE
├── deny.toml
├── .github/workflows/ci.yml
├── crates/
│   ├── corvnox-kernel/              # minimal trusted core; no I/O, no unsafe
│   │   ├── Cargo.toml               # deps: corvnox-types, corvnox-text, corvnox-vt only
│   │   ├── src/
│   │   │   ├── lib.rs               # #![forbid(unsafe_code)], #![no_std] + alloc
│   │   │   ├── screen/{mod.rs,grid.rs,cell.rs,rows.rs,scrollback.rs,reflow.rs,cursor.rs,modes.rs,margins.rs}
│   │   │   ├── style/{mod.rs,attrs.rs,palette.rs,underline.rs}
│   │   │   ├── protocol/{mod.rs,dispatcher.rs,sgr.rs,csi.rs,esc.rs,osc.rs,dcs.rs,apc.rs,queries.rs}
│   │   │   ├── marks.rs             # OSC 133 command blocks / prompt marks
│   │   │   ├── selection.rs         # grapheme-aware selection/copy ranges
│   │   │   ├── damage.rs            # row ranges, scroll hints, full redraw
│   │   │   ├── events.rs            # policy requests: clipboard/link/notify/image
│   │   │   ├── replies.rs           # bounded response queue + rate limit
│   │   │   ├── policy.rs            # caps, DECRQCRA off, query policy
│   │   │   └── view.rs              # read-only snapshot/FrameInput contract
│   │   └── tests/{golden/,splits.rs,reflow_prop.rs,damage_prop.rs,selection.rs,reset_matrix.rs,queries.rs}

├── fuzz/fuzz_screen.rs
├── benches/{screen.rs,scroll.rs,input.rs}
└── docs/README.md
```

## Qué va en cada parte

- Modelo de pantalla: celdas/grafemas, attrs/colores sin resolver, cursor, modos, márgenes, tabs, charsets, pantalla alternativa, scrollback por páginas, reflow, selección, marcas y damage.
- Dispatch de protocolo: SGR, CSI/ESC, pedidos OSC/OSC 133/7/8/52/5522, handoff DCS/APC a decodificadores, queries de dispositivo/modo y respuestas acotadas.
- La codificación de entrada vive en el repo separado `corvnox-input` ([doc](corvnox-input.md)): teclas legado, modifyOtherKeys, pila/flags del protocolo de teclado kitty, modos de mouse, pegado con brackets, foco y texto confirmado por IME.

## Contratos y fronteras

- Sin SO, filesystem, red, PTY, GPU, ventana, runtime async, runtime de plugins, reloj ni `unsafe`. Los efectos de política se emiten como eventos, nunca se ejecutan acá.
- El kernel nunca decodifica imágenes/media ni parsea config; entrega payloads a los crates dueños vía descriptores/eventos.
- Sin efectos directos de clipboard/enlaces/notificaciones; sesión/host decide con capacidades y audita. Todos los límites son configurables vía `policy`.

## Manual de construcción

- Agregar secuencias de protocolo como módulos handler registrados en `protocol/dispatcher.rs`; nunca agrandar el estado del parser.
- Cada mutación de pantalla marca damage; el damage incremental debe igualar al redibujado completo (property tests).
- Los resets (`RIS`/`DECSTR`) tienen matriz explícita; pantalla alternativa, pila de teclado, modo sync y alcance de imágenes se testean.
- Usar aritmética chequeada y colecciones acotadas; sin `unwrap`/pánicos; fuzz de pantalla + entradas.
- Los tests golden usan cortes de chunk; la matriz PTY de apps reales pertenece a `corvnox-session`/CLI.

## Puertas de calidad

- Suite local actual: 27 archivos de test de integración, 114 tests (`cargo test --workspace`); transcripciones golden, property tests (reflow/damage/reset), fuzz limpio, baseline de benches, matriz de teclas vs referencia kitty; sin dependencias fuera de types/text/vt.

## Notas de implementación

- Las secuencias P0, la propiedad de OSC/DCS/APC y los fallbacks de capacidades están especificados en [Alcance de protocolo](../../10-architecture/06-protocol-scope.md); las tablas de codificación de entrada viven en [corvnox-input](corvnox-input.md).
- Invariantes del kernel: secuencias desconocidas/malformadas se ignoran de forma segura; params/subparams/dígitos acotados; sin dimensiones negativas ni celdas wide huérfanas; se mantienen los invariantes de scrollback/reflow; cada cambio de estado emite damage; los resets cubren pila de teclado, modo sync, mouse/paste/foco y pantalla alternativa; las respuestas están acotadas y con rate limit; DECRQCRA sigue apagado por defecto.
