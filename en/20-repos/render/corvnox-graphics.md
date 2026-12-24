# corvnox-graphics

**Layer:** Terminal graphics protocols · **Depends on:** `corvnox-types` · **Consumed by:** renderer scene, media, session/daemon host; kernel forwards raw payloads/descriptors via `types` events.

**Code layout:** [RFMT](../../40-standards/05-code-structure.md).

## Structural tree

```text
corvnox-graphics/
├── Cargo.toml
├── Cargo.lock
├── rust-toolchain.toml
├── README.md
├── LICENSE / NOTICE
├── deny.toml
├── .github/workflows/ci.yml
├── crates/corvnox-graphics/
│   ├── Cargo.toml                   # deps: types, image/png/zune; no render/window/OS
│   ├── src/
│   │   ├── lib.rs
│   │   ├── store.rs                 # ImageStore, ImageId, LRU, byte/image quotas
│   │   ├── placement.rs             # cell/pixel/relative placement, clip, z, scroll
│   │   ├── scene.rs                 # renderer-facing scene view (no render types)
│   │   ├── policy.rs                # GraphicsPolicy: caps, protocol off switches
│   │   ├── decode/{mod.rs,png.rs,raw.rs,zlib.rs}   # bounds before allocation
│   │   ├── sixel/{mod.rs,parser.rs,raster.rs}
│   │   ├── kitty/{mod.rs,control.rs,transmit.rs,place.rs,delete.rs,query.rs,animation.rs,compose.rs,placeholder.rs}
│   │   ├── iterm/{mod.rs,file.rs,chunks.rs}
│   │   ├── regis.rs
│   │   └── tek.rs
│   └── tests/{fixtures/,sixel.rs,kitty.rs,iterm.rs,quotas.rs,eviction.rs,hostile.rs}
├── fuzz/{fuzz_sixel.rs,fuzz_kitty.rs,fuzz_iterm.rs,fuzz_png.rs}
├── benches/{decode.rs,sixel.rs,kitty.rs}
└── docs/README.md
```

## What belongs where

- Image store with quotas/LRU, placement model, renderer scene descriptors; protocol decoders for iTerm2 OSC 1337, Sixel, Kitty graphics (transmit/place/delete/query/animation/compose/placeholders/relative placements), ReGIS/Tek optional.
- Streaming/hostile-input safety: bounded decode, dimensions before allocation, zlib/base64 validation, file/temp/shm policy hooks, cleanup/eviction.

## Contracts and boundaries

- No renderer/window/OS; decoding runs off UI/parser threads via host callback; no direct filesystem/network access without policy from the session.
- No screen mutation; returns resources/placements/errors to kernel/session/renderer.
- File media (`t=f/t=t/s`) restricted to terminal-owned temp dirs; direct transmission preferred; shared memory disabled unless explicitly enabled.
- PNG/Sixel/Kitty decoders never trust dimensions/frames; quotas are explicit, configurable and tested.

## Construction manual

- Add protocol modules next to `sixel/`, `kitty/`, `iterm/`; keep store/placement shared; never put protocol logic in kernel parser.
- Animation is time-based in renderer with frame/byte limits and pause-when-hidden hooks.
- Every decoder has fuzz target + hostile fixtures (huge dims, repeats, frame floods, path traversal, shm) + quota tests.
- Memory eviction/delete/reset/alt-screen scope tested; no leaked decoded buffers.

## Quality gates

- Protocol fixtures/hostile tests, fuzz clean, quotas/eviction tests, benches decode/sixel/kitty; security review of file/shm paths.

## Quotas and fixtures

- **Initial quota defaults (all configurable/tested):** 64 MiB decoded images/session, max dimension 8192 px, 256 images, bounded frames (e.g. 600) and total animation bytes, decode time/memory budgets, payload/chunk caps, no more than the configured placement count; LRU eviction removes placements and frees memory; errors returned as protocol responses where defined.
- **Fixtures/oracles:** protocol grammar and policy live in [Protocol scope](../../10-architecture/06-protocol-scope.md); use `kitten icat` (PNG/RGB/RGBA/zlib/animated GIF/placeholders/relative), `img2sixel`/`chafa`, `imgcat`; compare with kitty, Ghostty 1.4, Contour, Rio, WezTerm (feature-dependent), VTE/xterm/Windows Terminal/foot for Sixel; tmux/zellij/SSH passthrough tests.
