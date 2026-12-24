# Repos group — core

Files in this folder, in build order. Every repo follows the common manual template in `../00-index.md`.

- [corvnox-types](corvnox-types.md) — Primitives: IDs, geometry, colors, attrs, events, wire DTOs.
- [corvnox-text](corvnox-text.md) — Text policy: incremental UTF-8, width tables, cluster interning.
- [corvnox-vt](corvnox-vt.md) — Streaming VT parser DFA + sequence codecs; uses `corvnox-text`.
- [corvnox-input](corvnox-input.md) — Deterministic input encoding: legacy keys, modifyOtherKeys, Kitty keyboard, mouse, paste, focus, IME commits.
- [corvnox-kernel](corvnox-kernel.md) — Minimal trusted terminal kernel: screen/grid/scrollback/reflow/protocol/damage.

Back: [repo index](../00-index.md).
