# corvnox-render

**Layer:** Rendering and text · **Depends on:** `corvnox-types`, read-only kernel view · **Consumed by:** apps, cli golden renderer.

**Code layout:** [RFMT](../../40-standards/05-code-structure.md).

## Structural tree

```text
corvnox-render/
├── Cargo.toml
├── Cargo.lock
├── rust-toolchain.toml
├── README.md
├── LICENSE / NOTICE
├── deny.toml
├── .github/workflows/ci.yml
├── crates/
│   ├── corvnox-render/              # contract + software renderer; no window/OS
│   │   ├── Cargo.toml               # deps: types, kernel view; optional? no wgpu
│   │   ├── src/
│   │   │   ├── lib.rs
│   │   │   ├── frame.rs             # FrameInput: snapshot + damage + metrics + time
│   │   │   ├── damage.rs            # dirty regions/scroll hints from kernel
│   │   │   ├── display_list.rs      # backend-neutral draw batches
│   │   │   ├── traits.rs            # Renderer, TextEngine, atlas contracts
│   │   │   ├── style.rs             # resolve ColorSpec/theme/selection/cursor layers
│   │   │   ├── software/{mod.rs,surface.rs,raster.rs,effects.rs,images.rs}
│   │   │   └── harness.rs           # offscreen scenes + golden PNG compare
│   │   └── tests/{golden_pixels.rs,damage_equivalence.rs,glyph_parity.rs}
│   ├── corvnox-text-engine/         # shaping, font fallback, glyph cache interface
│   │   ├── Cargo.toml
│   │   ├── src/{lib.rs,traits.rs,fontdb.rs,fallback.rs,shaping.rs,cache.rs,metrics.rs}
│   │   ├── src/backends/{mod.rs,rustybuzz.rs,swash.rs,fontdue.rs,ab_glyph.rs}
│   │   └── tests/{fallback.rs,ligatures.rs,emoji_color.rs,metrics.rs}
│   └── corvnox-render-gpu/          # wgpu backend; feature-gated heavy deps
│       ├── Cargo.toml
│       ├── src/{lib.rs,device.rs,surface.rs,atlas.rs,instances.rs,present.rs}
│       ├── src/pipelines/{mod.rs,bg.rs,glyph.rs,decoration.rs,image.rs,cursor.rs}
│       ├── src/shaders/{cell.wgsl,image.wgsl,decoration.wgsl}
│       └── tests/{device_loss.rs,llvmpipe_smoke.rs,gpu_parity.rs}
├── benches/{frame.rs,atlas.rs,text.rs}
└── docs/README.md
```

## What belongs where

- Renderer contract (`FrameInput` snapshot/damage), style resolution, display lists, software renderer, golden harness.
- Text engine: font discovery/fallback (fontdb/CoreText/DirectWrite), shaping cache, glyph raster/atlas interface, built-in box/block sprites; ligatures optional and mapped to cells; OSC 66 text sizing ignored safely until grid-integrated.
- GPU backend crate: wgpu device/surface/atlas/pipelines/present (pinned versions in [Tech stack](../../10-architecture/07-tech-stack.md)), image compositor, device-loss recovery.

## Contracts and boundaries

- Renderer never mutates screen or holds kernel locks during GPU work; no window/winit/OS or session dependency here (apps own windows).
- Software renderer is mandatory and feature-complete for cells/effects/images; GPU backend is optional/replaceable.
- Text engine does not decide cell widths; it shapes/rasterizes clusters and maps glyphs back to cells without breaking selection/copy.
- Heavy deps (`wgpu` and windowing) live only in `corvnox-render-gpu`/apps; core render stays light.

## Construction manual

- Add a renderer by implementing the `Renderer` trait in a new crate; do not fork kernel/screen logic.
- Every cell effect/overlay must be reproducible in software golden pixels; GPU path compares parity where CI permits.
- Frame input carries viewport, read-only grid view, resolved palette/theme tokens, damage (row ranges, scroll hints, full redraw), cursor, selection, overlays/marks, image scene view, cell metrics/DPI and deterministic time.
- Batches cover background rects, glyph quads (R8 tinted / RGBA color glyphs), decorations (underline straight/double/curly/dotted/dashed + color, strike, overline), images (source rect/crop, clip, z-order, alpha), cursor/overlays and per-viewport scissor.
- Shaping/atlas caches are keyed by font/features/script/direction/fallback generation (short-run cache like kitty 0.49); per-cluster fallback cache; atlas pages shelf/guillotine/skyline with pin-current-frame eviction; color emoji memory cap; eviction invalidates damage correctly.
- Present policy (FIFO default vs low-latency with documented trade-off) is explicit; sRGB targets; no GPU readbacks in hot path; device loss/surface lost reinitialize and redraw from snapshot.
- No per-cell/per-frame allocations; benchmark frame/scroll/4K and publish method.

## Quality gates

- Golden pixels (software; GPU parity when possible), damage incremental==full redraw every frame, atlas eviction, device loss/llvmpipe smoke, frame benchmarks with budgets.
