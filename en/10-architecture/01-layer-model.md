# Layer model and dependency direction

## Layers (top depends on bottom; never the reverse)

```
┌────────────────────────────────────────────────────────────────────────────┐
│ Hosts / apps      corvnox-app-window · app-console · app-web · cli          │
├────────────────────────────────────────────────────────────────────────────┤
│ Runtime           session (tabs/panes/daemon/shell) · config · ipc         │
│ Extensions        plugins (API/host/SDK) · ffi                              │
├────────────────────────────────────────────────────────────────────────────┤
│ Adapters          platform (pty/unix/windows/macos/serial)                  │
│                   render + render-gpu + text · graphics · media             │
├────────────────────────────────────────────────────────────────────────────┤
│ Kernel            corvnox-kernel: screen/grid/modes/scrollback/reflow/      │
│                   selection/marks/damage + input encoding (minimal core)    │
├────────────────────────────────────────────────────────────────────────────┤
│ Protocol/text     corvnox-vt: DFA parser, sequence codecs, UTF-8,           │
│                   grapheme/width/bidi policy                                │
├────────────────────────────────────────────────────────────────────────────┤
│ Primitives        corvnox-types: ids, geometry, colors, attrs, events, wire │
└────────────────────────────────────────────────────────────────────────────┘
```

## Data flow

**Output (PTY → pixels):** `PtyHandle::read` → bytes → UTF-8 decode → `corvnox-vt` parser DFA → sink/actions → `corvnox-kernel` protocol dispatch → screen mutations + events/replies + damage → session snapshot → renderer (`FrameInput`) → GPU or software surface.

**Input (keys → PTY):** host key/mouse/IME events → `corvnox-kernel` input encoder (legacy, modifyOtherKeys, Kitty keyboard, mouse modes, paste wrapper) using an atomic `InputModes` snapshot → `PtyHandle::write`.

**Graphics/media:** `corvnox-kernel` protocol handlers emit image payloads/descriptors/events (typed in `corvnox-types`) → session/host routes them to `corvnox-graphics`, which decodes in bounded workers and owns `ImageStore`/placements → renderer composites; `corvnox-media` adds a pluggable local media plane with protocol transport fallbacks.

**Extensions/control:** plugins (WASM) or control clients (IPC) exchange versioned messages with the session/daemon; they never receive kernel references. UI surfaces are host-rendered cell buffers/declarative overlays with provenance.

## Trust boundary

- **Trusted minimal core:** `types`, `vt`, `kernel`. It is deterministic, pure, `unsafe`-free and testable headless.
- **Trusted adapters:** platform, render, graphics decoders, media, session, daemon, apps — trusted code, but still enforce quotas/policies for untrusted input.
- **Untrusted inputs:** PTY bytes, image/media payloads, plugin code/messages, remote IPC clients, saved state, themes/config imports from third parties.
- **Capability broker:** plugins and clients receive explicit capabilities; audio/video/network file access is denied by default.

## Repository graph (no cycles)

```text
corvnox-types                         # no internal deps; every crate depends on it
  ├── corvnox-vt                      # parser + text/Unicode policy
  │     └── corvnox-kernel            # minimal core (screen/protocol/input); types + vt only
  │            ├── corvnox-render     # contract/software/text + render-gpu (uses kernel read-only view)
  │            └── corvnox-session    # crates: session, ipc, daemon, shell-integration
  │                  ├── corvnox-config   # schema/themes; consumed by session/apps/cli
  │                  └── corvnox-graphics # image protocols/store; media builds on it
  │                        └── corvnox-media
  ├── corvnox-platform                # pty/unix/windows/macos/replay; implements PTY traits
  ├── corvnox-extensions              # plugin api/host/sdk; ffi uses public kernel/session APIs
  └── top hosts: corvnox-app-window · corvnox-app-console · corvnox-app-web · corvnox-cli
        (compose types/vt/kernel/render/session/config/platform/ipc/extensions as needed)
```

## Rules

1. `corvnox-kernel` never depends on `render`, `platform`, `session`, `config`, `ipc`, plugins, async runtimes or clocks.
2. Renderer consumes `FrameInput` (read-only snapshot + damage); kernel never calls renderer.
3. `corvnox-session` owns PTYs and screen instances; UI hosts are clients (in-process direct mode or daemon IPC).
4. Protocol semantics stay out of the parser state machine: handlers live in kernel/protocol modules registered by dispatch table.
5. CI enforces dependency direction (`cargo tree` / bans), `unsafe` confinement and feature matrix.
6. Extensions depend on `types` (plus public kernel/session APIs only for `corvnox-ffi`); session/daemon never import extensions. Plugin hosting is composed by app hosts or run as a sidecar through IPC/capability traits.
