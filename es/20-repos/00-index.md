# Índice de repositorios

Corvnox Terminal está separada por capas para que cada frontera tenga dueño, contrato y manual de construcción. Los repos se listan en orden de dependencia; ver [Modelo de capas](../10-architecture/01-layer-model.md) para el grafo.

## Layout local actual (staging)

- `docs/` — este manual bilingüe de construcción (meta repo de docs).
- `kernel/` — repo kernel de un solo crate (`Cargo.toml`, `src/`, `tests/`, `docs/` en la raíz; paquete `corvnox-kernel`).
- `libs/` — workspace temporal que agrupa libs/repos futuros independientes: `libs/types/`, `libs/text/`, `libs/vt/`; cada uno con `Cargo.toml`, `src/`, `tests/`, `docs/`; docs de workspace en `libs/docs/`; pueden separarse después manteniendo nombres `corvnox-*`.
- `input/` — repo separado `corvnox-input` (`src/`, `tests/`, `docs/`), independiente del kernel.
- `cli/` — repo separado `corvnox-cli` (binario `corvnox`: replay/snapshot/parse, docs/).
- `render/` — repo separado `corvnox-render` (renderer software + PPM, docs/).
- Cada repo/carpeta anterior tiene su propio `docs/` con índice bilingüe EN/ES, especificación, build, uso y requisitos.

## Repos raíz

- [corvnox-platform](corvnox-platform.md) — abstracción PTY + adaptadores Unix/Windows/macOS, serial/replay, señales, XKB, helpers de clipboard/IME/DPI.
- [corvnox](corvnox.md) — meta repo de la organización (docs, ADRs, gobernanza, templates, CI compartido).

## Grupos

| Grupo | Repos |
|---|---|
| [core](core/00-index.md) | [corvnox-types](core/corvnox-types.md) · [corvnox-vt](core/corvnox-vt.md) · [corvnox-input](core/corvnox-input.md) · [corvnox-kernel](core/corvnox-kernel.md) |
| [render](render/00-index.md) | [corvnox-render](render/corvnox-render.md) · [corvnox-graphics](render/corvnox-graphics.md) · [corvnox-media](render/corvnox-media.md) |
| [runtime](runtime/00-index.md) | [corvnox-session](runtime/corvnox-session.md) · [corvnox-config](runtime/corvnox-config.md) · [corvnox-extensions](runtime/corvnox-extensions.md) |
| [apps](apps/00-index.md) | [corvnox-app-window](apps/corvnox-app-window.md) · [corvnox-app-console](apps/corvnox-app-console.md) · [corvnox-app-web](apps/corvnox-app-web.md) · [corvnox-cli](apps/corvnox-cli.md) |

## Template común de manual (cada repo)

1. **Propósito/capa** (primer párrafo del README + línea de licencia).
2. **Árbol estructural** por responsabilidad (carpetas/archivos; sin cajones de sastre). `src/` sigue [Estructura de código — RFMT](../40-standards/05-code-structure.md).
3. **Qué va en cada parte** (fronteras/no-objetivos; reglas de unsafe/FFI/códecs).
4. **Contratos y fronteras** (traits/mensajes/versionado; dirección de dependencias).
5. **Manual de construcción** (cómo agregar features/tests/fixtures sin romper capas).
6. **Puertas de calidad** (tests/fuzz/bench/seguridad/plataforma).

## Orden de dependencias para construir

`corvnox-types` → `corvnox-vt` → `corvnox-kernel` → `corvnox-platform` / `corvnox-render` / `corvnox-graphics` → `corvnox-config` / `corvnox-session` / `corvnox-media` / `corvnox-extensions` → apps (`app-window`, `app-console`, `app-web`, `cli`). El meta `corvnox` es independiente (solo docs/CI).

Las puertas de fase para cuándo cada repo pasa a ser no trivial están en [Roadmap](../10-architecture/05-roadmap.md).
