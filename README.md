# Corvnox Terminal — Construction Manual (EN/ES)

Bilingual definitions and repository construction manuals for the **Corvnox** organization: modular terminal platform, minimal trusted kernel, extensible capabilities, images/media, configurable UI chrome and a bare-console tier.

**Org:** https://github.com/corvnox · **Snapshot:** 2026-12-23 · **Language:** English · Español

## Section subindexes / Subíndices de sección

| Area / Área | English index | Índice en español |
|---|---|---|
| Foundations / Fundamentos | [open index](en/00-foundations/00-index.md) | [abrir índice](es/00-foundations/00-index.md) |
| Architecture / Arquitectura | [open index](en/10-architecture/00-index.md) | [abrir índice](es/10-architecture/00-index.md) |
| Repositories / Repositorios | [open index](en/20-repos/00-index.md) | [abrir índice](es/20-repos/00-index.md) |
| Customization / Personalización | [open index](en/30-customization/00-index.md) | [abrir índice](es/30-customization/00-index.md) |
| Standards / Estándares | [open index](en/40-standards/00-index.md) | [abrir índice](es/40-standards/00-index.md) |

## Rules / Reglas

1. Every document is **<=100 lines**; EN and ES mirror the same paths and change together.
2. If an aspect needs multiple documents, they live in a folder with a short `00-index.md` that links them first.
3. New, renamed or removed docs must be linked from their section subindex (and group subindex for repos) and validated for line limits, links and parity.
4. Repository manuals follow the common template: purpose/layer, structural tree, what belongs where, contracts/boundaries, construction manual, quality gates.
5. The `docs` meta repo owns docs, ADRs, governance, templates and reusable CI; product repos never depend on it as a runtime crate.
6. Repo names are single words (no `corvnox-` prefix and no hyphenated compounds such as `app-window` or `render-gpu`); crate directories are short too, while `corvnox-*` is only a Cargo package/import name. Single-crate repos use root `Cargo.toml` + `src/`; multi-crate workspaces use short crate directories (see [repo index](en/20-repos/00-index.md)).
