# corvnox-types

**Capa:** Primitivas · **Depende de:** ningún repo interno · **Usado por:** todos los repos.

**Layout de código:** [RFMT](../../40-standards/05-code-structure.md).

## Árbol estructural

```text
corvnox-types/
├── Cargo.toml
├── Cargo.lock
├── rust-toolchain.toml
├── README.md
├── LICENSE / NOTICE
├── deny.toml
├── .github/workflows/ci.yml       # calls org reusable workflow
├── crates/corvnox-types/
│   ├── Cargo.toml                 # no_std + alloc; serde feature optional
│   ├── src/
│   │   ├── lib.rs                 # crate docs + curated re-exports only
│   │   ├── ids.rs                 # Session/Tab/Pane/Screen/Image/Plugin/Client IDs
│   │   ├── geometry.rs            # CellPos, CellSize, PixelRect, Viewport, Dpi, Padding
│   │   ├── color.rs               # Rgb8, ColorSpec, PaletteSlot, ThemeTokens (unresolved)
│   │   ├── attrs.rs               # Attrs bitflags, UnderlineStyle, HyperlinkId, StyleId
│   │   ├── input.rs               # KeyCode, Modifiers, KeyEvent, MouseEvent, Paste/Ime
│   │   ├── events.rs              # CoreEvent/SessionEvent/CommandBlock/Mark/DamageHint
│   │   ├── protocol.rs            # versioned control/plugin DTOs (no runtime logic)
│   │   ├── error.rs               # ErrorCode, ProtocolError (no std::io::Error)
│   │   └── version.rs             # API/wire version constants
│   ├── tests/
│   │   ├── wire_schema.rs         # serde snapshot + roundtrip
│   │   ├── size_asserts.rs        # cell/type size budgets
│   │   └── no_std_build.rs        # documented feature combinations
│   └── benches/types.rs
└── docs/README.md
```

## Qué va en cada parte

- IDs, geometría, colores, atributos, eventos de teclado/mouse/IME, eventos de core/sesión, sobres wire versionados y códigos de error compartidos entre repositorios.
- Solo datos puros y helpers puros chicos: newtypes, constructores validados, conversiones, bitflags, derives de serialización detrás de features.

## Contratos y fronteras

- Sin I/O, SO, políticas, render, parseo, relojes ni dependencias de crates internos.
- Sin comportamiento que pertenezca al kernel (pantalla/protocolo) o a config (validación de archivos de usuario); los tipos quedan estables y chicos.
- Serde es opt-in; los campos públicos son API deliberada; cambios rotos siguen semver en este crate.

## Manual de construcción

- Agregar archivos por dominio (`ids`, `geometry`, `color`, `attrs`, `input`, `events`, `protocol`, `error`, `version`); nunca un `utils.rs` cajón de sastre.
- Cada tipo nuevo necesita aserción de tamaño y snapshot serde si es serializable.
- Mantener `no_std + alloc` compilando en CI; sin dependencias accidentales de std/SO.
- Los DTOs wire se versionan en `protocol.rs`/`version.rs`; el manejo de campos desconocidos es explícito.

## Puertas de calidad

- `cargo test` (snapshots wire, asserts de tamaño), `cargo check --no-default-features`, fmt/clippy, cargo-deny.

## Catálogo de tipos y compatibilidad

- **IDs:** newtypes (`SessionId`, `TabId`, `PaneId`, `ScreenId`, `ImageId`, `PlacementId`, `PluginId`, `ClientId`) con generación/validación cuando hace falta; sin `u64` crudos filtrados a APIs públicas.
- **Geometría/colores/attrs:** `CellPos`/`CellSize` (chequeados), `PixelRect`/`Viewport`/`Dpi`, `Rgb8`, `ColorSpec` (`DefaultFg/DefaultBg/DefaultCursor/Indexed/Rgb`, sin resolver), `Attrs` bitflags + `UnderlineStyle` + `HyperlinkId`; los tipos de vista `Cell`/`FrameInput` quedan en kernel/render.
- **Eventos/wire:** `CoreEvent`, `SessionEvent`, `CommandBlock`/`Mark`, `DamageHint`, pedidos de política (`ClipboardRequest`, `LinkOpenRequest`, `NotificationRequest`, `ImageFileRequest`, `PasteRequest`) y sobres versionados de control/plugin/IPC.
- **Compatibilidad:** los agregados no rompen; quitar/renombrar requiere semver-major y `cargo-semver-checks`; sin tipos de SO/std/reloj ni parseo JSON/TOML acá.
