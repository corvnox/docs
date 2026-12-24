# corvnox-extensions

**Layer:** Extension runtime and embedding · **Depends on:** types (plugin API/host/SDK); public kernel/session APIs only for `corvnox-ffi` · **Consumed by:** app hosts, plugin authors, external embedders (daemon via injected trait/sidecar, no direct dependency).

**Code layout:** [RFMT](../../40-standards/05-code-structure.md).

## Structural tree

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

## What belongs where

- Plugin API (WIT world, manifests, capability names, events/UI message types), sandboxed host runtime (Wasmtime/Extism, fuel/epoch/memory, broker, packages, signatures, permissions, storage quotas, crash supervisor), Rust SDK and examples.
- C ABI embedding crate (`corvnox-ffi`): opaque handles, versioned functions, panic catching, C header; not for loading native third-party plugins.

## Contracts and boundaries

- No ambient FS/network/process/clipboard/screen: every host function checks capability + quota + validation; broker traits live in `types` so hosts inject them without a session-repo cycle. UI is host-rendered cell buffers/overlays with provenance.
- No kernel/render internals exposed to plugins; only versioned messages/contracts; no Rust ABI/structs across plugin boundary; no native third-party `cdylib`.
- `unsafe` only in FFI crate; no unwinding across FFI; host supports API N/N-1 with compatibility tests.
- Plugin updates never silently expand permissions; local dev path mode, signing/lockfile for distributed packages.

## Construction manual

- Add host functions as capability-gated WIT calls + broker validation + tests for grant, deny, timeout, malformed input.
- First-party plugins in `examples/` use the same API as third parties; keep examples compiling in CI.
- FFI surface stays minimal/opaque; test from C; document lifetimes/ownership; no panics across boundary.
- No marketplace/registry launch before signing, permission review, reproducible builds, removal policy.
- Out-of-process helpers (media/LSP) use IPC/JSON-RPC with explicit capabilities, not this native ABI.

## Quality gates

- WIT compatibility (N/N-1), permission denial/revoke/update re-prompt, timeout/crash quarantine, host-call fuzz, C ABI smoke, example plugins build/test.

## WIT host surface and manifest

- **Host WIT surface (v1):** events subscription/filter, list/get pane-info, read-screen/range/format, get-command-block, send-text/send-keys (own pane), spawn-pane (confirmed), register status item (cell buffer), palette entry, keybinding or declarative overlay, notifications (rate-limited), clipboard read/write per MIME (capability), open-url (validated), plugin storage (quota), media decode (capability/sandbox). Each call returns typed errors, enforces capability/quota/timeout and is audited.
- **Manifest and registry:** lockfile/hash pinning, signature verification and permission store (atomic cache); manifest fields and lifecycle semantics are in [Plugin model](../../10-architecture/04-plugin-model.md); dev CLI is `corvnox plugin new/build/test/lint`.
