# Índice de repositorios


Corvnox Terminal está separada por capas para que cada frontera tenga dueño, contrato y manual de construcción. Los repos se listan en orden de dependencia; ver [Modelo de capas](../10-architecture/01-layer-model.md) para el grafo.

## Nombres

- Los repositorios viven en la organización `corvnox` y usan **nombres de una sola palabra sin el prefijo de la organización ni compuestos con guion**: `docs`, `libs`, `kernel`, `input`, `cli`, `render`, `platform`, `session` (y futuros repos `types`, `text`, `vt`, `window`, `console`, `web`, `gpu`, ...). Nunca se nombra un repo `corvnox-*`, `app-*` ni `*-gpu`.
- Un repo de un solo crate mantiene `Cargo.toml`, `src/` y `tests/` en la raíz. Un workspace multi-crate usa directorios cortos (`crates/<name>` o `<name>/` en la raíz del workspace, como `types/`, `text/`, `vt/` en el workspace temporal `libs`); los directorios de crates nunca llevan `corvnox-`.
- `libs` sigue siendo un workspace temporal por ahora; a largo plazo cada librería será su propio repo con su `src/` en la raíz.
- `corvnox-*` queda reservado para nombres de paquetes Cargo e imports (`corvnox-kernel`, `corvnox_pty`) salvo decisión separada de renombrar paquetes; directorios y repositorios nunca lo usan.

## Layout local actual (staging)

- `docs/` — este manual bilingüe de construcción (meta repo de docs).
- `kernel/` — repo kernel de un solo crate (`Cargo.toml`, `src/`, `tests/`, `docs/` en la raíz; paquete `corvnox-kernel`).
- `libs/` — workspace temporal que agrupa librerías que pueden separarse en repos independientes: `libs/types/`, `libs/text/`, `libs/vt/`; cada una con `Cargo.toml`, `src/`, `tests/`, `docs/`; docs de workspace en `libs/docs/`; mantienen nombres `corvnox-*`; a largo plazo cada librería será su propio repo con `src/` en la raíz.
- `input/` — repo `input` (paquete `corvnox-input`; `src/`, `tests/`, `docs/`), independiente del kernel.
- `cli/` — repo `cli` (paquete `corvnox-cli`; binario `corvnox`: replay/snapshot/parse, docs/).
- `render/` — repo `render` (paquete `corvnox-render`; renderer software + PPM, docs/).
- `platform/` — repo adaptador de SO/PTY, crate único en la raíz (paquete `corvnox-platform`; `src/pty/` contratos portables y `src/unix/` backend).
- `session/` — repo host de sesión en modo directo, crate único en la raíz (paquete `corvnox-session`; `Cargo.toml`, `src/`, `tests/`).
- `graphics/` — repo local de protocolos de imagen acotados (paquete `corvnox-graphics`; PNG/zlib/Sixel/Kitty/iTerm2, docs/, sin crates externos).
- `skins/` — repo de skins de UI intercambiables y perfiles de módulos (paquete `corvnox-skins`; macOS Terminal/iTerm2/kitty/PowerShell, docs/, sin dependencias).
- `window/` — host GUI de escritorio Linux (paquete `window`; skins, módulos, pipeline de imágenes, wgpu, docs/).
- Cada repo/carpeta anterior tiene su propio `docs/` con índice bilingüe EN/ES, especificación, build, uso y requisitos.
- Los árboles estructurales de los manuales de repo describen el layout objetivo de crate/repo; los repos tempranos pueden ser de un solo crate hasta el split.

## Repos raíz

- [platform](platform.md) — abstracción PTY + adaptadores Unix/Windows/macOS, serial/replay, señales, XKB, helpers de clipboard/IME/DPI.
- [docs](docs.md) — meta repo de la organización (este manual bilingüe; ADRs, gobernanza, templates y CI compartido objetivo).

## Grupos

| Grupo | Repos |
|---|---|
| [core](core/00-index.md) | [types](core/types.md) · [text](core/text.md) · [vt](core/vt.md) · [input](core/input.md) · [kernel](core/kernel.md) |
| [render](render/00-index.md) | [render](render/render.md) · [graphics](render/graphics.md) · [media](render/media.md) |
| [runtime](runtime/00-index.md) | [config](runtime/config.md) · [session](runtime/session.md) · [extensions](runtime/extensions.md) |
| [apps](apps/00-index.md) | [window](apps/window.md) · [console](apps/console.md) · [web](apps/web.md) · [cli](apps/cli.md) |

## Template común de manual (cada repo)

1. **Propósito/capa** (primer párrafo del README + línea de licencia).
2. **Árbol estructural** por responsabilidad (carpetas/archivos; sin cajones de sastre). `src/` sigue [Estructura de código — RFMT](../40-standards/05-code-structure.md).
3. **Qué va en cada parte** (fronteras/no-objetivos; reglas de unsafe/FFI/códecs).
4. **Contratos y fronteras** (traits/mensajes/versionado; dirección de dependencias).
5. **Manual de construcción** (cómo agregar features/tests/fixtures sin romper capas).
6. **Puertas de calidad** (tests/fuzz/bench/seguridad/plataforma).

## Orden de dependencias para construir (nombres de paquetes Cargo)

`corvnox-types` → `corvnox-text` → `corvnox-vt` → `corvnox-kernel`; `corvnox-input` (solo types) → `corvnox-platform` / `corvnox-render` / `corvnox-graphics` / `corvnox-skins` → `corvnox-config` / `corvnox-session` / `corvnox-media` / `corvnox-extensions` → apps (`window`, `console`, `web`, `cli`). El meta `docs` es independiente (solo docs/CI).

Las puertas de fase para cuándo cada repo pasa a ser no trivial están en [Roadmap](../10-architecture/05-roadmap.md). [English](../../en/20-repos/00-index.md).
