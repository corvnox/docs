# Estándares de código — todos los repositorios

**El layout de código es normativo:** cada `src/` sigue [RFMT](05-code-structure.md) (carpetas por responsabilidad, `mod.rs` solo wiring, sin cajones `utils.rs`/`helpers.rs`).

## Anatomía de repositorio (mínima)

```text
<repo>/
  Cargo.toml            # paquete único O workspace con members
  Cargo.lock            # commiteado (binarios/apps; librerías según política)
  rust-toolchain.toml   # toolchain fijada; MSRV declarada en Cargo.toml
  README.md             # propósito, capa, deps, build/test, línea de licencia
  LICENSE / NOTICE      # según ADR-0003; cabeceras SPDX en archivos
  deny.toml             # política de licencias/duplicados/advisories
  src/...               # repo de un crate (layout RFMT dentro de src)
  tests/                # integración/golden (repo de un crate)
  O (workspace multi-crate, p. ej. libs temporal)
  crates/<member>/src/  # directorio de miembro corto; nunca con prefijo corvnox-
  <member>/Cargo.toml   # el nombre de paquete queda con namespace (corvnox-*)
  <member>/tests/       # unit/integración/golden
  <member>/benches/     # cuando sea sensible a rendimiento
  docs/                 # docs de módulo/ADRs si no van en el meta repo docs
  .github/workflows/ci.yml # llama al workflow reutilizable del meta repo docs
```

Reglas: preferir un crate raíz único (`src/`) salvo que hagan falta varios crates publicables/con frontera (kernel, input, cli, render, platform y session son de un solo crate); los directorios de members multi-crate son cortos (`crates/<name>` o `<name>`) y nunca llevan `corvnox-`; los nombres de paquete mantienen namespace (`corvnox-*`). Un propósito/límite claro por crate (los módulos internos siguen RFMT); sin dependencias cíclicas; `#![forbid(unsafe_code)]` salvo módulos de backend de plataforma (`platform/src/unix/`, etc.) y la parte FFI de extensions, cada uno con `// SAFETY:`; superficie `pub` mínima; sin re-exports glob en el núcleo; errores tipados.

## Reglas Rust

- Edición 2024; toolchain fijada; MSRV probada en CI; lints de workspace: `clippy::all`, `pedantic` seleccionado, `unwrap_used`/`expect_used`/`panic` denegados en core/kernel/parser/decoders/plugin host/IPC.
- Sin pánicos con entrada no confiable: aritmética chequeada, `get`, `try_from`, límites explícitos. `unwrap` solo en tests/scripts de build/ejemplos justificados.
- Modelo de errores: `thiserror` en librerías, `anyhow` solo en binarios; errores con ruta/contexto; no tragar errores en silencio; errores de protocolo son valores, no pánicos.
- Async: no en el núcleo; `tokio` solo en bordes de daemon/IPC/media/plugin-host; canales acotados; sin locks cruzando `.await`; cancelación/backpressure en todos lados.
- `unsafe`: solo en `corvnox-platform` y FFI de `corvnox-extensions`; cada bloque `// SAFETY:` con invariantes; Miri/ASan/UBSan cuando sea posible; sin `unsafe` en crates core.
- Dependencias: mínimas, justificadas en el PR; fijar exactas las pesadas/inestables; `cargo-deny`/audit; sin duplicar versiones mayores sin ADR; codecs/media/plugins/plataformas opcionales con feature-gate en crates separados; allowlist de licencias.
- Sin estado global oculto: reloj, aleatoriedad, env, fs y red se inyectan por traits; tests deterministas.
- Documentación de API pública (`missing_docs` en librerías), ejemplos compilan, `cargo doc` limpio; sin emojis en fuente/docs salvo pedido.

## Convenciones por tipo de repo

- **Kernel/VT:** parser acotado, handlers de protocolo registrados por tabla; sin tipos de graphics/SO/render; tests golden con cortes de chunk; property tests de reflow/damage/selección.
- **Render:** traits de contrato; fallback software; backend GPU detrás de feature/repo; sin mutar pantalla; tests golden de píxeles y equivalencia de damage.
- **Graphics/media:** decoders streaming/limitados antes de asignar; fuera del hilo de UI; objetos de cuota/política explícitos; fixtures hostiles y fuzz targets.
- **Platform/extensions:** solo SO/FFI; bróker de capacidades; sin autoridad ambiental; tests de denegación/timeout/crash.
- **Apps:** único lugar con UI del SO/ventana/GPU/KMS; lógica de negocio en librerías; tests de arranque/latencia.

## Commits, PRs, docs

- Commits convencionales (`feat(scope):`, `fix(scope):`, `docs:`, `refactor:`, `test:`, `chore:`) o equivalente de la org; imperativo, explicar el porqué.
- El PR debe declarar: problema, cambio, capa/repo afectado, tests corridos, evidencia de rendimiento (si aplica), impacto de seguridad (si toca entrada/clipboard/archivos/plugins/IPC), docs actualizadas.
- Sin refactors no relacionados; sin archivos generados commiteados salvo requeridos (lockfile, bindings generados con script); sin secretos.
- ADRs para decisiones de arquitectura en el repo `corvnox` (template); enlazar ADR en el PR; actualizar docs bilingües afectadas (`docs/en`, `docs/es`) en el mismo PR.
- Checklist de review: límites/dirección, cotas/pánicos, Unicode/ancho, reset de modos de entrada, cuotas/políticas, errores, tests, rendimiento, docs, cabeceras de licencia.

## Definición de terminado

Compila en todas las plataformas objetivo en CI; fmt/clippy/test/deny/deps pasan; el comportamiento nuevo tiene tests (unit + golden/fixture/fuzz según corresponda); compuertas de seguridad/rendimiento revisadas; docs (README/comentarios/ADRs) actualizadas; sin `TODO` sin issue asociado.

## Tooling y política de versiones

Los checks obligatorios, puertas de release y reglas de SemVer/compatibilidad viven en [Gobernanza](04-governance.md); las versiones fijadas de crates y herramientas están en [Stack tecnológico](../10-architecture/07-tech-stack.md); los harnesses de test y comandos de validación están en [Testing](03-testing.md).
