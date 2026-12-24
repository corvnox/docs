# corvnox-types

**Layer:** Primitives · **Depends on:** no internal repo · **Consumed by:** every repo.

**Code layout:** [RFMT](../../40-standards/05-code-structure.md).

## Structural tree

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

## What belongs where

- IDs, geometry, colors, attributes, key/mouse/IME events, core/session events, versioned wire envelopes and error codes shared across repositories.
- Pure data and tiny pure helpers only: newtypes, validated constructors, conversions, bitflags, serialization derives behind features.

## Contracts and boundaries

- No I/O, OS, policy, rendering, parsing, clocks or dependencies on internal crates.
- No behavior that belongs to kernel (screen/protocol) or config (validation of user files); types stay stable and small.
- Serde is opt-in; public fields are deliberate API; breaking changes follow semver on this crate.

## Construction manual

- Add files by domain (`ids`, `geometry`, `color`, `attrs`, `input`, `events`, `protocol`, `error`, `version`); never a catch-all `utils.rs`.
- Every new type needs a size assertion and a serde snapshot if serializable.
- Keep `no_std + alloc` compiling in CI; no accidental std/OS dependency.
- Wire DTOs are versioned in `protocol.rs`/`version.rs`; unknown-field handling is explicit.

## Quality gates

- `cargo test` (wire snapshots, size asserts), `cargo check --no-default-features`, fmt/clippy, cargo-deny.

## Type catalog and compatibility

- **IDs:** newtypes (`SessionId`, `TabId`, `PaneId`, `ScreenId`, `ImageId`, `PlacementId`, `PluginId`, `ClientId`) with generation/validation where needed; no raw `u64` leaks in public APIs.
- **Geometry/colors/attrs:** `CellPos`/`CellSize` (checked), `PixelRect`/`Viewport`/`Dpi`, `Rgb8`, `ColorSpec` (`DefaultFg/DefaultBg/DefaultCursor/Indexed/Rgb`, unresolved), `Attrs` bitflags + `UnderlineStyle` + `HyperlinkId`; view types `Cell`/`FrameInput` stay in kernel/render.
- **Events/wire:** `CoreEvent`, `SessionEvent`, `CommandBlock`/`Mark`, `DamageHint`, policy requests (`ClipboardRequest`, `LinkOpenRequest`, `NotificationRequest`, `ImageFileRequest`, `PasteRequest`) and versioned control/plugin/IPC envelopes.
- **Compatibility:** additions are non-breaking; removals/renames require semver-major and `cargo-semver-checks`; no OS/std/clock types or JSON/TOML parsing here.
