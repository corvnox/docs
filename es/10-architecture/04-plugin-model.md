# Modelo de plugins y extensiones

La extensibilidad está por niveles para que la terminal siga siendo rápida y segura. Cada nivel tiene distinto modelo de confianza; un plugin nunca recibe autoridad ambiental ni referencias crudas al kernel.

## Niveles

| Nivel | Artefacto | Runtime | Confianza | Capacidades |
|---|---|---|---|---|
| 0 | Tema, keymap, workflow, perfil, layout, preset de shader | Dato/config | Ninguna (dato validado) | Ninguna |
| 1 | Script Lua/Rhai de config (usuario confiable) | Intérprete embebido | Confianza total del usuario; advertido | API de host como configuración del usuario |
| 2 | Plugin WASM component | wasmtime/Extism, hilo worker | No confiable, aislado | Manifest + permisos del usuario |
| 3 | Helper fuera de proceso (nativo/media/LSP) | Proceso del SO, JSON-RPC | Usuario del SO; sandbox opcional | Llamadas explícitas del puente |
| 4 | Embebido ABI C (`corvnox-ffi`) | Proceso de la app host | Controlado por el host | API de embebido |

## API de plugins (nivel 2)

- **Contrato:** world/interfaz WIT (modelo de componentes, WASI 0.2) versionada semánticamente; el host soporta N y N-1; equivalente JSON-RPC para fuera de proceso. Sin ABI/structs Rust cruzando la frontera.
- **Manifest:** id, nombre, versión, rango de api, entrypoint, permisos, superficies de UI, origen de actualización, checksum/firma, licencia.
- **Capacidades (denegar por defecto):** observar pane/tab (propio|tab|todos), leer pantalla (rangos, throttle), suscripción a eventos (filtrada), enviar texto/teclas (pane propio), spawn de pane/comando (confirmado), clipboard lectura/escritura (MIME acotado), notificaciones (rate-limited), abrir URL (validada), decode de media (sandbox), storage del plugin (cuota), red (denegada por defecto).
- **Eventos:** OSC 133 prompt/inicio/fin/exit de comando, OSC 7 cwd, título, campana, ciclo de vida de pane/tab/sesión, resize/foco, acciones de command palette, pedidos de política de clipboard/enlaces, notificaciones con throttle de salida.
- **Superficies de UI:** status items renderizados por el host (filas/columnas de celdas + estilos), sidebars/docks, popups overlay con etiqueta de procedencia, entradas de paleta, keybindings, paneles de settings con widgets declarativos. Sin UI nativa arbitraria ni suplantación de prompts de contraseña.
- **Límites:** tope de memoria, timeouts fuel/epoch por llamada/evento, coalescing de eventos, aislamiento en hilos worker, cuarentena y recarga ante crash, directorio de estado aislado, logs etiquetados por plugin, sin acceso a hilos de parser/render/UI.
- **Ciclo de vida:** instalar (revisar permisos), cargar, habilitar/deshabilitar, actualizar (re-prompt si hay permisos nuevos), revocar, desinstalar/limpiar; modo dev desde ruta local; plugins de primera parte usan la misma API (dogfooding).

## Arquitectura del host (dentro de `corvnox-extensions`)

- `corvnox-plugin-api`: archivos WIT, bindings generados, manifest/esquema, tipos de eventos/UI, constantes de versión.
- `corvnox-plugin-host`: runtime Wasmtime (o Extism), bróker de capacidades, cliente de paquetes/registro, verificación de firmas, store de permisos, router de eventos, cuotas de storage, supervisor de crashes.
- `corvnox-plugin-sdk`: helpers/macros Rust, templates, ejemplos, harness de tests con capacidades mock y sesión headless.
- `corvnox-ffi`: ABI C para embebido (no para cargar plugins de terceros); handles opacos, funciones versionadas, captura de panics, `include/corvnox.h`.

## Seguridad y distribución

- El código de plugin no confiable nunca corre en el estado del proceso de la terminal; las funciones del host validan rutas/URLs/tamaños/comandos y aplican capacidad + cuota.
- Sin expansión silenciosa de permisos al actualizar; el usuario ve permisos en lenguaje claro; revocación inmediata; log de auditoría.
- Firma/checksums y lockfile para plugins descargados; builds reproducibles; política de revisión/remoción de registro antes de cualquier marketplace.
- Los plugins pueden llamar la misma API de control que otros clientes con tokens acotados, en vez de atajos privilegiados en proceso.
- La estabilidad de la API es contrato de release: tests de compatibilidad, política de deprecación, changelog y revisión del modelo de seguridad (`40-standards/02-security-model.md`).
- Excluido: plugins nativos de terceros `cdylib` con tipos Rust crudos, acceso ambiental a filesystem/red/procesos, ventanas UI arbitrarias que imiten diálogos del sistema, mutaciones directas del kernel, código de plugin en hilos de parser/render/UI, y marketplace antes de firma + revisión de capacidades.

## Lecciones de sistemas de extensión de terminales 2026

- **kitty:** los kittens son procesos Python separados más un socket de control remoto, watchers (`on_close`, `on_cwd_change`, `on_resize`, `on_focus_change`), shaders custom, markers y sesiones. Mucho poder/automatización; los permisos son amplios (pueden leer pantalla/enviar input), así que no es un modelo sandbox.
- **WezTerm:** config Lua como API más plugins Lua obtenidos/actualizados con `wezterm.plugin.require`/`update`; gran DX y hooks de eventos, pero Lua tiene autoridad total de proceso y no es una frontera de seguridad.
- **Zellij:** plugins Rust compilados a WASM (`zellij-tile`) con modelo de permisos, plugin manager, componentes de UI incorporados y mensajería `zellij pipe`. 0.46 trajo cambios rotos en `zellij-tile`: el versionado/compatibilidad debe diseñarse, no parchearse después.
- **Contour:** extensiones WASM sandbox de status line más API de control/CLI tipada y `contour mcp` (`--read-only`, `--allow-all-tabs`) y gateway de tmux control-mode; buena referencia de acceso acotado para agentes y superficies de extensión angostas.
- **tmux/iTerm2/Windows Terminal/Hyper/Tabby:** los plugins de tmux son scripts shell con privilegios totales (TPM); iTerm2 expone API Python por websocket; Windows Terminal usa fragmentos JSON declarativos (sin runtime de código); Hyper/Tabby usan plugins JS/Electron (UI flexible, pesados/lentos). Corvnox toma packs declarativos + capacidades WASM + fuera de proceso para necesidades nativas.
