# corvnox-text

**Capa:** Primitivas de texto · **Depende de:** `corvnox-types` · **Usado por:** `corvnox-vt`, `corvnox-kernel`, hosts.

**Layout de código:** [RFMT](../../40-standards/05-code-structure.md).

El staging local actual es un crate único `libs/text` (`Cargo.toml`, `src/`, `tests/`); el árbol de abajo es el layout objetivo del repo.

## Árbol estructural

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
│   │   ├── lib.rs                 # wiring de módulos + re-exports curados
│   │   ├── utf8.rs                # decoder incremental byte a byte
│   │   ├── width.rs               # predicados de ancho escalar
│   │   ├── cluster.rs             # Cluster + ClusterTable
│   │   └── tables/{mod.rs,width.rs} # rangos de ancho fijados, ordenados/disjuntos
│   └── tests/{utf8.rs,width.rs,cluster.rs,sequences.rs,deterministic.rs}
├── fuzz/                          # objetivo: fuzz_utf8, fuzz_cluster
├── benches/                       # objetivo
└── docs/README.md
```

## Qué va en cada parte

- Decodificación incremental de UTF-8 entre chunks arbitrarios (`Utf8Decoder`, `Utf8Step`), ancho escalar (`char_width`, predicados de ancho cero/modificadores/indicadores regionales), ensamblado conservador de clusters (`Cluster`) e interning (`ClusterTable`).
- Tablas de ancho Unicode fijadas y helpers puros, deterministas, únicamente.

## Contratos y fronteras

- `#![no_std]` + `alloc`, `#![forbid(unsafe_code)]`; depende solo de `corvnox-types`; sin `vt`, kernel, renderer, SO, reloj, locale ni I/O.
- El decoder preserva estado multibyte parcial entre llamadas a `feed`; la entrada inválida se consume y resetea el estado. Los callers revisan ASCII/controles interruptores antes de alimentarlo.
- `Cluster::try_push` es conservador (combinantes, ZWJ, VS15/VS16, modificadores emoji, keycaps, tags, pares de indicadores regionales), limita UTF-8 a 64 bytes y rechaza sin mutar.
- `try_intern` deduplica por texto y devuelve `ProtocolError`/`ErrorCode::LimitExceeded` al agotar ids; `intern` devuelve `u32::MAX`.
- No-objetivos: segmentación UAX #29 completa, normalización, bidi, anchos por locale, ancho >2 y política de terminal.

## Manual de construcción

- Mantener una responsabilidad por módulo (`utf8`, `width`, `cluster`, `tables`); `lib.rs` solo conecta módulos/re-exports.
- Las tablas de ancho permanecen fijadas, ordenadas y disjuntas; actualizar tests de tablas y snapshots al cambiar rangos Unicode.
- Agregar fixtures por borde propio del protocolo (cada split UTF-8, formas inválidas, reglas de unión/corte, tope de 64 bytes, agotamiento de ids) sin sumar dependencias de terceros.
- Los cambios de API son pre-1.0 pero deben coordinarse con `corvnox-vt` y consumidores del kernel.

## Puertas de calidad

- `cargo fmt --all -- --check`, `cargo clippy --workspace --all-targets -- -D warnings`, `cargo test --workspace`, `cargo check --no-default-features`.
- `cargo-deny`; tests deterministas de splits/ancho/clusters; targets de fuzz y propiedades de escalares generados están planificados.
- Docs con <=100 líneas, paridad EN/ES y links relativos válidos.
