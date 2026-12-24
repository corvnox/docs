# Language strategy — Rust-first, open to other languages later

## Rule

All product code — kernel, parser, renderer, platform adapters, session/daemon, apps, CLI, plugin host — is **Rust** (edition 2024, pinned toolchain, MSRV declared in every repo). Core crates stay portable and preferably `no_std + alloc` where practical. No second implementation in another language.

## Extension ladder (how non-Rust joins)

| Level | Mechanism | Trust | Use for | When |
|---|---|---|---|---|
| 0 | Declarative packs: TOML/KDL themes, keymaps, workflows, profiles, layouts, shaders | Data only | Most customization; no code execution | v1 |
| 1 | Trusted user scripting: Lua (mlua) or Rhai in config | Full user trust; not a sandbox | Dynamic keymaps/prompts/workflows | v1.x |
| 2 | Sandboxed plugins: WebAssembly component model (WIT + WASI 0.2) via wasmtime or Extism | Untrusted; capability-gated | Status widgets, command blocks, themes, integrations, media previews | v1.x/v2 |
| 3 | Out-of-process helpers: JSON-RPC over Unix socket/stdio/named pipe | OS process; optionally sandboxed | Native libraries, media decoders, language servers, external tools | v2 |
| 4 | C ABI embedding (`corvnox-ffi`) + WASM core | Host-defined | IDEs, editors, Python/Go/TS/other-language bindings, embedding | v2+/long term |

Explicitly rejected: third-party native dynamic libraries loaded into the terminal process (unstable Rust ABI, crash/security risk). `corvnox-extensions` owns levels 2-4.

## Rationale and interop constraints

- Rust provides memory safety, predictable performance, FFI/WASM tooling and one build system.
- WASM components (WIT interfaces) are language-neutral: plugins can later be written in Rust, C, Go, JS/TS or Python without host rewrites. Version the WIT interface and support N/N-1.
- Out-of-process JSON-RPC handles native codecs, system SDKs and GPU APIs WASM cannot reach, with crash isolation. Calls carry explicit capabilities; sandbox with OS primitives where possible (Landlock/seccomp, AppContainer, seatbelt); no network by default.
- C ABI (`corvnox-ffi`) is the stable embedding boundary: opaque handles, versioned functions/structs, panic-safe `catch_unwind`, no unwinding across FFI, C header tested from a C smoke test. Language bindings are generated or wrapped outside the core.
- Shell integration scripts are shell-native (bash/zsh/fish/nushell/PowerShell) assets, sanitized and fuzzed, not core logic.
- Web UI/CSS/TS glue in `corvnox-app-web` is minimal build/loader/accessibility code; terminal logic stays Rust/WASM.
- Every host function has typed schema, validation, quotas, timeouts and capability checks. Serialization is explicit and versioned (WIT/JSON); unknown fields tolerated per policy; no secrets logged.
- No `unsafe` outside `corvnox-platform`/`corvnox-ffi`; FFI boundaries tested from C and sanitized.
- Guest SDKs must be compatible with the host license (see `03-licensing.md`); WASM plugins declare their license in the manifest.
- The optional MCP/agent bridge is an IPC/client layer, not a backdoor: scoped read/send/spawn capabilities, confirmations, audit log. Terminal output is untrusted input for agents (prompt-injection aware).

## Medium/long-term roadmap

1. **Now:** Rust core, declarative config/themes; no runtime plugins.
2. **Medium:** trusted Lua/Rhai config hooks; WASM plugin API 1.0 with manifests, permissions, signing/dev CLI; out-of-process media decoder.
3. **Long:** stable C ABI headers and official bindings (Python/Go/TS); multi-language plugin SDKs documented; component registry with capability review; optional MCP/agent bridge for languages that speak MCP.
4. **Never:** ambient-authority native plugins, ABI-by-Rust-structs, or a second kernel/parser in another language.

## Snapshot tooling and guest paths

- Pinned interop crates and toolchain versions live in [Technology stack](../10-architecture/07-tech-stack.md); update them there first.
- Guest-language path (medium/long term): Rust first-class SDK; C/C++ via WASI SDK components; Go/JS/TS/Python via component-model toolchains when they can produce a WIT component and pass the compatibility/capability test suite. No guest language is "supported" until it has a documented example, capability tests and a CI build; the host supports API N and N-1.
