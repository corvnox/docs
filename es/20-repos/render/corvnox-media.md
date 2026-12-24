# corvnox-media

**Capa:** Plano de media enchufable (imagen/video/audio) · **Depende de:** `corvnox-types`, `corvnox-graphics`; backends de códecs opcionales · **Usado por:** session/daemon/hosts de apps y superficies del renderer.

**Layout de código:** [RFMT](../../40-standards/05-code-structure.md).

## Árbol estructural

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

## Qué va en cada parte

- Abstracción de media (`MediaRenderer`/`MediaSession`/`MediaSurface`), pipeline de decode local, scheduler de frames, fallbacks de transporte (animación Kitty, Sixel, iTerm2, half-block), audio opcional.
- Backends: preview incorporado de imagen/GIF/APNG; FFmpeg opcional con feature; supervisión de decoders fuera de proceso; hooks de sandbox/política.

## Contratos y fronteras

- No se inventa un protocolo de terminal acá; el media de apps internas usa protocolos de imagen/transporte fallback, el media local renderiza por handles de superficie del host sin serializar por PTY.
- Sin red/DRM/auto-descarga por defecto; acceso a archivos con consentimiento; FFmpeg feature-gated, aislado/fuera de proceso, licencia revisada.
- Audio apagado por defecto; pausa al ocultar/ocluir; reduced motion fuerza estático/deshabilitado; topes de tamaño/duración/resolución/bitrate/frames.
- Sin imports de core/kernel/render/ventana; el transporte genera descriptores/eventos de graphics y el host elige la superficie real.

## Manual de construcción

- Agregar un backend de media detrás del trait `MediaRenderer`; nunca meter código de códecs en kernel/graphics core.
- Decodificar a resolución de display, descartar frames tardíos, mantener colas de frames acotadas, decodificar fuera del hilo de UI y sin allocs por frame. Decode CPU primero; aceleración por hardware opcional vía APIs del SO (VA-API/NVDEC, VideoToolbox, Media Foundation/DXVA) más adelante; convertir YUV->RGB en shader cuando se pueda. El reloj de media es el master (audio master cuando hay audio).
- Escalera de transporte: handle local `MediaSurface` (textura GPU/software, sin serializar por PTY) -> animación/frames Kitty -> frames Sixel -> stills iTerm2 -> half-block Unicode -> thumbnail/alt estático; nunca prometer video HD por PTY/SSH/tmux.
- Backends: preview incorporado de imagen/GIF/APNG vía crates image/png/zune; FFmpeg feature-gated o proceso externo con sandbox (Landlock/seccomp/AppContainer/seatbelt) y revisión de versión/códec/licencia; las fuentes son archivo/bytes con consentimiento.
- Audio (opcional, apagado por defecto): backend `cpal`/audio del SO, volumen/mute, reloj de audio como master de media, pausa/ducking al ocultar, pérdida de device; sin audio en consola/serial; subtítulos solo con subconjunto seguro (sanear ASS/SSA).
- Ciclo de vida: pausa cuando el pane está oculto/ocluido, respetar reduced motion, definir semántica de stop/seek/cancel y terminación limpia de decoders. Entradas hostiles (GIF zip-bomb, dimensiones/duración enormes, contenedores malformados, escapes en subtítulos, URLs SSRF) con fixtures/fuzz/sandbox.
- Medir CPU/GPU/bandwidth/fps por transporte y registrar presupuestos.

## Puertas de calidad

- Preview local de imagen/GIF/APNG, tests de controles/fallback, fixtures hostiles, fuzz, benches de frame pacing/rendimiento; build opcional FFmpeg probado cuando está activo.
