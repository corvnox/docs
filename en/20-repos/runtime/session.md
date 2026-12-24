# session

**Layer:** Runtime/session server · **Depends on:** types, kernel, platform, config, graphics descriptors · **Consumed by:** app-window, app-console, app-web, cli.

**Code layout:** [RFMT](../../40-standards/05-code-structure.md).

## Structural tree

```text
session/
├── Cargo.toml
├── Cargo.lock
├── rust-toolchain.toml
├── README.md
├── LICENSE / NOTICE
├── deny.toml
├── .github/workflows/ci.yml
├── src/
│   ├── lib.rs                    # wiring + public re-exports
│   ├── host.rs, pane.rs, direct.rs, error.rs
│   ├── session.rs, tab.rs, layout.rs, resize.rs, events.rs, persistence.rs
│   ├── ipc/{mod.rs,frame.rs,protocol.rs,events.rs,server.rs,client.rs,auth.rs,caps.rs,permissions.rs,mcp.rs}
│   ├── shell_integration/{mod.rs,install.rs,osc.rs,sanitize.rs}
│   └── bin/corvnox-daemon.rs     # session server, detach/attach, remote stdio/SSH bridge
├── shell/{bash.sh,zsh.zsh,fish.fish,nushell.nu,pwsh.ps1,ssh-helper.sh}
├── terminfo/{corvnox.ti,xterm-corvnox.ti}
├── systemd/corvnox-daemon.service
└── docs/README.md
```

## What belongs where

- SessionHost (direct mode), sessions/tabs/panes/layouts/resize/zoom, PTY ownership, screen instances, event routing, persistence snapshots.
- IPC protocol/server/client: versioned frames, peer-UID auth, client capabilities, read-only/own-pane scopes, event stream, MCP tool types.
- Daemon binary: Unix socket service, systemd user unit, detach/reattach, remote stdio/SSH attach, optional plugin supervisor via injected trait or IPC sidecar; shell integration scripts/terminfo.

## Contracts and boundaries

- No UI/window/GPU/KMS; apps render and feed input via SessionHost or IPC. The daemon never parses terminal bytes itself; kernel/screen do.
- Persistent state (layout/scrollback/command lines) is encrypted or 0600 with warning/cleanup; no clipboard persisted.
- IPC is local-only by default (socket 0600 + peer UID), capability tokens, bounded queues/backpressure; no TCP unless explicitly configured with TLS/token/origin.
- Shell integration scripts sanitize untrusted cwd/title/command/host (ESC/BEL/ST/newlines/bidi) before emitting OSC; test adversarial names.

## Construction manual

- Session lib stays UI-agnostic; add features as SessionHost/event methods, not app code. Never depend on the `extensions` repo (`corvnox-extensions`) from session/daemon (compose hosts or sidecar).
- Every IPC message has an explicit version and size cap; auth/capability checks are tested for denial not just success.
- Detach/reattach survives client crash; daemon restart policy and persistence versioning are explicit.
- Terminfo/scripts are release assets shipped with packages; install helpers for SSH remote hosts.
- Use real PTY integration tests; fuzz IPC frames/event streams; measure daemon latency/backpressure.

## Quality gates

- PTY app matrix (vim/tmux/fzf/dialog/htop), detach/reattach, layout/persistence, IPC auth/capability/fuzz, hostile shell-integration names, daemon systemd hardening smoke.

## IPC, permissions and shell-integration detail

- **Control surface (versioned):** session/tab/pane list/create/close/focus/move/resize/zoom, spawn (argv/cwd/env/size/profile), send text (paste semantics) / send keys (encoded key names), read screen (ranges/plain text/command blocks), watch events, set title/colors, clipboard request, plugin supervisor calls, MCP tool bridge. All requests carry version/size cap/timeouts; responses/events are bounded and backpressured.
- **Events:** throttled output/screen-changed, OSC 133 command-started/finished/prompt, OSC 7 cwd, title/bell/attention, pane/tab/session lifecycle, resize/focus, client connect/disconnect, plugin/control audit. Event resume/sequence optional for watchers.
- **Permissions:** peer UID (`SO_PEERCRED`/`LOCAL_PEERCRED`/`getpeereid`) or Windows pipe identity + per-client token; capability grants (read screen, send input, spawn, clipboard, plugins); read-only clients; own-pane/tab scoping for agents; confirmations for privileged actions; audit log.
- **Shell integration:** scripts for bash, zsh, fish, nushell, PowerShell and an SSH terminfo/integration helper; emit sanitized OSC 7/9;4/133 (prompt/command/exit); install helpers copy/export terminfo for remote hosts.
- **Persistence/systemd:** versioned layout/scrollback snapshots; systemd user unit hardening (`NoNewPrivileges`, `PrivateTmp`, `ProtectSystem`, `RestrictAddressFamilies`, `MemoryMax`/`TasksMax` where feasible); document daemon restart/reattach policy and sidecar plugin supervisor via IPC.
