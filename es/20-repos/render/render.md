# render

**Capa:** Renderizado y texto · **Depende de:** `corvnox-types`, vista de solo lectura del kernel · **Usado por:** apps, renderer golden del cli.

**Layout de código:** [RFMT](../../40-standards/05-code-structure.md).

## Árbol estructural

```text
render/
├── Cargo.toml
├── Cargo.lock
├── rust-toolchain.toml
├── README.md
├── LICENSE / NOTICE
├── deny.toml
├── .github/workflows/ci.yml
├── crates/
│   ├── render/              # contract + software renderer; no window/OS
│   │   ├── Cargo.toml               # deps: types, kernel view; optional? no wgpu
│   │   ├── src/
│   │   │   ├── lib.rs
│   │   │   ├── frame.rs             # FrameInput: snapshot + damage + metrics + time
│   │   │   ├── damage.rs            # dirty regions/scroll hints from kernel
│   │   │   ├── display_list.rs      # backend-neutral draw batches
│   │   │   ├── traits.rs            # Renderer, TextEngine, atlas contracts
│   │   │   ├── style.rs             # resolve ColorSpec/theme/selection/cursor layers
│   │   │   ├── options.rs           # RenderOptions: prefer_font/box_drawing/block_elements/braille
│   │   │   ├── surface/{mod.rs,pixels.rs,blend.rs} # RGB + RGBA straight-alpha paralelo
│   │   │   ├── software/{mod.rs,renderer.rs,pipeline.rs,background.rs,content.rs,decoration.rs,cursor.rs,images.rs}
│   │   │   ├── software/sprites/{mod.rs,box_drawing.rs,box_curves.rs,box_dash.rs,box_table.rs,block.rs,braille.rs,canvas.rs}
│   │   │   └── harness.rs           # offscreen scenes + golden PNG compare
│   │   └── tests/{golden_pixels.rs,damage_equivalence.rs,glyph_parity.rs}
│   ├── text-engine/         # shaping, font fallback, glyph cache interface
│   │   ├── Cargo.toml
│   │   ├── src/{lib.rs,traits.rs,fontdb.rs,fallback.rs,shaping.rs,cache.rs,metrics.rs}
│   │   ├── src/backends/{mod.rs,rustybuzz.rs,swash.rs,fontdue.rs,ab_glyph.rs}
│   │   └── tests/{fallback.rs,ligatures.rs,emoji_color.rs,metrics.rs}
│   └── gpu/          # wgpu backend; feature-gated heavy deps
│       ├── Cargo.toml
│       ├── src/{lib.rs,device.rs,surface.rs,atlas.rs,instances.rs,present.rs}
│       ├── src/pipelines/{mod.rs,bg.rs,glyph.rs,decoration.rs,image.rs,cursor.rs}
│       ├── src/shaders/{cell.wgsl,image.wgsl,decoration.wgsl}
│       └── tests/{device_loss.rs,llvmpipe_smoke.rs,gpu_parity.rs}
├── benches/{frame.rs,atlas.rs,text.rs}
└── docs/README.md
```

## Qué va en cada parte

- Contrato de renderer (`FrameInput` snapshot/damage), resolución de estilos, display lists, renderer software, harness golden.
- Superficie y sprites software: `Surface` guarda píxeles RGB más un buffer RGBA straight-alpha paralelo; la composición es source-over con cobertura straight-alpha. `RenderOptions` tiene `prefer_font` (default `false`) y los toggles `box_drawing`/`block_elements`/`braille` (default `true`) para `software/sprites`: box-drawing `U+2500..=U+257F`, block elements/shades `U+2580..=U+259F` y braille `U+2800..=U+28FF`. Por defecto los sprites activos ganan a la fuente; `prefer_font = true` prefiere el glifo de la fuente y deja sprites como fallback si no hay glifo; un rango desactivado cae al glifo de la fuente/bitmap. Sombras `░▒▓` con dithering en coordenadas globales (sin costuras), trazos de caja escalados por eje (horizontal ~2 px en celdas altas, vertical 1 px) y puntos braille con `div_ceil(2)` de alto.
- Motor de texto: descubrimiento/fallback de fuentes (fontdb/CoreText/DirectWrite), caché de shaping, interfaz de raster/atlas de glifos; ligaduras opcionales y mapeadas a celdas; text sizing OSC 66 ignorado de forma segura hasta integrarse al grid.
- Crate backend GPU: device/surface/atlas/pipelines/present con wgpu (versiones fijadas en [Stack tecnológico](../../10-architecture/07-tech-stack.md)), compositor de imágenes, recuperación de device loss.

## Contratos y fronteras

- El renderer nunca muta la pantalla ni sostiene locks del kernel durante trabajo GPU; sin ventana/winit/SO ni dependencia de sesión acá (las apps poseen ventanas).
- El renderer software es obligatorio y completo para celdas/efectos/imágenes; el backend GPU es opcional/reemplazable.
- El motor de texto no decide anchos de celda; shapea/rasteriza clusters y mapea glifos a celdas sin romper selección/copia.
- El alpha es straight-alpha por píxel: fondos de celda sin bg explícito parten en alpha 0, glifos/texto/cursor componen cobertura opaca; los sprites de cajas/bloques/braille dibujan geometría sin depender de una fuente.
- Dependencias pesadas (`wgpu` y ventanas) viven solo en `gpu`/apps; render core queda liviano.

## Manual de construcción

- Agregar un renderer implementando el trait `Renderer` en un crate nuevo; no bifurcar lógica de kernel/pantalla.
- Cada efecto/overlay debe ser reproducible en píxeles golden del software; el camino GPU compara paridad cuando CI lo permite.
- El frame input lleva viewport, vista de grid de solo lectura, tokens de paleta/tema resueltos, damage (rangos de fila, hints de scroll, full redraw), cursor, selección, overlays/marcas, vista de escena de imágenes, métricas de celda/DPI y tiempo determinista.
- Los batches cubren rects de fondo, quads de glifos (R8 tintado / glifos color RGBA), decoraciones (underline straight/double/curly/dotted/dashed + color, strike, overline), imágenes (source rect/crop, clip, z-order, alpha), cursor/overlays y scissor por viewport.
- Las cachés de shaping/atlas se indexan por fuente/features/script/dirección/generación de fallback (caché de runs cortos estilo kitty 0.49); caché de fallback por cluster; páginas de atlas shelf/guillotine/skyline con evicción que fija el frame actual; tope de memoria para emoji color; la evicción invalida damage correctamente.
- La política de present (FIFO por defecto vs baja latencia con trade-off documentado) es explícita; targets sRGB; sin GPU readbacks en hot path; device loss/surface perdida reinicializa y redibuja desde snapshot.
- Sin allocs por celda/frame; benchmark de frame/scroll/4K con método publicado.

## Puertas de calidad

- Píxeles golden (software; paridad GPU cuando se pueda), damage incremental==full redraw en cada frame, cobertura de alpha/opciones de sprites, evicción de atlas, device loss/smoke llvmpipe, benchmarks de frame con presupuestos.
