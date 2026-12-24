# corvnox-media

**Layer:** Pluggable image/video/audio media plane · **Depends on:** `corvnox-types`, `corvnox-graphics`; optional codec backends · **Consumed by:** session/daemon/app hosts and renderer surfaces.

**Code layout:** [RFMT](../../40-standards/05-code-structure.md).

## Structural tree

```text
corvnox-media/
├── Cargo.toml
├── Cargo.lock
├── rust-toolchain.toml
├── README.md
├── LICENSE / NOTICE
├── deny.toml
├── .github/workflows/ci.yml
├── crates/corvnox-media/
│   ├── Cargo.toml                   # deps: types, graphics; optional image/ffmpeg/cpal
│   ├── src/
│   │   ├── lib.rs
│   │   ├── traits.rs                # MediaRenderer, MediaSession, MediaSurface, MediaFrame
│   │   ├── source.rs                # file/bytes sources + user consent hooks
│   │   ├── caps.rs                  # codec/dim/fps/hw capabilities
│   │   ├── policy.rs                # duration/bitrate/dim/frame/network-off limits
│   │   ├── scheduler.rs             # media clock, drop late frames, pause hidden
│   │   ├── transport/{mod.rs,frame.rs,kitty_anim.rs,sixel.rs,iterm.rs,halfblock.rs}
│   │   ├── backends/{mod.rs,images.rs,ffmpeg.rs,process.rs}
│   │   ├── audio.rs                 # optional cpal; off by default
│   │   └── sandbox.rs               # out-of-process decoder policy/supervision
│   └── tests/{images_preview.rs,fallback.rs,frame_pacing.rs,hostile_media.rs,controls.rs}
├── fuzz/fuzz_media_container.rs
├── benches/{decode.rs,transport.rs}
└── docs/README.md
```

## What belongs where

- Media abstraction (`MediaRenderer`/`MediaSession`/`MediaSurface`), local decode pipeline, frame scheduler, protocol transport fallbacks (Kitty animation, Sixel, iTerm2, half-block), audio optional.
- Backends: built-in image/GIF/APNG preview; optional FFmpeg feature; out-of-process decoder supervision; sandbox/policy hooks.

## Contracts and boundaries

- No terminal protocol is invented here; inner-app media uses existing image protocols/transport fallback, local media renders via host surface handles without PTY serialization.
- No network/DRM/auto-download by default; file access via user consent; FFmpeg feature-gated, sandboxed/out-of-process, license reviewed.
- Audio off by default; pause when hidden/occluded; reduced motion forces static/disabled; caps on file size/duration/resolution/bitrate/frames.
- No core/kernel/render/window imports; frame transport produces graphics descriptors/events, host chooses actual surface.

## Construction manual

- Add a media backend behind the `MediaRenderer` trait; never add codec code to kernel/graphics core.
- Decode at display resolution, skip late frames, keep bounded frame queues, decode off the UI thread and keep no per-frame allocations. CPU decode comes first; optional hardware acceleration via OS APIs (VA-API/NVDEC, VideoToolbox, Media Foundation/DXVA) later; convert YUV->RGB in a shader where possible. The media clock is the master (audio master when audio is active).
- Transport ladder: local `MediaSurface` handle (GPU/software texture, no PTY serialization) -> Kitty animation/frames -> Sixel frames -> iTerm2 stills -> half-block Unicode -> static thumbnail/alt text; never promise HD video over PTY/SSH/tmux.
- Backends: built-in image/GIF/APNG preview via image/png/zune crates; FFmpeg feature-gated or an external process with sandbox (Landlock/seccomp/AppContainer/seatbelt) and version/codec/license review; sources are file/bytes with consent.
- Audio (optional, off by default): `cpal`/OS audio backend, volume/mute, audio clock as media master, pause/duck when hidden, device loss; no audio in console/serial; subtitles use only a safe subset (sanitize ASS/SSA).
- Lifecycle: pause when a pane is hidden/occluded, honor reduced motion, define stop/seek/cancel semantics and clean decoder termination. Hostile inputs (zip-bomb GIF, huge dims/duration, malformed containers, subtitle escapes, SSRF URLs) get fixtures/fuzz/sandbox tests.
- Measure CPU/GPU/bandwidth/fps per transport and record budgets.

## Quality gates

- Local image/GIF/APNG preview, controls/fallback tests, hostile media fixtures, fuzz, frame-pacing/perf benches; FFmpeg optional build tested when enabled.
