# Estrategia de lenguajes — Rust-first, abierto a otros lenguajes después

## Regla

Todo el código de producto — kernel, parser, renderer, adaptadores de plataforma, sesión/daemon, apps, CLI, host de plugins — es **Rust** (edición 2024, toolchain fijada, MSRV declarada en cada repo). Los crates del núcleo siguen siendo portables y preferentemente `no_std + alloc` donde sea práctico. No hay una segunda implementación en otro lenguaje.

## Escalera de extensión (cómo se suma lo que no es Rust)

| Nivel | Mecanismo | Confianza | Uso | Cuándo |
|---|---|---|---|---|
| 0 | Packs declarativos: temas TOML/KDL, keymaps, workflows, perfiles, layouts, shaders | Solo datos | Mayor parte de la personalización; sin ejecución de código | v1 |
| 1 | Scripting confiable del usuario: Lua (mlua) o Rhai en config | Confianza total del usuario; no es sandbox | Keymaps/prompts/workflows dinámicos | v1.x |
| 2 | Plugins aislados: modelo de componentes WebAssembly (WIT + WASI 0.2) con wasmtime o Extism | No confiable; capacidades explícitas | Widgets de estado, bloques de comandos, temas, integraciones, previews de media | v1.x/v2 |
| 3 | Helpers fuera de proceso: JSON-RPC por Unix socket/stdio/named pipe | Proceso del SO; opcionalmente aislado | Librerías nativas, decodificadores, language servers, herramientas externas | v2 |
| 4 | Embebido por ABI C (`corvnox-ffi`) + núcleo WASM | Definido por el host | IDEs, editores, bindings Python/Go/TS/otros, embebido | v2+/largo plazo |

Rechazado explícitamente: librerías dinámicas nativas de terceros cargadas en el proceso de la terminal (ABI Rust inestable, riesgo de crash/seguridad). `corvnox-extensions` es dueño de los niveles 2-4.

## Razonamiento y restricciones de interop

- Rust aporta seguridad de memoria, rendimiento predecible, tooling FFI/WASM y un solo sistema de build.
- Los componentes WASM (interfaces WIT) son neutrales al lenguaje: los plugins podrán escribirse en Rust, C, Go, JS/TS o Python sin reescribir el host. Versionar la interfaz WIT y soportar N/N-1.
- JSON-RPC fuera de proceso cubre códecs nativos, SDKs del sistema y APIs GPU que WASM no alcanza, con aislamiento de crash. Las llamadas llevan capacidades explícitas; sandbox con primitivas del SO cuando se pueda (Landlock/seccomp, AppContainer, seatbelt); sin red por defecto.
- La ABI C (`corvnox-ffi`) es la frontera estable de embebido: handles opacos, funciones/structs versionados, panic-safe `catch_unwind`, sin unwinding por FFI, header C probado con smoke test en C. Los bindings de lenguajes se generan o envuelven fuera del core.
- Los scripts de integración de shell son nativos de shell (bash/zsh/fish/nushell/PowerShell); son assets saneados y fuzzeados, no lógica del núcleo.
- El pegamento web/CSS/TS en `corvnox-app-web` es mínimo (build/loader/accesibilidad); la lógica de terminal sigue en Rust/WASM.
- Cada función del host tiene esquema tipado, validación, cuotas, timeouts y chequeo de capacidades. La serialización es explícita y versionada (WIT/JSON); campos desconocidos tolerados según política; sin secretos en logs.
- Sin `unsafe` fuera de `corvnox-platform`/`corvnox-ffi`; fronteras FFI probadas desde C y sanitizadas.
- Los SDKs guest deben ser compatibles con la licencia del host (ver `03-licensing.md`); los plugins WASM declaran su licencia en el manifest.
- El puente MCP/agentes opcional es una capa IPC/cliente, no una puerta trasera: capacidades acotadas de leer/enviar/spawn, confirmaciones, log de auditoría. La salida de terminal es entrada no confiable para agentes (consciente de prompt injection).

## Roadmap medio/largo plazo

1. **Ahora:** núcleo Rust, config/temas declarativos; sin plugins en runtime.
2. **Medio:** hooks de config Lua/Rhai confiables; API de plugins WASM 1.0 con manifests, permisos, firma/CLI de desarrollo; decodificador de media fuera de proceso.
3. **Largo:** cabeceras C ABI estables y bindings oficiales (Python/Go/TS); SDKs de plugins multi-lenguaje documentados; registro de componentes con revisión de capacidades; puente MCP/agentes opcional para lenguajes que hablan MCP.
4. **Nunca:** plugins nativos con autoridad ambiental, ABI por structs Rust, o un segundo kernel/parser en otro lenguaje.

## Tooling snapshot y caminos guest

- Las versiones fijadas de crates de interop y toolchain viven en [Stack tecnológico](../10-architecture/07-tech-stack.md); actualizarlas allí primero.
- Camino de lenguajes guest (medio/largo plazo): SDK Rust de primera clase; C/C++ vía componentes WASI SDK; Go/JS/TS/Python vía toolchains de component model cuando puedan producir un componente WIT y pasar la suite de compatibilidad/capacidades. Ningún lenguaje guest está "soportado" hasta tener ejemplo documentado, tests de capacidades y build CI; el host soporta API N y N-1.
