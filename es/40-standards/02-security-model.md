# Modelo de seguridad — defaults, capacidades y puertas

Toda salida de terminal es entrada controlada por el atacante. Corvnox trata cada efecto secundario de protocolo como decisión de política con cuotas, capacidad explícita y auditoría. Aplica al parser del kernel, adaptadores, plugins, IPC, agentes y la capa consola/instalador.

## Defaults seguros

| Superficie | Default | Controles |
|---|---|---|
| Lectura de clipboard OSC 52 | denegar o confirmar siempre | por sesión/host; nunca lectura remota silenciosa |
| Escritura OSC 52 | confirmar o allow explícito | tope de tamaño, indicador |
| Clipboard tipado OSC 5522 | confirmar por MIME; texto por defecto | clipboard tipado opt-in |
| Enlaces OSC 8 | modifier+click/explícito; allowlist de esquemas; confirmar file/custom | mostrar URI, sanear etiqueta, sin auto-open |
| Media archivo Kitty `t=f/t=t/s`, iTerm2 `inline=0` | solo temp dir de la terminal + confirmar; shm off | transmisión directa preferida; canonicalización symlink/.. |
| Cuotas de imágenes/media | on: bytes, dimensiones/píxeles, count, frames, memoria/tiempo decode, duración | rechazar antes de asignar; respuestas de error; off switch por protocolo |
| DECRQCRA / screen scraping | off | solo diagnóstico opt-in |
| Queries de color dinámico | permitidas con rate limit; config disable | detección de tema; sin secretos |
| Notificaciones | rate-limited; modo silencioso; etiqueta de origen | sin UI falsa del sistema |
| Títulos/perfil OSC 1337 | saneados, acotados, opt-out | sin cambios de perfil sin política |
| Protección de pegado | on para multilínea/control/grande; consciente de CR/LF/ESC | clase de bypass por CR de Ghostty 1.4 |
| DnD | solo rutas quotadas; sin auto-ejecución/apertura; consentimiento en rutas remotas | topes de archivos/tamaño |
| Plugins | ninguno instalado; WASM aislado/fuera de proceso + permisos | sin FS/red/procesos ambientales |
| Red en media | off | consentimiento para archivo local; decoders aislados |
| Socket IPC/control | solo local, 0600 + peer UID, capacidades por cliente | sin TCP por defecto; read-only/own-pane |
| Agentes/MCP | read-only por defecto; pane/tab propio; permisos explícitos | texto de pantalla no confiable, auditoría, etiquetas |
| Persistencia | off o cifrada/0600; sin clipboard | aviso al restaurar, limpieza |

## Clases de amenaza y mitigaciones obligatorias

1. **Inyección de escapes:** sanear títulos, etiquetas, notificaciones, filenames (C0/C1, bidi, zero-width, longitud); sin eval; sin auto-open/download; respuestas acotadas/rate-limited; DECRQCRA off.
2. **Pegado/clipboard:** protección de pegado sin importar bracketed paste; marcadores exactos `CSI 200~`/`201~`; topes de pegado enorme; alcance MIME de clipboard tipado; nunca exponer clipboard por queries.
3. **Enlaces:** allowlist de esquemas/confirmar file/custom; destino visible; control/bidi eliminados; handlers de URL sin secretos; probar clases de advisories tipo cmd-click de Ghostty.
4. **Gráficos/media:** cuotas antes de asignar; media de archivo solo temp dir; sin shm salvo habilitado; bombas PNG/zlib/sixel/frames; decode fuera del hilo (fuera de proceso para FFmpeg); sanitizar filename; fixtures hostiles/fuzz.
5. **Shell integration:** percent-encode/escape de cwd/título/comando/host; nombres de directorio adversarios (ESC/BEL/ST/newlines/bidi/Unicode) probados en bash/zsh/fish/nushell/pwsh.
6. **PTY/consola/instalador:** emulador sin controlling tty; CLOEXEC/close_range; higiene de env; sin depender de TIOCSTI; getty serial/auth endurecido; autologin solo live/confiable; secretos del instalador no logueados; sin servicios de red sin auth; restaurar termios/modos.
7. **Plugins:** bróker de capacidades WIT; validación en cada función del host (rutas/URLs/MIME/comandos); límites fuel/tiempo/memoria; cuarentena ante crash; sin expansión de permisos al actualizar; firma/lockfile; UI renderizada por host con procedencia; sin ABI nativa de terceros.
8. **IPC/agentes:** peer UID + token; capacidades por cliente; read-only/own-pane; tamaño/timeouts/backpressure; auditoría; sin TCP por defecto; TLS/token/origin si es remoto; herramientas MCP mínimas/anotadas/confirmadas; pantalla no confiable; sin exfiltración automática.
9. **Persistencia/cadena de suministro:** estado cifrado/0600; sin clipboard; cargo-audit/deny; allowlist de licencias; SBOM; releases firmadas/reproducibles; actions pinneadas; respuesta a advisories y backports.

## Controles de arquitectura

- **Bróker de capacidades** en `corvnox-extensions`/`corvnox-ipc`: cada función de host para plugin/cliente chequea capacidad; los alcances (pane/tab propio/todos) son tokens, no flags consultivos.
- **Objetos de cuota** en kernel/graphics/media: pasados explícitamente, testeados; límites visibles en config y errores.
- **Eventos de política (costura de enforcement):** el kernel emite `ClipboardRequest`, `LinkOpenRequest`, `NotificationRequest`, `ImageFileRequest`, `PasteRequest`; sesión/host confirma/deniega y audita; sin efectos directos desde el parser; los tests afirman denegación por defecto, flujos de confirmación, entradas de auditoría y ausencia de secretos/payloads en logs.
- **Log de auditoría:** decisiones de política (grant/deny, conexión/comandos de clientes, cambios de permisos de plugins, aperturas de archivo/media) sin secretos/payloads.
- **Fuzzing** en cada release: parser/UTF-8/OSC/DCS/APC, sixel/kitty/iTerm2, imports de config/temas, IPC, funciones de host de plugins, shell integration, contenedores de media.

## Puerta de release

Correr el checklist de seguridad antes de cada release: defaults verificados en config/tests; fixtures hostiles pasan; cada protocolo/función de host nueva revisada; advisories de versiones fijadas chequeadas; notas de release con sección de seguridad; desviaciones conocidas documentadas. Probar como regresión las clases de advisory de abajo y verificar advisories actuales de cada dependencia fijada.

## Evidencia de advisories 2026 para tests de regresión

- **Ghostty 1.4.0** sección de seguridad (verificar advisories actuales): `GHSA-mhff-mv4q-fp63` Kitty graphics malicioso podía crashear/colgar, forzar asignaciones enormes o en casos limitados leer/borrar archivos fuera de los temp dirs permitidos; `GHSA-4hwh-wx3w-3fqg` la protección de pegado no trataba CR como fin de línea; `GHSA-2r63-vmw6-3m3c` un nombre de directorio crafted hacía que la integración de zsh emitiera escapes arbitrarios (OSC 52); `GHSA-cw69-wm67-5pv8` cmd-click sobre OSC 8 crafted podía abrir archivos locales/esquemas custom inseguros; `GHSA-hcr9-7hcr-mjm8`/`GHSA-hp9c-qp4q-cpw3` salida maliciosa de tmux control-mode crasheaba Ghostty; `GHSA-w9q4-5jvv-mcv4` corrupción de scrollback con cursor styled/hyperlinked.
- **Windows Terminal 1.25/1.26** arregló problemas de seguridad Sixel/VT; **Zellij 0.46.2** arregló sanitización de bracketed paste, manejo de XTSAVE/XTRESTORE y escritura atómica de caché de permisos de plugins; **Alacritty 0.18-dev** arregló pila de teclado kitty sin límite y memoria por celda sin límite para celdas zero-width; **WezTerm** deshabilita DECRQCRA por defecto contra screen scraping silencioso.
- Los tests de regresión deben cubrir: pegado con CR/LF/CRLF/ESC con bracketed paste apagado; etiquetas/URIs OSC 8 crafted; rutas hostiles de archivo/temp/shm de Kitty; integración zsh/bash con nombres de directorio adversarios; streams tmux control-mode malformados/enormes; XTSAVE/XTRESTORE; flood de pila de teclado kitty; búsqueda/erase zero-width/wide-cell; clipboard tipado OSC 5522; descargas iTerm2 `inline=0`; DECRQCRA off; floods gigantes de Sixel/PNG/zlib/frames.
