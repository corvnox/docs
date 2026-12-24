# Grupo de repos — core

Archivos en esta carpeta, en orden de build. Cada repo sigue el template común de `../00-index.md`.

- [corvnox-types](corvnox-types.md) — Primitivas: IDs, geometría, colores, attrs, eventos, DTOs wire.
- [corvnox-input](corvnox-input.md) — Codificación determinista de entrada: teclado legado, modifyOtherKeys, teclado Kitty, mouse, pegado, foco, commits IME.
- [corvnox-vt](corvnox-vt.md) — Parser VT streaming DFA + política de texto/Unicode (grafemas, ancho, bidi).
- [corvnox-kernel](corvnox-kernel.md) — Kernel mínimo confiable de terminal: pantalla/grid/scrollback/reflow/damage + crate de codificación de entrada.

Volver: [índice de repos](../00-index.md).
