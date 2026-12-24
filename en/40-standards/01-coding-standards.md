# Coding standards — every repository

**Code layout is normative:** every `src/` follows [RFMT](05-code-structure.md) (responsibility folders, wiring-only `mod.rs`, no `utils.rs`/`helpers.rs` dumping grounds).

## Repository anatomy (minimum)

```
<repo>/
  Cargo.toml            # single package OR workspace with members
  Cargo.lock            # committed (binaries/apps; libraries decide by policy)
  rust-toolchain.toml   # pinned toolchain; MSRV declared in Cargo.toml
  README.md             # purpose, layer, deps, build/test, license line
  LICENSE / NOTICE      # per ADR-0003; SPDX headers in files
  deny.toml             # license/duplicate/advisory policy
  src/...               # single-crate repo (RFMT layout inside src)
  tests/                # integration/golden (single-crate repo)
  OR (multi-crate workspace, e.g. temporary libs)
  crates/<member>/src/  # short member directory; never prefix with corvnox-
  <member>/Cargo.toml   # package name stays namespaced (corvnox-*)
  <member>/tests/       # unit/integration/golden
  <member>/benches/     # when performance-sensitive
  docs/                 # module docs/ADRs if not in docs meta repo
  .github/workflows/ci.yml # calls reusable workflow from docs meta repo
```

Rules: prefer a single root crate (`src/`) unless multiple publishable/boundary crates are needed (kernel, input, cli, render, platform and session are single-crate); multi-crate workspace member directories are short (`crates/<name>` or `<name>`) and never carry `corvnox-`; package names stay namespaced (`corvnox-*`). One clear purpose/boundary per crate (internal modules follow RFMT); no cyclic deps; `#![forbid(unsafe_code)]` except platform backend modules (`platform/src/unix/`, etc.) and the extensions FFI part, each with `// SAFETY:`; keep `pub` surface minimal; no `prelude` glob re-exports in core; errors typed.

## Rust rules

- Edition 2024; pinned toolchain; MSRV tested in CI; workspace lint config: `clippy::all`, selected `pedantic`, `unwrap_used`/`expect_used`/`panic` denied in core/kernel/parser/decoders/plugin host/IPC.
- No panics on untrusted input: use checked arithmetic, `get`, `try_from`, explicit limits. `unwrap` allowed only in tests/build scripts/examples with justification.
- Error model: `thiserror` in libraries, `anyhow` only in binaries; error types carry path/context; never swallow errors silently; protocol errors are values, not panics.
- Async: not in core; `tokio` only in daemon/IPC/media/plugin-host edges; bounded channels; no locks across `.await`; cancellation/backpressure everywhere.
- `unsafe`: only in platform backend modules (`platform/src/unix/`, etc.) and the extensions repo FFI part; each block `// SAFETY:` with invariants; Miri/ASan/UBSan where feasible; no `unsafe` in core crates.
- Dependencies: minimal, justified in PR; pin heavy/unstable crates exactly; `cargo-deny`/audit; no duplicate major versions without ADR; feature-gate optional codecs/media/plugins/platforms in separate crates; license allowlist.
- No hidden global state: clocks, randomness, env, fs and network are injected via traits; deterministic tests.
- Public API docs (`missing_docs` for libraries), examples compile, `cargo doc` clean; no emojis in source/docs unless requested.

## Repo-specific conventions

- **Kernel/VT:** bounded parser, protocol handlers registered by table; no graphics/OS/render types; golden tests with chunk splits; property tests for reflow/damage/selection.
- **Render:** renderer contract traits; software fallback; GPU backend behind feature/repo; no screen mutation; golden pixels and damage-equivalence tests.
- **Graphics/media:** decoders stream/limit before allocation; off-thread; quotas/policy objects explicit; hostile fixtures and fuzz targets.
- **Platform/extensions:** OS/FFI only; capability broker; no ambient authority; deny/timeout/crash tests.
- **Apps:** only place with OS UI/window/GPU/KMS; keep business logic in libraries; startup/latency tests.

## Commits, PRs, docs

- Conventional commits (`feat(scope):`, `fix(scope):`, `docs:`, `refactor:`, `test:`, `chore:`) or org equivalent; imperative, explain why.
- PR must state: problem, change, layer/repo affected, tests run, perf evidence (if perf), security impact (if input/clipboard/file/plugin/IPC), docs updated.
- No unrelated refactors; no generated files committed unless required (lockfile, generated bindings with script); no secrets.
- ADRs for architecture decisions in `corvnox` repo (template); link ADR in PR; update affected bilingual docs (`docs/en`, `docs/es`) in the same PR.
- Code review checklist: boundaries/direction, bounds/panics, Unicode/width, input modes reset, quotas/policy, errors, tests, perf, docs, license headers.

## Definition of done

Compiles on all target platforms in CI; fmt/clippy/test/deny/deps checks pass; new behavior has tests (unit + golden/fixture/fuzz as appropriate); security/perf gates addressed; docs (README/doc comments/ADRs) updated; no `TODO` without issue reference.

## Tooling and version policy

Required checks, release gates and SemVer/compatibility rules live in [Governance](04-governance.md); pinned crate and tool versions are in [Tech stack](../10-architecture/07-tech-stack.md); test harnesses and validation commands are in [Testing](03-testing.md).
