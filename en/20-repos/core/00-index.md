# Repos group — core


Files in this folder, in build order. Every repo follows the common manual template in `../00-index.md`.

- [types](types.md) — Primitives: IDs, geometry, colors, attrs, events, wire DTOs.
- [text](text.md) — Text policy: incremental UTF-8, width tables, cluster interning.
- [vt](vt.md) — Streaming VT parser DFA + sequence codecs; uses `corvnox-text`.
- [input](input.md) — Deterministic input encoding: legacy keys, modifyOtherKeys, Kitty keyboard, mouse, paste, focus, IME commits.
- [kernel](kernel.md) — Minimal trusted terminal kernel: screen/grid/scrollback/reflow/protocol/damage.

Back: [repo index](../00-index.md).
