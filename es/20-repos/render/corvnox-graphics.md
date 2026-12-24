# corvnox-graphics

**Capa:** Protocolos gráficos de terminal · **Depende de:** `corvnox-types` · **Usado por:** escena del renderer, media, host de session/daemon; el kernel reenvía payloads/descriptores crudos vía eventos de `types`.

**Layout de código:** [RFMT](../../40-standards/05-code-structure.md).

## Árbol estructural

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

## Qué va en cada parte

- Image store con cuotas/LRU, modelo de placements, descriptores de escena para el renderer; decodificadores iTerm2 OSC 1337, Sixel, Kitty graphics (transmit/place/delete/query/animación/compose/placeholders/placements relativos), ReGIS/Tek opcional.
- Seguridad de entrada hostil/streaming: decode acotado, dimensiones antes de asignar, validación zlib/base64, hooks de política para archivo/temp/shm, limpieza/evicción.

## Contratos y fronteras

- Sin renderer/ventana/SO; el decode corre fuera de hilos de UI/parser vía callback del host; sin acceso directo a filesystem/red sin política de la sesión.
- Sin mutación de pantalla; devuelve recursos/placements/errores al kernel/sesión/renderer.
- Media de archivo (`t=f/t=t/s`) restringida a directorios temporales propios de la terminal; transmisión directa preferida; shared memory apagada salvo habilitación explícita.
- Los decodificadores PNG/Sixel/Kitty nunca confían en dimensiones/frames; las cuotas son explícitas, configurables y testeadas.

## Manual de construcción

- Agregar módulos de protocolo junto a `sixel/`, `kitty/`, `iterm/`; mantener store/placement compartidos; nunca poner lógica de protocolo en el parser del kernel.
- La animación es basada en tiempo en el renderer con límites de frames/bytes y hooks de pausa al ocultar.
- Cada decoder tiene fuzz target + fixtures hostiles (dimensiones enormes, repeats, frame floods, path traversal, shm) + tests de cuotas.
- Evicción/delete/reset/alcance alt-screen testeados; sin buffers decodificados filtrados.

## Puertas de calidad

- Fixtures de protocolo/tests hostiles, fuzz limpio, tests de cuotas/evicción, benches decode/sixel/kitty; revisión de seguridad de rutas de archivo/shm.

## Cuotas y fixtures

- **Defaults iniciales de cuota (todos configurables/testeados):** 64 MiB de imágenes decodificadas/sesión, dimensión máxima 8192 px, 256 imágenes, frames acotados (p. ej. 600) y bytes totales de animación, presupuestos de tiempo/memoria de decode, topes de payload/chunk, no más del count de placements configurado; la evicción LRU quita placements y libera memoria; errores devueltos como respuestas de protocolo donde exista.
- **Fixtures/oráculos:** la gramática de protocolo y su política están en [Alcance de protocolo](../../10-architecture/06-protocol-scope.md); usar `kitten icat` (PNG/RGB/RGBA/zlib/GIF animado/placeholders/relativos), `img2sixel`/`chafa`, `imgcat`; comparar con kitty, Ghostty 1.4, Contour, Rio, WezTerm (según feature), VTE/xterm/Windows Terminal/foot para Sixel; tests de passthrough tmux/zellij/SSH.
