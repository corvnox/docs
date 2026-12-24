# corvnox-app-web

**Capa:** Cliente web y núcleo WASM · **Depende de:** types, vt, kernel (wasm), protocolo IPC de session · **Usado por:** usuarios de navegador, despliegues de terminal remota.

**Layout de código:** [RFMT](../../40-standards/05-code-structure.md).

## Árbol estructural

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

## Qué va en cada parte

- Wrapper WASM del kernel/vt, cliente de transporte web (WebSocket/daemon, auth, reconexión, control de flujo), renderer de navegador (Canvas/WebGL/WebGPU), input/IME/pointer/clipboard, espejo DOM de accesibilidad, sanitización de enlaces/notificaciones/títulos.

## Contratos y fronteras

- Sin una segunda implementación de terminal: el mismo núcleo Rust compilado a wasm; sin suposiciones de `std::fs`/threads/tiempo en los wrappers del core (inyectar reloj/IO por traits).
- Seguridad del navegador: contenido DOM/notificaciones/enlaces/OSC 8/1337 saneado; chequeos de origin/CSRF/auth en transporte; sin secretos en localStorage/URLs; compatible con CSP.
- JS/CSS mínimo solo para build/loader/accesibilidad; la lógica de terminal queda en Rust/WASM.
- Sin código nativo/plugins wasm hasta que la API del core esté estable; capacidades de renderer/transporte se negocian con el daemon.

## Manual de construcción

- Usar `wasm-bindgen`/`web-sys` solo en crates web; mantener `corvnox-web-core` limpio para otros hosts wasm. Core amigable con `no_std`/alloc; kernel/vt compilados a wasm con reloj/IO inyectados.
- Accesibilidad: espejo DOM oculto/región ARIA live para lectores de pantalla, navegación solo con teclado, foco/IME, selección/copia en escritorio y móvil/touch, manejo de foco con la página host.
- Render: caminos Canvas2D/WebGL/WebGPU con detección de capacidades y fallback; manejo de DPR fraccional, resize y visibilidad.
- Input/IME: eventos composition/commit de IME, dead keys/AltGr, touch/pointer/wheel/selección, prompts de permiso de clipboard, protección de pegado; probar teclados móviles y resize por teclado virtual.
- Transporte: frames binarios WebSocket o puente IPC daemon; backpressure/ack/control de flujo; semántica de reconnect/resume para que los buffers del navegador no crezcan sin límite con salida enorme.
- Seguridad: token/cookie de auth más chequeos de origin/CSRF; compatible con CSP sin scripts inline/eval; sanear títulos/enlaces/notificaciones/OSC 8/1337; sin secretos en URL/localStorage/logs; sin despliegue de servidor sin autenticación.
- Probar con tests wasm-bindgen, smoke de navegador (Playwright/Chromium), chequeos headless de screenshot/a11y y tests de sanitización de títulos/enlaces/notificaciones.
- Docs de despliegue con guía de CSP, TLS y reverse-proxy con auth.

## Puertas de calidad

- Build/tests WASM, tests de auth/flujo de transporte, smoke de sanitización DOM/a11y, golden/screenshots de render en navegador; sin escapes/XSS en títulos/enlaces/notificaciones.

## Notas de referencia de navegador

- xterm.js 6.0.0 (renderers DOM/Canvas/WebGL, addons attach/weblinks/image/ligatures/unicode11) y hterm son las bases de navegador; Corvnox no embebe un segundo emulador — compila su núcleo Rust a wasm y puede interoperar con clientes xterm.js hablando el protocolo daemon/WebSocket.
