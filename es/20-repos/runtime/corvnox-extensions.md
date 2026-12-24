# corvnox-extensions

**Capa:** Runtime de extensiones y embebido · **Depende de:** types (API/host/SDK de plugins); APIs públicas de kernel/session solo para `corvnox-ffi` · **Usado por:** app hosts, autores de plugins, embedders externos (daemon vía trait inyectado/sidecar, sin dependencia directa).

**Layout de código:** [RFMT](../../40-standards/05-code-structure.md).

## Árbol estructural

```text
corvnox-extensions/
├── Cargo.toml
├── Cargo.lock
├── rust-toolchain.toml
├── README.md
├── LICENSE / NOTICE
├── deny.toml
├── .github/workflows/ci.yml
├── crates/
│   ├── corvnox-plugin-api/          # WIT contract + manifests + capabilities (no runtime)
│   │   ├── Cargo.toml
│   │   ├── wit/tty-plugin.wit       # versioned host interface (component model)
│   │   ├── src/{lib.rs,manifest.rs,capabilities.rs,events.rs,ui.rs,version.rs}
│   │   └── tests/{wit_parse.rs,manifest_schema.rs}
│   ├── corvnox-plugin-host/         # sandbox runtime + broker + packages
│   │   ├── Cargo.toml               # wasmtime/extism feature; no kernel/render internals
│   │   ├── src/{lib.rs,runtime.rs,fuel.rs,broker.rs,packages.rs,signatures.rs,permissions.rs,storage.rs,supervisor.rs,events.rs}
│   │   └── tests/{capability_deny.rs,timeout_crash.rs,permission_revoke.rs,update_reprompt.rs}
│   ├── corvnox-plugin-sdk/          # Rust guest helpers, macros, test harness
│   │   ├── Cargo.toml
│   │   └── src/{lib.rs,macros.rs,test_harness.rs}
│   └── corvnox-ffi/                 # C ABI embedding (not plugin loading)
│       ├── Cargo.toml               # deps: types/session public APIs; unsafe quarantined
│       ├── src/{lib.rs,handles.rs,api.rs,panic.rs}
│       ├── include/corvnox.h
│       └── tests/{ffi_smoke.c,handle_lifetime.rs}
├── sdk/templates/{status-widget/,command-provider/}
├── examples/{status-clock/,git-status/,command-blocks/,theme-switcher/,media-preview/}
├── fuzz/{fuzz_manifest.rs,fuzz_host_call.rs}
└── docs/README.md
```

## Qué va en cada parte

- API de plugins (world WIT, manifests, nombres de capacidades, tipos de eventos/UI), host aislado (Wasmtime/Extism, fuel/epoch/memoria, broker, paquetes, firmas, permisos, cuotas de storage, supervisor de crashes), SDK Rust y ejemplos.
- Crate de embebido ABI C (`corvnox-ffi`): handles opacos, funciones versionadas, captura de panics, header C; no para cargar plugins nativos de terceros.

## Contratos y fronteras

- Sin FS/red/procesos/clipboard/pantalla ambientales: cada función del host chequea capacidad + cuota + validación; los traits del broker viven en `types` para que los hosts los inyecten sin ciclo con el repo session. La UI la renderiza el host como buffers de celdas/overlays con procedencia.
- Sin internals de kernel/render expuestos a plugins; solo mensajes/contratos versionados; sin ABI/structs Rust cruzando la frontera de plugin; sin `cdylib` nativo de terceros.
- `unsafe` solo en el crate FFI; sin unwinding por FFI; el host soporta API N/N-1 con tests de compatibilidad.
- Las actualizaciones de plugins nunca expanden permisos en silencio; modo dev por ruta local, firma/lockfile para paquetes distribuidos.

## Manual de construcción

- Agregar funciones del host como llamadas WIT con capacidad + validación del broker + tests de grant, deny, timeout, input malformado.
- Los plugins de primera parte en `examples/` usan la misma API que terceros; mantener ejemplos compilando en CI.
- La superficie FFI queda mínima/opaca; probar desde C; documentar lifetimes/ownership; sin pánicos cruzando la frontera.
- Sin lanzar marketplace/registro antes de firma, revisión de permisos, builds reproducibles, política de remoción.
- Helpers fuera de proceso (media/LSP) usan IPC/JSON-RPC con capacidades explícitas, no esta ABI nativa.

## Puertas de calidad

- Compatibilidad WIT (N/N-1), denegación/revocación/re-prompt de permisos, cuarentena de timeout/crash, fuzz de host calls, smoke ABI C, plugins de ejemplo build/test.

## Superficie WIT del host y manifest

- **Superficie WIT del host (v1):** suscripción/filtro de eventos, list/get pane-info, read-screen/range/format, get-command-block, send-text/send-keys (pane propio), spawn-pane (confirmado), registrar status item (buffer de celdas), palette entry, keybinding u overlay declarativo, notificaciones (rate-limited), clipboard read/write por MIME (capacidad), open-url (validado), storage de plugin (cuota), media decode (capacidad/sandbox). Cada llamada devuelve errores tipados, aplica capacidad/cuota/timeout y se audita.
- **Manifest y registro:** lockfile/hash pinning, verificación de firma y store de permisos (caché atómica); los campos del manifest y el ciclo de vida están en [Modelo de plugins](../../10-architecture/04-plugin-model.md); la CLI dev es `corvnox plugin new/build/test/lint`.
