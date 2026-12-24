# Plugin and extension model

Extensibility is layered so the terminal stays fast and safe. Each level has a different trust model; a plugin never gets ambient authority or raw kernel references.

## Levels

| Level | Artifact | Runtime | Trust | Capabilities |
|---|---|---|---|---|
| 0 | Theme, keymap, workflow, profile, layout, shader preset | Data/config | None (validated data) | None |
| 1 | Lua/Rhai config script (trusted user) | Embedded interpreter | Full user trust; warned | Host API as user configuration |
| 2 | WASM component plugin | wasmtime/Extism, worker thread | Untrusted, sandboxed | Manifest + user grants |
| 3 | Out-of-process helper (native/media/LSP) | OS process, JSON-RPC | OS user; optional sandbox | Explicit bridge calls |
| 4 | C ABI embedding (`corvnox-ffi`) | Host app process | Host-controlled | Embedding API |

## Plugin API (level 2)

- **Contract:** WIT world/interface (component model, WASI 0.2) versioned semantically; host supports N and N-1; JSON-RPC equivalent for out-of-process. No Rust ABI/structs across the boundary.
- **Manifest:** id, name, version, api range, entrypoint, permissions, UI surfaces, update source, checksum/signature, license.
- **Capabilities (default deny):** observe pane/tab (own|tab|all), read screen (ranges, throttled), events subscription (filtered), send text/keys (own pane), spawn pane/command (confirmed), clipboard read/write (MIME-scoped), notifications (rate-limited), open URL (validated), media decode (sandboxed), plugin storage (quota), network (denied by default).
- **Events:** OSC 133 prompt/command start/finish/exit, OSC 7 cwd, title, bell, pane/tab/session lifecycle, resize/focus, command palette actions, clipboard/link policy requests, output-throttled notifications.
- **UI surfaces:** host-rendered status items (cell buffer rows/cols + styled cells), sidebars/docks, overlay popups with provenance label, palette entries, keybindings, settings panels using declarative widgets. No arbitrary native UI, no password-prompt spoofing.
- **Limits:** memory cap, fuel/epoch timeouts per call/event, event coalescing, isolation on worker threads, crash quarantine and reload, isolated state directory, logs tagged by plugin id, no access to parser/render/UI threads.
- **Lifecycle:** install (review permissions), load, enable/disable, update (re-prompt on new permissions), revoke, uninstall/cleanup; dev mode from local path; first-party plugins dogfood the same API.

## Host architecture (inside `corvnox-extensions`)

- `corvnox-plugin-api`: WIT files, generated bindings, manifest/schema, event/UI message types, version constants.
- `corvnox-plugin-host`: Wasmtime (or Extism) runtime, capability broker, package/registry client, signature verification, permission store, event router, storage quotas, crash supervisor.
- `corvnox-plugin-sdk`: Rust helpers/macros, templates, examples, test harness with mocked capabilities and headless session.
- `corvnox-ffi`: C ABI for embedding (not for loading third-party plugins); opaque handles, versioned functions, panic catching, `include/corvnox.h`.

## Security and distribution

- Untrusted plugin code never runs in the terminal process state; host functions validate paths/URLs/sizes/commands and enforce capability + quota.
- No silent permission expansion on update; user sees plain-language permissions; revoke immediate; audit log.
- Signing/checksums and lockfile for downloaded plugins; reproducible builds; registry review/removal policy before any marketplace.
- Plugins can call the same control API as other clients with scoped tokens, instead of privileged in-process shortcuts.
- Plugin API stability is a release contract: compatibility tests, deprecation policy, changelog and security-model review (`40-standards/02-security-model.md`).
- Excluded: native third-party `cdylib` plugins with raw Rust types, ambient filesystem/network/process access, arbitrary UI windows impersonating system dialogs, direct kernel mutations, plugin code on parser/render/UI threads, and a marketplace before signing + capability review.

## Lessons from 2026 terminal extension systems

- **kitty:** kittens are separate Python processes plus a remote-control socket, watchers (`on_close`, `on_cwd_change`, `on_resize`, `on_focus_change`), custom shaders, markers and sessions. Great power/automation; permissions are broad (can read screen/send input), so it is not a sandbox model.
- **WezTerm:** Lua config as API plus Lua plugins fetched/updated with `wezterm.plugin.require`/`update`; excellent DX and event hooks, but Lua has full process authority and is not a security boundary.
- **Zellij:** Rust plugins compiled to WASM (`zellij-tile`) with a permission model, plugin manager, built-in UI components and `zellij pipe` messaging. 0.46 brought breaking `zellij-tile` changes — versioning/backward compatibility must be designed, not patched later.
- **Contour:** sandboxed WASM status-line extensions plus typed control API/CLI and `contour mcp` (`--read-only`, `--allow-all-tabs`) and tmux control-mode gateway; good reference for scoped agent access and narrow extension surfaces.
- **tmux/iTerm2/Windows Terminal/Hyper/Tabby:** tmux plugins are shell scripts with full user privileges (TPM); iTerm2 exposes a Python websocket API; Windows Terminal uses declarative JSON fragments (no code runtime); Hyper/Tabby use JS/Electron plugins (flexible UI, heavy/slow). Corvnox takes declarative packs + WASM capabilities + out-of-process for native needs.
