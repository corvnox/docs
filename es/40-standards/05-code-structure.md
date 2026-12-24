# RFMT — Árbol Modular por Responsabilidad (estándar de estructura de código)

**Nombre del estándar:** **Responsibility-First Modular Tree (RFMT)** — Árbol Modular por Responsabilidad. **Normativo para cada repo y crate de Corvnox.** Aplica a `src/` (librerías, binarios, crates de plataforma/FFI, plugins). El path debe revelar la responsabilidad; los archivos quedan chicos; dividir es mecánico, no una reescritura posterior.

## Gramática

```text
src/
├── lib.rs / main.rs          # entrada solo: wiring de módulos + re-exports públicos; sin lógica
├── <responsabilidad>.rs     # excepción: responsabilidad única y cohesiva bajo ~100-200 líneas; promover al crecer
├── <responsabilidad>/        # primer nivel = una responsabilidad (parser, screen, protocol, input...)
│   ├── mod.rs                # índice de carpeta: declaraciones `mod` + re-exports curados; solo wiring
│   ├── <archivo>.rs          # tipos/funciones directamente relacionados a esta responsabilidad
│   ├── <subresponsabilidad>/ # se crea cuando una responsabilidad necesita su propia subdivisión
│   │   ├── mod.rs            # solo wiring
│   │   ├── <archivo>.rs      # específico de esa subresponsabilidad
│   │   └── <subsubresponsabilidad>/
│   │       ├── mod.rs
│   │       └── <especifico>.rs # la recursión sigue mientras crece la subresponsabilidad
│   └── ...
└── <responsabilidad>/...
```

## Reglas centrales

1. **El primer nivel está orientado a responsabilidad.** Las responsabilidades con varios archivos o en crecimiento son carpetas (`parser/`, `screen/`, `style/`, `protocol/`, `input/`). Una **responsabilidad de un solo archivo** puede quedar como `src/<responsabilidad>.rs` solo mientras sea un concepto cohesivo bajo ~100-200 líneas; se promueve a `<responsabilidad>/<subresponsabilidad>/...` apenas crece, gana un segundo tema o necesita split. Un crate mínimo puede tener un archivo chico en `lib.rs` (<~150 líneas).
2. **`mod.rs` es wiring, no código.** Solo declara módulos hijos y re-exports curados (objetivo <=~30 líneas); todo el comportamiento vive en archivos con nombre. Una sola convención en todos lados: `carpeta/mod.rs` + hermanos (sin mezclar estilos `carpeta.rs` + `carpeta/` en el mismo crate).
3. **Los archivos se nombran por su responsabilidad**, no por su tipo: `dirty.rs`, `wrap.rs`, `underline.rs`, `osc.rs`, `kitty.rs`, `sgr.rs` — nunca `utils.rs`, `helpers.rs`, `common.rs`, `misc.rs`, `impl.rs`, `manager.rs`, `stuff.rs`.
4. **Dividir cuando un archivo pierde foco:** si supera ~100-200 líneas, o mezcla dos razones de cambio, o tiene grupos públicos/privados no relacionados, crear `<nombre_archivo>/` como carpeta de subresponsabilidad con `mod.rs` + archivos específicos. No hay límite exacto de LOC: 100-200 es el objetivo de review; >300 requiere split o explicación en el PR; bloques repetidos de 50+ líneas con un solo tema son señal temprana de split.
5. **Recursión de la misma gramática:** `<responsabilidad>/<subresponsabilidad>/<subsubresponsabilidad>/.../especifico.rs`. Parar cuando cada archivo es una cosa coherente y el path se lee como una frase (`screen/reflow/wide/break.rs`).
6. **Dividir por significado, no solo por líneas.** Ejemplos: `screen/reflow.rs` (wrap + join de scrollback + reporte de damage) -> `screen/reflow/{mod.rs, wrap.rs, scrollback.rs, damage.rs}`; `graphics/kitty.rs` (control + transmit + animation) -> `graphics/kitty/{mod.rs, control.rs, transmit.rs, animation.rs}`.
7. **Sin módulos cajón de sastre.** El código compartido recibe un concepto con nombre (`style.rs`, `metrics.rs`) o se mueve a la responsabilidad inferior (`corvnox-types`); evitar dependencias circulares entre archivos hermanos.
8. **Dependencias de módulos en una dirección.** Los módulos dependen de conceptos inferiores/pares de la capa, nunca hacia arriba (kernel no debe importar helpers de protocolo/render orientados a pantalla); `lib.rs` re-exporta solo la API pública prevista.
9. **Visibilidad deliberada:** privado por defecto, `pub(super)`/`pub(crate)` al cruzar una frontera, `pub` solo para exports documentados como API. Sin `pub use *` ni globs tipo `prelude`; las listas de re-export son explícitas en `mod.rs`/`lib.rs`.
10. **Los tests siguen la misma responsabilidad:** tests unitarios privados chicos pueden quedar en el archivo detrás de `#[cfg(test)] mod tests`; si superan ~100-200 líneas o necesitan fixtures, mover a `tests/` (integración/golden; fixtures bajo `tests/fixtures/` o un `fixtures/` a nivel repo para datos grandes compartidos) o `benches/`/`fuzz/` con nombres descriptivos; nunca ocultar lógica de negocio en tests.
11. **Plataforma/unsafe/FFI:** el código específico de SO vive en crates `platform-*`/`ffi/` o en archivos/carpetas específicos de SO en bordes de adaptador/host (`linux.rs`, `unix/`, `windows/`, `macos/`); `unsafe` solo se permite en crates de plataforma/FFI, con `// SAFETY:` por bloque y tests; sin `unsafe` en crates core. Los backends con feature viven en su carpeta/archivo propio, no en ramas `cfg` inline en lógica no relacionada.
12. **Los puntos de entrada quedan delgados:** `main.rs`/`lib.rs` solo parsean/conectan/lanzan; el manejo de argumentos/comandos vive en `commands/<comando>.rs` (o `cli/`), la config en `config/`, el estado de app en `app/`, nunca un `main.rs` de 500 líneas.

## Nombres de archivos y módulos

- Carpetas/archivos en `snake_case`, sustantivos singulares para conceptos (`parser`, `screen`, `cursor`, `selection`, `theme`), verbos solo para módulos de acción (`normalize`, `encode`, `parse`); tests `*_tests.rs` o bajo `tests/`; fixtures bajo `tests/fixtures/`.
- Cada módulo/carpeta público tiene doc comment o doc a nivel README explicando su única responsabilidad y sus no-objetivos.
- Un módulo que solo guarda tipos está bien (`types.rs`/`model.rs` dentro de una responsabilidad); un crate de tipos para todo el repo es `corvnox-types`, no un cajón de sastre.

## Protocolo de refactor

- Los PRs solo-estructura mueven código, actualizan imports/re-exports y tests; **sin cambios de comportamiento** en el mismo PR. Agregar tests antes del movimiento si no había.
- Preservar API pública vía re-exports explícitos en `mod.rs`/`lib.rs`; correr `cargo semver-checks` en librerías públicas.
- Cualquier excepción a este estándar (código generado, espejo FFI, código vendorizado) necesita una nota corta en el README del repo/PR y, si es permanente, un ADR.
- Un archivo acercándose a 200 líneas con dos temas es un split, no un TODO. Una carpeta con >~10 archivos no relacionados es un nivel de subresponsabilidad faltante.

## Checklist de review (PRs que tocan `src/`)

- El primer nivel sigue las reglas 1-2: `lib.rs`/`main.rs` y `mod.rs` solo wiring; las responsabilidades en crecimiento son carpetas.
- Los nombres de archivo predicen su contenido; sin cajones `utils.rs`/`helpers.rs`/`common.rs`/`misc.rs`.
- Archivos pasados del umbral de split o con razones de cambio mezcladas usan `<subresponsabilidad>/` recursivamente.
- Visibilidad mínima, re-exports explícitos, imports en una dirección y sin `unsafe` fuera de plataforma/FFI.
- Tests/fixtures viven con la responsabilidad; los doc comments del módulo explican límites y no-objetivos.
