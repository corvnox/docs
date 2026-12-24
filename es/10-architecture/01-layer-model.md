# Modelo de capas y dirección de dependencias

## Capas (arriba depende de abajo; nunca al revés)

```text
┌────────────────────────────────────────────────────────────────────────────┐
│ Hosts / apps      corvnox-app-window · app-console · app-web · cli          │
├────────────────────────────────────────────────────────────────────────────┤
│ Runtime           session (tabs/panes/daemon/shell) · config · ipc         │
│ Extensions        plugins (API/host/SDK) · ffi                              │
├────────────────────────────────────────────────────────────────────────────┤
│ Adaptadores       platform (pty/unix/windows/macos/serial)                  │
│                   render + render-gpu + text · graphics · media             │
├────────────────────────────────────────────────────────────────────────────┤
│ Kernel            corvnox-kernel: screen/grid/modes/scrollback/reflow/      │
│                   selection/marks/damage (núcleo mínimo; sin input)        │
├────────────────────────────────────────────────────────────────────────────┤
│ Protocolo/texto   corvnox-text: UTF-8/ancho/clusters · corvnox-vt:         │
│                   parser DFA y códecs de secuencias                         │
├────────────────────────────────────────────────────────────────────────────┤
│ Primitivas        corvnox-types: ids, geometría, colores, attrs, eventos    │
└────────────────────────────────────────────────────────────────────────────┘
```

## Flujo de datos

**Salida (PTY → píxeles):** `PtyHandle::read` → bytes → decode UTF-8 → parser DFA de `corvnox-vt` → sink/acciones → dispatch de protocolo en `corvnox-kernel` → mutaciones de pantalla + eventos/respuestas + damage → snapshot de sesión → renderer (`FrameInput`) → superficie GPU o software.

**Entrada (teclas → PTY):** eventos de teclado/mouse/IME del host → encoder de `corvnox-input` (legado, modifyOtherKeys, teclado Kitty, modos de mouse, wrapper de pegado) usando un snapshot atómico de `InputModes` → `PtyHandle::write`.

**Gráficos/media:** los handlers de protocolo de `corvnox-kernel` emiten payloads/descriptores/eventos de imagen (tipados en `corvnox-types`) → session/host los enruta a `corvnox-graphics`, que decodifica en workers acotados y posee `ImageStore`/placements → el renderer compone; `corvnox-media` agrega un plano de media local enchufable con fallbacks de transporte.

**Extensiones/control:** plugins (WASM) o clientes de control (IPC) intercambian mensajes versionados con sesión/daemon; nunca reciben referencias al kernel. Las superficies de UI son buffers de celdas o overlays declarativos renderizados por el host con procedencia.

## Frontera de confianza

- **Núcleo mínimo confiable:** `types`, `text`, `vt`, `kernel`; `input` es una librería encoder confiable separada. Todos deterministas, puros, sin `unsafe`, testeables headless.
- **Adaptadores confiables:** platform, render, decodificadores de graphics, media, session, daemon, apps — código confiable, pero igual aplican cuotas/políticas a entrada no confiable.
- **Entradas no confiables:** bytes del PTY, payloads de imagen/media, código/mensajes de plugins, clientes IPC remotos, estado guardado, importaciones de temas/config de terceros.
- **Bróker de capacidades:** plugins y clientes reciben capacidades explícitas; audio/video/red/archivos se niegan por defecto.

## Grafo de repositorios (sin ciclos)

```text
corvnox-types                         # primitivas base; sin deps internas
  ├── corvnox-text                    # decode UTF-8, tablas de ancho, interning de clusters
  │     └── corvnox-vt                # parser streaming; depende de text
  │           └── corvnox-kernel      # núcleo mínimo; solo types + text + vt
  │                  ├── corvnox-render     # contrato/software + render-gpu (vista read-only del kernel)
  │                  └── corvnox-session    # session/ipc/daemon/shell integration
  │                        ├── corvnox-config   # esquema/temas; consumido por session/apps/cli
  │                        └── corvnox-graphics # protocolos/imagen store; media se apoya en él
  │                              └── corvnox-media
  ├── corvnox-input                   # encoder determinista de entrada; solo types
  ├── corvnox-platform                # pty/unix/windows/macos/replay; implementa traits PTY
  ├── corvnox-extensions              # plugin api/host/sdk; ffi usa APIs públicas de kernel/session
  └── hosts superiores: corvnox-app-window · corvnox-app-console · corvnox-app-web · corvnox-cli
        (componen types/text/vt/kernel/input/render/session/config/platform/ipc/extensions según necesidad)
```

## Reglas

1. `corvnox-kernel` nunca depende de `render`, `platform`, `session`, `config`, `ipc`, `input`, plugins, runtimes async ni relojes.
2. El renderer consume `FrameInput` (snapshot de solo lectura + damage); el kernel nunca llama al renderer.
3. `corvnox-session` posee PTYs e instancias de pantalla; los hosts de UI son clientes (modo directo en proceso o IPC del daemon).
4. La semántica de protocolos queda fuera de la máquina de estados del parser: los handlers viven en módulos de kernel/protocolo registrados por tabla de dispatch.
5. CI impone dirección de dependencias (`cargo tree`/bans), confinamiento de `unsafe` y matriz de features.
6. Extensions depende de `types` (más APIs públicas de kernel/session solo para `corvnox-ffi`); session/daemon nunca importan extensions. El host de plugins se compone en las apps o corre como sidecar vía IPC/traits de capacidad.
