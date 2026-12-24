# corvnox-session

**Capa:** Runtime/servidor de sesiones · **Depende de:** types, kernel, platform, config, descriptores de graphics · **Usado por:** app-window, app-console, app-web, cli.

**Layout de código:** [RFMT](../../40-standards/05-code-structure.md).

## Árbol estructural

```text
corvnox-session/
├── Cargo.toml
├── Cargo.lock
├── rust-toolchain.toml
├── README.md
├── LICENSE / NOTICE
├── deny.toml
├── .github/workflows/ci.yml
├── crates/
│   ├── corvnox-session/             # sessions/tabs/panes/layout/persistence; no UI/GPU
│   │   ├── Cargo.toml               # deps: types, kernel, platform, config, graphics descriptors
│   │   ├── src/{lib.rs,host.rs,session.rs,tab.rs,pane.rs,layout.rs,resize.rs,events.rs,persistence.rs,direct.rs}
│   │   └── tests/{pty_apps.rs,detach_reattach.rs,layout.rs,resize.rs,persistence.rs}
│   ├── corvnox-ipc/                 # versioned control/events + auth/capabilities + MCP types
│   │   ├── Cargo.toml
│   │   ├── src/{lib.rs,frame.rs,protocol.rs,events.rs,server.rs,client.rs,auth.rs,caps.rs,permissions.rs,mcp.rs}
│   │   └── tests/{auth_peer_uid.rs,capability_deny.rs,frame_fuzz.rs,readonly_scope.rs}
│   ├── corvnox-daemon/              # binary: session server, detach/attach, remote stdio/SSH bridge
│   │   ├── Cargo.toml
│   │   └── src/{main.rs,service.rs,sockets.rs,clients.rs,persistence.rs,plugin_bridge.rs,update.rs,logging.rs}
│   └── corvnox-shell-integration/   # scripts + OSC 133/7/9 helpers; sanitized assets
│       ├── Cargo.toml
│       ├── src/{lib.rs,install.rs,osc.rs,sanitize.rs}
│       └── tests/{hostile_names.rs,osc_encoding.rs}
├── shell/{bash.sh,zsh.zsh,fish.fish,nushell.nu,pwsh.ps1,ssh-helper.sh}
├── terminfo/{corvnox.ti,xterm-corvnox.ti}
├── systemd/corvnox-daemon.service
└── docs/README.md
```

## Qué va en cada parte

- SessionHost (modo directo), sesiones/tabs/panes/layouts/resize/zoom, propiedad de PTYs, instancias de pantalla, ruteo de eventos, snapshots de persistencia.
- Protocolo/servidor/cliente IPC: frames versionados, auth por peer UID, capacidades por cliente, scopes read-only/own-pane, stream de eventos, tipos de herramientas MCP.
- Binario daemon: servicio Unix socket, unidad de usuario systemd, detach/reattach, attach remoto stdio/SSH, supervisor de plugins opcional vía trait inyectado o sidecar IPC; scripts de shell integration/terminfo.

## Contratos y fronteras

- Sin UI/ventana/GPU/KMS; las apps renderizan y alimentan input vía SessionHost o IPC. El daemon nunca parsea bytes de terminal; lo hacen kernel/pantalla.
- El estado persistente (layout/scrollback/líneas de comando) se cifra o queda 0600 con aviso/limpieza; no se persiste clipboard.
- IPC es solo local por defecto (socket 0600 + peer UID), tokens de capacidad, colas acotadas/backpressure; sin TCP salvo configuración explícita con TLS/token/origin.
- Los scripts de shell integration sanean cwd/título/comando/host no confiables (ESC/BEL/ST/newlines/bidi) antes de emitir OSC; probar nombres adversarios.

## Manual de construcción

- La lib de sesión queda agnóstica de UI; agregar features como métodos de SessionHost/eventos, no código de app. Nunca depender de `corvnox-extensions` desde session/daemon (componer hosts o sidecar).
- Cada mensaje IPC tiene versión y tope de tamaño explícitos; los chequeos de auth/capacidad se testean también por denegación.
- Detach/reattach sobrevive crash del cliente; política de reinicio del daemon y versionado de persistencia explícitos.
- Terminfo/scripts son assets de release empaquetados; helpers de instalación para hosts remotos SSH.
- Tests de integración con PTY real; fuzz de frames/streams de eventos IPC; medir latencia/backpressure del daemon.

## Puertas de calidad

- Matriz PTY (vim/tmux/fzf/dialog/htop), detach/reattach, layout/persistencia, auth/capacidad/fuzz IPC, nombres hostiles de shell-integration, smoke de hardening systemd del daemon.

## Detalle de IPC, permisos y shell integration

- **Superficie de control (versionada):** list/create/close/focus/move/resize/zoom de session/tab/pane, spawn (argv/cwd/env/size/perfil), send text (semántica de pegado) / send keys (nombres de tecla codificados), read screen (rangos/texto plano/bloques de comando), watch events, set title/colors, pedido de clipboard, llamadas al supervisor de plugins, puente de herramientas MCP. Cada request lleva versión/tope de tamaño/timeouts; respuestas/eventos acotados y con backpressure.
- **Eventos:** output/screen-changed con throttle, command-started/finished/prompt de OSC 133, cwd OSC 7, title/bell/attention, ciclo de vida de pane/tab/sesión, resize/focus, connect/disconnect de clientes, auditoría de plugins/control. Resume/secuencia opcional para watchers.
- **Permisos:** peer UID (`SO_PEERCRED`/`LOCAL_PEERCRED`/`getpeereid`) o identidad de pipe Windows + token por cliente; grants de capacidad (leer pantalla, enviar input, spawn, clipboard, plugins); clientes read-only; scope own-pane/tab para agentes; confirmaciones para acciones privilegiadas; audit log.
- **Shell integration:** scripts para bash, zsh, fish, nushell, PowerShell y helper de terminfo/integración SSH; emiten OSC 7/9;4/133 saneados (prompt/command/exit); helpers de instalación copian/exportan terminfo a hosts remotos.
- **Persistencia/systemd:** snapshots versionados de layout/scrollback; hardening de la unidad de usuario systemd (`NoNewPrivileges`, `PrivateTmp`, `ProtectSystem`, `RestrictAddressFamilies`, `MemoryMax`/`TasksMax` cuando aplica); documentar política de reinicio/reattach del daemon y supervisor de plugins sidecar vía IPC.
