# Grupo de repos — core


Archivos en esta carpeta, en orden de build. Cada repo sigue el template común de `../00-index.md`.

- [types](types.md) — Primitivas: IDs, geometría, colores, attrs, eventos, DTOs wire.
- [text](text.md) — Política de texto: UTF-8 incremental, tablas de ancho, interning de clusters.
- [vt](vt.md) — Parser VT streaming DFA + códecs de secuencias; usa `corvnox-text`.
- [input](input.md) — Codificación determinista de entrada: teclado legado, modifyOtherKeys, teclado Kitty, mouse, pegado, foco, commits IME.
- [kernel](kernel.md) — Kernel mínimo confiable de terminal: pantalla/grid/scrollback/reflow/protocolo/damage.

Volver: [índice de repos](../00-index.md).
