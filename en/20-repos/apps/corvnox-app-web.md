# corvnox-app-web

**Layer:** Web client and WASM core · **Depends on:** types, vt, kernel (wasm), session IPC protocol · **Consumed by:** browser users, remote-terminal deployments.

**Code layout:** [RFMT](../../40-standards/05-code-structure.md).

## Structural tree

```text
corvnox-app-web/
├── Cargo.toml
├── Cargo.lock
├── rust-toolchain.toml
├── README.md
├── LICENSE / NOTICE
├── deny.toml
├── .github/workflows/ci.yml
├── crates/
│   ├── corvnox-web-core/            # wasm wrapper around kernel/vt; no fs/thread assumptions
│   │   ├── Cargo.toml
│   │   └── src/{lib.rs,wasm.rs,render_contract.rs}
│   ├── corvnox-web-client/          # WebSocket/daemon transport + auth + flow control
│   │   ├── Cargo.toml
│   │   └── src/{lib.rs,transport.rs,auth.rs,flow.rs,reconnect.rs}
│   └── corvnox-web-app/             # browser frontend logic compiled to wasm-bindgen
│       ├── Cargo.toml
│       ├── src/{lib.rs,state.rs,renderer/{mod.rs,canvas.rs,webgl.rs,webgpu.rs}}
│       ├── src/dom/{mod.rs,a11y.rs,links.rs,notifications.rs,sanitize.rs}
│       ├── src/input/{mod.rs,keyboard.rs,ime.rs,pointer.rs,clipboard.rs}
│       └── tests/{wasm_bindgen.rs,a11y_smoke.rs}
├── www/{index.html,loader.js,styles.css}   # minimal build/loader/a11y glue only
└── docs/README.md
```

## What belongs where

- WASM core wrapper around kernel/vt, web transport client (WebSocket/daemon, auth, reconnect, flow control), browser renderer (Canvas/WebGL/WebGPU), input/IME/pointer/clipboard, DOM accessibility mirror, link/notification/title sanitization.

## Contracts and boundaries

- No second terminal implementation: same Rust core compiled to wasm; no `std::fs`/thread/time assumptions in core wrappers (inject clock/IO traits).
- Browser security: DOM/notification/link/OSC 8/1337 content sanitized; origin/CSRF/auth checks on transport; no secrets in local storage/URLs; CSP-friendly.
- Minimal JS/CSS only for build/loader/a11y; terminal logic stays in Rust/WASM.
- No native code/wasm plugins until core API stable; renderer/transport capabilities negotiated with daemon.

## Construction manual

- Use `wasm-bindgen`/`web-sys` only in web crates; keep `corvnox-web-core` clean for other wasm hosts. `no_std`/alloc-friendly core; kernel/vt compiled to wasm with injected clock/IO.
- Accessibility: hidden DOM mirror/ARIA live region for screen readers, keyboard-only navigation, focus/IME, selection/copy on desktop and mobile/touch, focus management with the host page.
- Rendering: Canvas2D/WebGL/WebGPU paths with capability detection and fallback; fractional DPR, resize and visibility handling.
- Input/IME: composition events/IME commit, dead keys/AltGr, touch/pointer/wheel/selection, clipboard permission prompts, paste protection; test mobile keyboards and soft-keyboard resizing.
- Transport: binary WebSocket frames or daemon IPC bridge; backpressure/ack/flow control; reconnect/resume semantics so browser buffers cannot grow unbounded on huge output.
- Security: auth token/cookie plus origin/CSRF checks; CSP-friendly with no inline scripts/eval; sanitize titles/links/notifications/OSC 8/1337; no secrets in URL/localStorage/logs; no unauthenticated server deployment.
- Test with wasm-bindgen tests, browser smoke (Playwright/Chromium), headless screenshot/a11y checks and sanitization tests for titles/links/notifications.
- Deploy docs include CSP, TLS and auth reverse-proxy guidance.

## Quality gates

- WASM build/tests, transport auth/flow tests, DOM sanitization/a11y smoke, browser rendering golden/screenshots; no escape/XSS in titles/links/notifications.

## Browser reference notes

- xterm.js 6.0.0 (DOM/Canvas/WebGL renderers, addons attach/weblinks/image/ligatures/unicode11) and hterm are the browser baselines; Corvnox does not embed a second emulator — it compiles its Rust core to wasm and can interoperate with xterm.js clients by speaking the daemon/WebSocket protocol.
