# corvnox-input

**Capa:** Codificación determinista de entrada · **Depende de:** solo `corvnox-types` · **Usado por:** `corvnox-session`, hosts de app, entrada de consola.

**Layout de código:** [RFMT](../../40-standards/05-code-structure.md).

## Árbol estructural

```text
corvnox-input/
├── Cargo.toml               # paquete raíz único; sin workspace
├── Cargo.lock
├── rust-toolchain.toml
├── README.md / LICENSE / NOTICE / deny.toml
├── .github/workflows/ci.yml
├── src/
│   ├── lib.rs               # wiring + re-exports explícitos
│   ├── encoder.rs           # fachada InputEncoder sobre InputModes
│   ├── error.rs             # InputError
│   ├── modes.rs             # snapshot InputModes + pila Kitty acotada a 16
│   ├── keyboard/{mod.rs,key.rs,legacy.rs,keypad.rs,kitty.rs,modify.rs,num.rs}
│   ├── mouse/{mod.rs,event.rs,encode.rs}
│   ├── paste.rs             # tope 1 MiB + marcadores bracketed paste
│   ├── focus.rs             # eventos in/out ?1004
│   └── ime.rs               # solo texto UTF-8 confirmado
├── tests/{keyboard_kitty.rs,keyboard_kitty_codes.rs,keyboard_kitty_edges.rs,keyboard_legacy.rs,
│          keyboard_legacy_edges.rs,keyboard_modify.rs,mouse.rs,mouse_precedence.rs,paste_focus_ime.rs}
└── docs/{README.md,en/,es/}
```

## Qué va en cada parte

- Solo codificación evento-a-bytes: teclas legadas xterm/VT, `modifyOtherKeys`, protocolo de teclado Kitty (flags 1/2/4/8/16, push/pop/set/reset, pila acotada), protocolos de mouse (X10/VT200/SGR/urxvt/pixel), pegado, foco y commits IME.
- Sin keymap/XKB/IME preedit del SO, sin pantalla, sin I/O de PTY, sin clipboard ni decisiones de política. El host posee el snapshot `InputModes` y escribe los bytes al master del PTY.

## Contratos y fronteras

- `InputEncoder::new(InputModes)`, `encode_key`, `encode_mouse` (devuelve `false` si no se reporta), `encode_paste`/`encode_paste_bytes` (tope `MAX_PASTE_BYTES` = 1 MiB; `InputError::TooLarge`), `encode_focus`, `encode_ime_commit`; `modes()/modes_mut()`.
- Kitty tiene prioridad sobre `modifyOtherKeys`; Kitty con flags 0 cae a legado; releases se ignoran salvo flag 2; coordenadas legacy de mouse >223 devuelven `false` en vez de envolver.
- `#![no_std]` + `alloc`, `#![forbid(unsafe_code)]`, sin deps de terceros, sin `unwrap`/`expect`/`panic` en código de librería; texto/pegado acotados.

## Manual de construcción

- Agregar variante de tecla/mouse en `keyboard/key.rs` o `mouse/event.rs`, actualizar encoders legacy/kitty/mouse y tests en el archivo correspondiente de `tests/`; documentar decisiones de formato en la spec.
- Protocolos nuevos van en módulos con nombre bajo `keyboard/` o `mouse/`; `lib.rs` solo wiring/re-exports.
- La protección/confirmación de pegado es política de host/session sobre `encode_paste`; el encoder queda determinista y acotado.
- Actualizar `docs/en|es` en el mismo cambio manteniendo paridad EN/ES.

## Puertas de calidad

- `cargo fmt --all -- --check`, `cargo clippy --workspace --all-targets -- -D warnings`, `cargo test`; tests golden de bytes para teclado/mouse, pila acotada, tope de pegado y foco/IME; sin deps de terceros.
