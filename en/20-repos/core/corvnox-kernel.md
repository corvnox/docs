# corvnox-kernel

**Layer:** Minimal trusted terminal kernel · **Depends on:** `corvnox-types`, `corvnox-text`, `corvnox-vt` · **Consumed by:** render, session/daemon, cli, web core; graphics consumes raw payloads/descriptors routed by session via `types` events.

**Code layout:** [RFMT](../../40-standards/05-code-structure.md).

Current local staging is a single root crate (`Cargo.toml`, `src/`, `tests/`); the tree below is the target workspace split.

## Structural tree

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

## What belongs where

- Screen model: cells/graphemes, attrs/colors unresolved specs, cursor, modes, margins, tabs, charsets, alternate screen, paged scrollback, reflow, selection, marks and damage.
- Protocol dispatch: SGR, CSI/ESC, OSC/OSC 133/7/8/52/5522 requests, DCS/APC handoff to decoders, device/mode queries and bounded replies.
- Input encoding lives in the separate `corvnox-input` repo ([doc](corvnox-input.md)): legacy keys, modifyOtherKeys, kitty keyboard stack/flags, mouse modes, bracketed paste, focus, IME commit text.

## Contracts and boundaries

- No OS, filesystem, network, PTY, GPU, window, async runtime, plugin runtime, clock or `unsafe`. Policy side effects are emitted as events, never executed here.
- Kernel never decodes images/media or parses config; it hands payloads to owner crates via descriptors/events.
- No direct clipboard/link/notification side effects; session/host decides with capabilities and audits. All limits configurable via `policy`.

## Construction manual

- Add protocol sequences as handler modules registered in `protocol/dispatcher.rs`; never grow parser state.
- Every screen mutation marks damage; incremental damage must equal full redraw (property tests).
- Resets (`RIS`/`DECSTR`) have an explicit matrix; alt screen, keyboard stack, sync mode and images scope are tested.
- Use checked arithmetic and bounded collections; no `unwrap`/panics; fuzz screen + inputs.
- Golden tests use chunk splits; real-app PTY matrix belongs to `corvnox-session`/CLI.

## Quality gates

- Current local suite: 27 integration test files, 114 tests (`cargo test --workspace`); golden transcripts, property tests (reflow/damage/reset), fuzz clean, benches baseline, input key matrix vs kitty reference; no dependency outside types/text/vt.

## Implementation notes

- P0 sequences, OSC/DCS/APC ownership and capability fallbacks are specified in [Protocol scope](../../10-architecture/06-protocol-scope.md); input encoding tables live in [corvnox-input](corvnox-input.md).
- Kernel invariants: unknown/malformed sequences are ignored safely; params/subparams/digits are bounded; no negative dimensions or orphan wide cells; scrollback/reflow invariants hold; every state change emits damage; resets cover keyboard stack, sync mode, mouse/paste/focus and alt screen; replies are capped and rate-limited; DECRQCRA stays off by default.
