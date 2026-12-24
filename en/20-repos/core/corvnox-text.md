# corvnox-text

**Layer:** Text primitives · **Depends on:** `corvnox-types` · **Consumed by:** `corvnox-vt`, `corvnox-kernel`, hosts.

**Code layout:** [RFMT](../../40-standards/05-code-structure.md).

Current local staging is a single `libs/text` crate (`Cargo.toml`, `src/`, `tests/`); the tree below is the target repo layout.

## Structural tree

```text
corvnox-text/
├── Cargo.toml
├── Cargo.lock
├── rust-toolchain.toml
├── README.md
├── LICENSE / NOTICE
├── deny.toml
├── .github/workflows/ci.yml
├── crates/corvnox-text/
│   ├── Cargo.toml                 # no_std + alloc; deps: corvnox-types
│   ├── src/
│   │   ├── lib.rs                 # module wiring + curated re-exports
│   │   ├── utf8.rs                # incremental byte-at-a-time decoder
│   │   ├── width.rs               # scalar width predicates
│   │   ├── cluster.rs             # Cluster + ClusterTable
│   │   └── tables/{mod.rs,width.rs} # pinned sorted/disjoint width ranges
│   └── tests/{utf8.rs,width.rs,cluster.rs,sequences.rs,deterministic.rs}
├── fuzz/                          # target: fuzz_utf8, fuzz_cluster
├── benches/                       # target
└── docs/README.md
```

## What belongs where

- Incremental UTF-8 decoding across arbitrary chunks (`Utf8Decoder`, `Utf8Step`), scalar display width (`char_width`, zero-width/modifier/regional-indicator predicates), conservative cluster assembly (`Cluster`) and interning (`ClusterTable`).
- Pinned Unicode width tables and pure, deterministic helpers only.

## Contracts and boundaries

- `#![no_std]` + `alloc`, `#![forbid(unsafe_code)]`; depends only on `corvnox-types`; no `vt`, kernel, renderer, OS, clock, locale or I/O.
- Decoder preserves partial multibyte state across `feed` calls; invalid input is consumed and resets state. Callers check interrupting ASCII/controls before feeding.
- `Cluster::try_push` is conservative (combining, ZWJ, VS15/VS16, emoji modifiers, keycaps, tags, regional-indicator pairs), caps UTF-8 at 64 bytes and rejects without mutation.
- `try_intern` deduplicates by text and returns `ProtocolError`/`ErrorCode::LimitExceeded` on id exhaustion; `intern` returns `u32::MAX`.
- Non-goals: full UAX #29 segmentation, normalization, bidi, locale widths, width >2 and terminal policy.

## Construction manual

- Keep one responsibility per module (`utf8`, `width`, `cluster`, `tables`); `lib.rs` only wires modules/re-exports.
- Width tables stay pinned, sorted and disjoint; update table tests and snapshots when Unicode ranges change.
- Add fixtures per protocol-owned edge (every UTF-8 split, invalid forms, break/join rules, 64-byte cap, id exhaustion) without adding third-party dependencies.
- API changes are pre-1.0 but must be coordinated with `corvnox-vt` and kernel consumers.

## Quality gates

- `cargo fmt --all -- --check`, `cargo clippy --workspace --all-targets -- -D warnings`, `cargo test --workspace`, `cargo check --no-default-features`.
- `cargo-deny`; deterministic split/width/cluster tests; fuzz targets and generated-scalar properties are planned.
- Docs stay <=100 lines with EN/ES parity and valid relative links.
