# corvnox-input

**Layer:** Deterministic input encoding · **Depends on:** `corvnox-types` only · **Consumed by:** `corvnox-session`, app hosts, console input.

**Code layout:** [RFMT](../../40-standards/05-code-structure.md).

## Structural tree

```text
corvnox-input/
├── Cargo.toml               # single root package; no workspace
├── Cargo.lock
├── rust-toolchain.toml
├── README.md / LICENSE / NOTICE / deny.toml
├── .github/workflows/ci.yml
├── src/
│   ├── lib.rs               # wiring + explicit re-exports
│   ├── encoder.rs           # InputEncoder facade over InputModes
│   ├── error.rs             # InputError
│   ├── modes.rs             # InputModes snapshot + bounded 16-entry Kitty stack
│   ├── keyboard/{mod.rs,key.rs,legacy.rs,keypad.rs,kitty.rs,modify.rs,num.rs}
│   ├── mouse/{mod.rs,event.rs,encode.rs}
│   ├── paste.rs             # 1 MiB cap + bracketed paste markers
│   ├── focus.rs             # ?1004 in/out events
│   └── ime.rs               # committed UTF-8 text only
├── tests/{keyboard_kitty.rs,keyboard_kitty_codes.rs,keyboard_kitty_edges.rs,keyboard_legacy.rs,
│          keyboard_legacy_edges.rs,keyboard_modify.rs,mouse.rs,mouse_precedence.rs,paste_focus_ime.rs}
└── docs/{README.md,en/,es/}
```

## What belongs where

- Pure event-to-bytes encoding only: legacy xterm/VT keys, `modifyOtherKeys`, Kitty keyboard protocol (flags 1/2/4/8/16, push/pop/set/reset, bounded stack), mouse protocols (X10/VT200/SGR/urxvt/pixel), paste, focus and IME commits.
- No OS keymap/XKB/IME preedit, no terminal screen, no PTY I/O, no clipboard, no policy decisions. The host owns the `InputModes` snapshot and writes bytes to the PTY master.

## Contracts and boundaries

- `InputEncoder::new(InputModes)`, `encode_key`, `encode_mouse` (returns `false` when not reported), `encode_paste`/`encode_paste_bytes` (cap `MAX_PASTE_BYTES` = 1 MiB; `InputError::TooLarge`), `encode_focus`, `encode_ime_commit`; `modes()/modes_mut()`.
- Kitty protocol takes precedence over `modifyOtherKeys`; Kitty with flags 0 falls back to legacy; release events are ignored unless flag 2 is set; legacy mouse coordinates above 223 return `false` instead of wrapping.
- `#![no_std]` + `alloc`, `#![forbid(unsafe_code)]`, no third-party dependencies, no `unwrap`/`expect`/`panic` in library code; input text/paste are capped.

## Construction manual

- Add a key/mouse variant in `keyboard/key.rs` or `mouse/event.rs`, then update legacy/kitty/mouse encoders and tests in the matching `tests/` file; keep format decisions documented in the spec.
- New protocol encoding goes in a named module under `keyboard/` or `mouse/`; never grow `lib.rs` beyond wiring/re-exports.
- Paste protection/confirmation is a host/session policy over `encode_paste`; keep the encoder deterministic and bounded.
- Update `docs/en|es` in the same change and keep EN/ES parity.

## Quality gates

- `cargo fmt --all -- --check`, `cargo clippy --workspace --all-targets -- -D warnings`, `cargo test`; golden byte tests for key/mouse tables, stack-bound tests, paste cap and focus/IME; no third-party deps.
