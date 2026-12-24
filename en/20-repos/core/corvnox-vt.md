# corvnox-vt

**Layer:** Protocol/text primitives · **Depends on:** `corvnox-types` · **Consumed by:** `corvnox-kernel`, `corvnox-cli`, web core.

**Code layout:** [RFMT](../../40-standards/05-code-structure.md).

## Structural tree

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

## What belongs where

- DFA parser, CSI/ESC/OSC/DCS/APC framing, bounded parameter parsing, incremental UTF-8, DEC charsets, parser limits and streaming sink callbacks.
- Unicode text policy: grapheme clusters (UAX #29; mode 2027 opt-in), width (ambiguous/CJK/emoji/VS/ZWJ/keycap/tag), combining marks, bidi levels/runs and interned cluster IDs; tables pinned to a Unicode version; `no_std + alloc` friendly.

## Contracts and boundaries

- Parser knows nothing about screens, colors, images, clipboard or kitty graphics; protocol handlers receive semantic actions/data.
- Payloads (OSC/DCS/APC) are streamed to sink callbacks or capped buffers; no unbounded allocation; unknown strings drained safely.
- No OS/render/async/clock/unsafe; depends only on `corvnox-types` and vetted Unicode tables; no image codecs.

## Construction manual

- Keep parser tables generated/checked against the VT500 state family; add tests for every sequence touched.
- Golden fixtures feed whole bytes, 1-byte chunks and random splits; final state/actions must be identical.
- Width/grapheme/bidi tables are generated from a pinned Unicode version; updates are reviewable diffs plus snapshot updates.

## Quality gates

- Golden transcript tests, fuzz targets clean, benchmarks baseline, `cargo test` incl. Unicode vectors; no panics/bounds violations.

## Parser and text implementation detail

- **States:** Paul Williams VT500 family: Ground, Escape, EscapeIntermediate, CsiEntry/CsiParam/CsiIntermediate/CsiIgnore, DcsEntry/DcsParam/DcsIntermediate/DcsPassthrough/DcsIgnore, OscString, SosPmApcString; actions Print/Execute/Csi/Esc/Hook/Put/Unhook/OscStart/OscPut/OscEnd/ApcStart/ApcPut/ApcEnd; table generated and tested.
- **Limits:** max params/subparams/digit length, clamping, OSC cap, DCS/APC streaming cap, unknown string drain, CAN/SUB/ESC abort rules; C1 behavior only outside UTF-8; no allocation in ground fast path.
- **Reference oracles:** `vte 0.15.0` (start), `libghostty-vt` (`vt-1.1.0` tag) differential, `termwiz`/`alacritty_terminal`/`vt100`/pyte/xterm/kitty/Ghostty/VTE comparisons; intentional differences tracked in `conformance-deviations.md`.
