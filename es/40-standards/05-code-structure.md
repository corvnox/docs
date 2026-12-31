# RFMT — Árbol Modular por Responsabilidad (estándar de estructura de código)

**Nombre del estándar:** **Responsibility-First Modular Tree (RFMT)** — Árbol Modular por Responsabilidad. **Normativo para cada repo y crate de Corvnox.** Aplica a `src/` (librerías, binarios, crates de plataforma/FFI, plugins). El path debe revelar la responsabilidad; cada archivo `.rs` escrito a mano queda en **<=100 líneas**; dividir es mecánico y recursivo, no una reescritura posterior. El modelo es similar a `xfetch-cli/xfetch` (`main`): archivos pequeños, carpetas profundas por responsabilidad y `mod.rs` usados solo para imports/exports formales y wiring de módulos.

## Gramática

```text
src/
├── lib.rs / main.rs          # entrada solo: mod/use/pub use; <=100 líneas; sin lógica
├── <responsabilidad>.rs      # solo si es cohesivo y <=100 líneas; si no, promover a carpeta
├── <responsabilidad>/        # primer nivel = una responsabilidad (parser, screen, protocol...)
│   ├── mod.rs                # solo wiring: mod/use/pub use/cfg; objetivo <=30, siempre <=100
│   ├── <archivo>.rs          # una parte coherente; estrictamente <=100 líneas
│   ├── <subresponsabilidad>/ # se crea si un archivo supera 100 líneas o mezcla temas
│   │   ├── mod.rs            # solo wiring/exports
│   │   ├── <archivo>.rs      # parte específica; <=100 líneas
│   │   └── <subsubresponsabilidad>/ # repetir mientras algún archivo supere 100 líneas
│   │       ├── mod.rs
│   │       └── <especifico>.rs
│   └── ...
└── <responsabilidad>/...
```

## Reglas centrales

1. **Límite estricto de 100 líneas.** Todo `.rs` escrito a mano (`lib.rs`, `main.rs`, `mod.rs`, tests y archivos hoja) debe tener **<=100 líneas**. Una responsabilidad de un solo archivo puede quedar como `src/<responsabilidad>.rs` solo mientras sea un concepto cohesivo y <=100 líneas; si no, crear la carpeta de inmediato. No hay margen de "un poco más" ni objetivo de 200/300 líneas.
2. **`mod.rs` es solo wiring.** Puede contener `mod`, `pub mod`, `use`, `pub use` y atributos `#[cfg]` para hijos/re-exports; sin tipos, funciones, constantes ni comportamiento. Objetivo <=30 líneas y siempre <=100. Una sola convención en todos lados: `carpeta/mod.rs` + hermanos (nunca mezclar `carpeta.rs` con `carpeta/` en el mismo crate).
3. **Split al llegar a 100 líneas:** mover `<archivo>.rs` a `<nombre_archivo>/{mod.rs, <parte>.rs, ...}` agrupado por responsabilidad. Si algún archivo resultante sigue superando 100 líneas, dividirlo de nuevo en una subcarpeta con su propio `mod.rs` y archivos parte; repetir recursivamente hasta que todos queden <=100. Nunca resolverlo solo comprimiendo formato ni mezclando partes no relacionadas.
4. **Recursión de la misma gramática:** `<responsabilidad>/<subresponsabilidad>/<subsubresponsabilidad>/.../especifico.rs`. Una carpeta con muchos archivos o temas mezclados debe ganar subcarpetas por nombre/responsabilidad (`screen/reflow/wide/break.rs`); parar solo cuando cada archivo es una cosa coherente, <=100 líneas, y el path se lee como una frase.
5. **Dividir por significado, no solo por líneas.** Ejemplos: `screen/reflow.rs` (wrap + join de scrollback + reporte de damage) -> `screen/reflow/{mod.rs, wrap.rs, scrollback.rs, damage.rs}`; `graphics/kitty.rs` (control + transmit + animation) -> `graphics/kitty/{mod.rs, control.rs, transmit.rs, animation.rs}`. Dividir antes de 100 líneas si ya aparecen dos razones de cambio.
6. **Los archivos se nombran por su responsabilidad**, no por su tipo: `dirty.rs`, `wrap.rs`, `underline.rs`, `osc.rs`, `kitty.rs`, `sgr.rs` — nunca `utils.rs`, `helpers.rs`, `common.rs`, `misc.rs`, `impl.rs`, `manager.rs`, `stuff.rs`.
7. **Sin módulos cajón de sastre.** El código compartido recibe un concepto con nombre (`style.rs`, `metrics.rs`) o se mueve a la responsabilidad inferior (`corvnox-types`); evitar dependencias circulares entre archivos hermanos.
8. **Dependencias de módulos en una dirección.** Los módulos dependen de conceptos inferiores/pares de la capa, nunca hacia arriba (kernel no debe importar helpers de protocolo/render orientados a pantalla); `lib.rs` re-exporta solo la API pública prevista.
9. **Visibilidad deliberada:** privado por defecto, `pub(super)`/`pub(crate)` al cruzar una frontera, `pub` solo para exports documentados como API. Sin `pub use *` ni globs tipo `prelude`; las listas de re-export son explícitas en `mod.rs`/`lib.rs`.
10. **Los tests siguen la misma responsabilidad y el límite de 100 líneas.** Tests unitarios privados chicos pueden quedar detrás de `#[cfg(test)] mod tests`; si el archivo o módulo de tests supera 100 líneas, moverlos a `tests/` como archivos/subcarpetas divididos por responsabilidad (integración/golden; `tests/fixtures/` o `fixtures/` a nivel repo para datos compartidos) o `benches/`/`fuzz/`, también <=100 líneas por `.rs`; nunca ocultar lógica de negocio en tests.
11. **Plataforma/unsafe/FFI:** el código específico de SO vive en crates `platform-*`/`ffi/` o en archivos/carpetas específicos de SO en bordes de adaptador/host (`linux.rs`, `unix/`, `windows/`, `macos/`); `unsafe` solo se permite en crates de plataforma/FFI, con `// SAFETY:` por bloque y tests; sin `unsafe` en crates core. Los backends con feature viven en su carpeta/archivo propio, no en ramas `cfg` inline en lógica no relacionada.
12. **Los puntos de entrada quedan delgados:** `main.rs`/`lib.rs` solo parsean/conectan/lanzan y quedan <=100 líneas; el manejo de argumentos/comandos vive en `commands/<comando>.rs` (o `cli/`), la config en `config/`, el estado de app en `app/`.

## Nombres de archivos y módulos

- Carpetas/archivos en `snake_case`, sustantivos singulares para conceptos (`parser`, `screen`, `cursor`, `selection`, `theme`), verbos solo para módulos de acción (`normalize`, `encode`, `parse`); tests `*_tests.rs` o bajo `tests/`; fixtures bajo `tests/fixtures/`.
- Cada módulo/carpeta público tiene doc comment o doc a nivel README explicando su única responsabilidad y sus no-objetivos.
- Un módulo que solo guarda tipos está bien (`types.rs`/`model.rs` dentro de una responsabilidad); un crate de tipos para todo el repo es `corvnox-types`, no un cajón de sastre.

## Protocolo de refactor

- Los PRs solo-estructura mueven código, actualizan imports/re-exports y tests; **sin cambios de comportamiento** en el mismo PR. Agregar tests antes del movimiento si no había.
- Preservar API pública vía re-exports explícitos en `mod.rs`/`lib.rs`; correr `cargo semver-checks` en librerías públicas.
- Código generado, espejos FFI y código vendorizado son las únicas excepciones; necesitan nota en el README del repo/PR y ADR si es permanente, y quedan fuera de módulos escritos a mano. Los archivos escritos a mano no tienen excepción al límite de 100 líneas.
- Cualquier archivo >100 líneas es un hallazgo bloqueante de review. Una carpeta con >~10 archivos no relacionados es un nivel de subresponsabilidad faltante.

## Checklist de review (PRs que tocan `src/`)

- Ningún `.rs` escrito a mano supera 100 líneas; los puntos de entrada y `mod.rs` son solo wiring/imports/exports.
- Los archivos >100 líneas o con temas mezclados se dividieron en `<nombre>/` y recursivamente en subcarpetas de subresponsabilidad con `mod.rs` por nivel.
- Los nombres de archivo predicen su contenido; sin cajones `utils.rs`/`helpers.rs`/`common.rs`/`misc.rs`.
- Visibilidad mínima, re-exports explícitos, imports en una dirección y sin `unsafe` fuera de plataforma/FFI.
- Tests/fixtures viven con la responsabilidad (también se dividen si superan 100 líneas); los doc comments del módulo explican límites y no-objetivos.
