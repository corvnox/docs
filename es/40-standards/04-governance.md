# Gobernanza, releases y contribución

## Propiedad de repositorios y política de dependencias

- Regla de nombres: los repos viven en la org `corvnox` con nombres de una sola palabra (`kernel`, `input`, `cli`, `render`, `platform`, `session`, `libs`, `docs`; futuros `types`, `text`, `vt`, `window`, `console`, `web`, `gpu`, ...), nunca `corvnox-*`, `app-*` ni compuestos `*-gpu`. Los directorios de crates bajo `crates/` tampoco llevan el prefijo; los repos de un solo crate mantienen `Cargo.toml` + `src/` en la raíz. `corvnox-*` queda reservado para nombres de paquetes Cargo e imports.
- Cada repo tiene owner/CODEOWNERS con nombre. `docs` (meta) es dueño de docs, proceso ADR, templates y CI reutilizable. Cambios en aristas públicas de dependencias o capa requieren ADR.
- La dirección de dependencias y el confinamiento de `unsafe` se imponen en CI, no solo por convención. Agregar un repo nuevo requiere: propósito, capa, owner, README con manual, CI que llame al workflow de la org, licencia/notice, lista de dependencias.
- El CI compartido/workflows reutilizables viven en `docs` (meta); el workflow de cada repo los llama y fija actions por commit SHA.

## Checks CI obligatorios (branch protection en cada repo)

1. `fmt --check`, `clippy --all-targets -- -D warnings` (workspace/features según config).
2. `cargo test` (unit/golden/integración relevante al crate) + matriz de compilación por plataforma.
3. `cargo deny check` (licencias/advisories/fuentes/duplicados) y `cargo audit`.
4. Chequeo de dirección de dependencias + confinamiento de unsafe + patrones prohibidos.
5. Chequeo de docs/links (docs bilingües en `corvnox`); escaneo de secretos (`gitleaks`/similar).
6. Para kernel/VT/render/graphics/platform/extensions/apps: sus tests específicos golden/fuzz-smoke/benchmark/seguridad del manual del repo.
7. Al menos una aprobación de review; aprobación de CODEOWNERS para cambios de frontera/seguridad; sin force-push a main; historial lineal/squash o merge queue según repo.

## Versionado y releases

- Las librerías públicas siguen SemVer; los plugins host usan API versión N/N-1; esquemas wire/IPC y manifests de plugins llevan versión explícita; el esquema de config tiene migraciones.
- Releases: nightly/rolling para apps (`window`, `console`, `web`, `cli`), semver estable para librerías/crates/plugins; tags `vX.Y.Z`; notas con cambios, problemas conocidos, sección de seguridad, resumen de conformidad/benchmarks y matriz de features/plataformas.
- Artefactos: checksums, firmas, SBOM, instrucciones de build reproducible, archivos NOTICE/licencia; nunca publicar binarios sin firma ni checksums.
- Cambios rotos: ventana de deprecación de al menos un minor; ADR/notas de upgrade; tests de compatibilidad para plugins antiguos/archivos de config.
- Seguridad: contacto de divulgación privada en `SECURITY.md`, objetivo de divulgación coordinada de 90 días, advisories + backports para releases soportadas, crédito; los fixes de seguridad no esperan al tren de features.

## Proceso ADR

- Template en `corvnox/adr/0000-template.md`; numeración secuencial (`ADR-0001`...), estado proposed/accepted/superseded/rejected; contexto, decisión, consecuencias, alternativas, evidencia.
- Necesarios para: límites de repos/capas, elección de parser/engine, representación de storage/grid, stack renderer/GPU, formato de config, runtime/capacidades de plugins, alcance IPC/agentes, licencia, orden de plataformas, defaults de seguridad, promesas de soporte de protocolos.
- ADRs y docs bilingües se actualizan en el mismo PR que el cambio; los ADRs rechazados quedan en el historial.

## Contribución

- `CONTRIBUTING.md` en cada repo (o link a la org): setup, comandos build/test, estándares de código, template de PR, expectativas de review, dónde preguntar, código de conducta.
- PRs chicos y enfocados; tests y docs con cambios de comportamiento; sin refactors no relacionados; sin ruido generado; sin secretos; seguir `40-standards/01-coding-standards.md`.
- Contribuyentes con DCO sign-off (o CLA si la licencia elegida lo requiere para excepciones). Contribuyentes nuevos reciben issues etiquetados y mentoría.
- Traducción y docs: inglés y español se actualizan en el mismo PR; las reglas de tamaño, índices y enlaces viven en la sección de gobernanza de docs de abajo y en [docs/README.md](../../README.md).

## Registro de decisiones de este repo

- **Licencia:** ADR-0003 aceptado (`00-foundations/03-licensing.md`): GPL-3.0-or-later para código, CC BY-SA 4.0 para docs; GPL permite uso comercial.
- **Nombre de producto:** `Corvnox Terminal` es nombre de trabajo; renombrar por ADR antes del primer release si hace falta.
- **Significado de kernel:** núcleo mínimo de terminal (`corvnox-kernel`), no kernel de SO.

## Gobernanza de documentación y checklist de repo nuevo

- Las reglas de navegación de docs viven en [docs/README.md](../../README.md): el README raíz y [docs/README.md](../../README.md) enlazan solo a subíndices de sección, cada subíndice enlaza todos los docs de su área, los índices de grupo enlazan cada manual de repo y ningún doc queda huérfano.
- `scripts/check-docs.py` (planificado en `corvnox`) correrá en CI y hará cumplir esas reglas (<=100 líneas, paridad EN/ES, links locales, cobertura de índices, sin archivos sueltos). Agregar/renombrar/quitar un doc actualiza el subíndice correspondiente en el mismo PR.
- Checklist de repositorio nuevo: propósito/capa/owner en governance/repos.md, README siguiendo el template del manual, árbol estructural (sin archivos cajón de sastre), workspace `Cargo.toml` + deps fijadas, LICENSE/NOTICE + cabeceras SPDX (ADR-0003: código GPL-3.0-or-later, docs CC BY-SA 4.0), `deny.toml`, `.github/workflows/ci.yml` llamando al workflow compartido fijado por SHA, CODEOWNERS, branch protection con checks obligatorios, tests/fuzz smoke iniciales y docs.
- ADRs obligatorios antes/en fase 0: ADR-0001 límites repo/workspace; ADR-0002 parser/engine (`vte`/`libghostty-vt`/propio); ADR-0003 licencia; ADR-0004 stack renderer/GPU; ADR-0005 formatos config/hot reload; ADR-0006 runtime/capacidades de plugins; ADR-0007 alcance IPC/agentes; ADR-0008 alcance media/video; ADR-0009 orden plataformas/consola; ADR-0010 defaults de seguridad.

## Empaquetado de release, accesibilidad y localización

- **Empaquetado:** paquetes Linux (paquetes de distro, AppImage; Flatpak con notas de limitaciones de sandbox/PTY/GPU/DRM/consola), bundle `.app`/notarización/hardened runtime en macOS, MSIX/winget en Windows; binarios CLI más man pages/completions de shell; desktop entries/metadata; el host de consola incluye unidades/scripts systemd y se instala explícitamente (no auto-habilitar en hardware desconocido).
- **Updates/privacidad:** actualizaciones opt-in, firmadas y verificables; sin reemplazo silencioso de binarios; telemetría/crash reporting apagados por defecto y opt-in explícito con redacción; los docs describen el comportamiento de red; SBOM/NOTICE/licencias se incluyen con los artefactos.
- **Accesibilidad:** toda interacción alcanzable por teclado; AT-SPI (Linux), UI Automation (Windows), NSAccessibility (macOS), espejo DOM/ARIA (web); alto contraste, reduced motion/transparency, señales color-blind-safe; acceso de lector de pantalla al texto/scrollback/bloques de comando; accesibilidad de serial/consola considerada donde sea viable; checker de contraste en CI.
- **Localización:** strings de UI externalizados (recursos estilo fluent/gettext), formato locale-aware, paridad de docs EN/ES; el manejo Unicode/bidi del contenido de terminal es separado de la localización de UI; mensajes/notificaciones de shell-integration localizables con fallback seguro a ASCII en consolas seriales/limitadas.
- **Higiene de repo:** sin artefactos de build generados ni secretos en git; lockfiles commiteados para binarios/apps; tags de release firmados/anotados según política del repo; changelog/notas de release curados (no volcado crudo de commits).

## Despliegue de CI

Los repositorios iniciales incluyen solo un workflow mínimo con los checks locales (`fmt`, `clippy`, `test`). Los checks obligatorios, branch protection, `cargo deny`/audit, fuzzing, benchmarks y la matriz multiplataforma completa se habilitarán en una etapa posterior cuando el proyecto esté más consolidado, para no bloquear el desarrollo inicial. Correr los checks locales documentados antes de cada push.
