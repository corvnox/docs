# Governance, releases and contribution

## Repository ownership and dependency policy

- Naming rule: repos live in the `corvnox` org with single-word names (`kernel`, `input`, `cli`, `render`, `platform`, `session`, `libs`, `docs`; future `types`, `text`, `vt`, `window`, `console`, `web`, `gpu`, ...), never `corvnox-*`, `app-*` or `*-gpu` compounds. Crate directories under `crates/` also omit the prefix; single-crate repos keep `Cargo.toml` + `src/` at root. `corvnox-*` is reserved for Cargo package names and imports.
- Each repo has a named owner/CODEOWNERS. `docs` (meta) owns docs, ADR process, templates and reusable CI. Changes to a repo's public dependency edges or layer require an ADR.
- Dependency direction and `unsafe` confinement are enforced in CI, not by convention alone. Adding a new repo requires: purpose, layer, owner, README with manual, CI calling org workflow, license/notice, dependency list.
- Shared CI/reusable workflows live in `docs` (meta); each repo's workflow calls them and pins actions by commit SHA.

## Required CI checks (branch protection on every repo)

1. `fmt --check`, `clippy --all-targets -- -D warnings` (workspace/features as configured).
2. `cargo test` (unit/golden/integration relevant to the crate) + platform compile matrix.
3. `cargo deny check` (licenses/advisories/sources/duplicates) and `cargo audit`.
4. Dependency-direction + unsafe-confinement + forbidden patterns check.
5. Docs/link check (bilingual docs in `corvnox`); no secrets scan (`gitleaks`/similar).
6. For kernel/VT/render/graphics/platform/extensions/apps: their targeted golden/fuzz-smoke/benchmark/security tests from the repo manual.
7. At least one review approval; CODEOWNERS approval for boundary/security changes; no force-push to main; linear history/squash or merge queue policy per repo.

## Versioning and releases

- Public library crates follow SemVer; host plugins use API version N/N-1; wire/IPC schemas and plugin manifests carry explicit versions; config schema has migrations.
- Releases: nightly/rolling for apps (`window`, `console`, `web`, `cli`), stable semver for libraries/crates/plugins; tags `vX.Y.Z`; release notes with changes, known issues, security section, conformance/benchmark summary and feature/platform matrix.
- Artifacts: checksums, signatures, SBOM, reproducible build instructions, NOTICE/license files; never publish unsigned binaries without checksums.
- Breaking changes: deprecation window at least one minor release; ADR/upgrade notes; compatibility tests for old plugin binaries/config files.
- Security: private disclosure contact in `SECURITY.md`, 90-day coordinated disclosure target, advisories + backports for supported releases, credit; security fixes do not wait for feature trains.

## ADR process

- ADR template in `corvnox/adr/0000-template.md`; number sequentially (`ADR-0001`...), status proposed/accepted/superseded/rejected; context, decision, consequences, alternatives, evidence.
- Needed for: repo/layer boundaries, parser/engine choice, storage/grid representation, renderer/GPU stack, config format, plugin runtime/capabilities, IPC/agent scope, license, platform order, security defaults, protocol support promises.
- ADRs and bilingual docs are updated in the same PR as the implementing change; rejected ADRs stay in history.

## Contributing

- `CONTRIBUTING.md` in each repo (or link to org): setup, build/test commands, coding standards, PR template, review expectations, where to ask questions, code of conduct.
- Small, focused PRs; tests and docs with behavior changes; no unrelated refactors; no generated noise; no secrets; follow `40-standards/01-coding-standards.md`.
- Contributors must have DCO sign-off (or CLA if the chosen license requires it for exceptions). First-time contributors get labeled issues and a mentor path.
- Translation and docs: English and Spanish are updated in the same PR; size, index and link rules live in the documentation governance section below and in [docs/README.md](../../README.md).

## Decision log for this repo

- **License:** accepted ADR-0003 (`00-foundations/03-licensing.md`): GPL-3.0-or-later for code, CC BY-SA 4.0 for docs; GPL permits commercial use.
- **Product name:** `Corvnox Terminal` is a working name; rename via ADR before first release if needed.
- **Kernel meaning:** minimal terminal core (`corvnox-kernel`), not an OS kernel.

## Documentation governance and new-repo checklist

- Docs navigation rules live in [docs/README.md](../../README.md): the root README and [docs/README.md](../../README.md) link only to section subindexes, each subindex links every doc in its area, repo group indexes link every repo manual and no doc is orphaned.
- `scripts/check-docs.py` (planned in `corvnox`) will run in CI and enforce those rules (<=100 lines, EN/ES parity, local links, index coverage, no stray files). Any doc add/rename/remove updates the relevant subindex in the same PR.
- New repository checklist: purpose/layer/owner in governance/repos.md, README following the manual template, structural tree (no dumping-ground files), `Cargo.toml` workspace + pinned deps, LICENSE/NOTICE + SPDX headers (ADR-0003: GPL-3.0-or-later code, CC BY-SA 4.0 docs), `deny.toml`, `.github/workflows/ci.yml` calling the shared workflow pinned by SHA, CODEOWNERS, branch protection with required checks, initial tests/fuzz smoke and docs.
- Required ADRs to write before/at phase 0: ADR-0001 repo/workspace boundaries; ADR-0002 parser/engine (`vte`/`libghostty-vt`/own); ADR-0003 license; ADR-0004 renderer/GPU stack; ADR-0005 config formats/hot reload; ADR-0006 plugin runtime/capabilities; ADR-0007 IPC/agent scope; ADR-0008 media/video scope; ADR-0009 platform/console order; ADR-0010 security defaults.

## Release packaging, accessibility and localization

- **Packaging:** Linux packages (distro packages, AppImage; Flatpak with notes on sandbox/PTY/GPU/DRM/console limitations), macOS `.app` bundle/notarization/hardened runtime, Windows MSIX/winget; CLI binaries plus man pages/shell completions; desktop entries/metadata; console host ships systemd units/scripts and is installed explicitly (not auto-enabled on unknown hardware).
- **Updates/privacy:** updates are opt-in, signed and verifiable; no silent binary replacement; telemetry/crash reporting off by default and explicit opt-in/redaction; docs disclose network behavior; SBOM/NOTICE/licenses shipped with artifacts.
- **Accessibility:** every interaction keyboard-reachable; AT-SPI (Linux), UI Automation (Windows), NSAccessibility (macOS), DOM/ARIA mirror (web); high contrast, reduced motion/transparency, color-blind-safe cues; screen reader access to terminal text/scrollback/command blocks; serial/console accessibility considered where feasible; contrast checker in CI.
- **Localization:** user-facing UI strings externalized (Fluent-style resources or gettext-compatible), locale-aware formatting, EN/ES docs parity; terminal content Unicode/bidi handling is separate from UI localization; shell-integration messages/notifications localizable with safe fallbacks to ASCII on serial/limited consoles.
- **Repo hygiene:** no generated build artifacts or secrets in git; lockfiles committed for binaries/apps; release tags signed/annotated per repo policy; changelog/release notes curated (not raw commit dumps).

## CI rollout

Initial repositories include only a minimal workflow running the local checks (`fmt`, `clippy`, `test`). Required checks, branch protection, `cargo deny`/audit, fuzzing, benchmarks and the full multi-platform matrix will be enabled at a later stage once the project is more consolidated, so early development is not blocked. Run the documented local checks before each push.
