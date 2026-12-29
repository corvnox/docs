# docs (meta repository)


**Layer:** Organization meta · **Depends on:** none · **Consumed by:** all repos (docs/templates/CI/governance).

**Code layout:** [RFMT](../40-standards/05-code-structure.md).

## Structural tree

```text
docs/                                 # this meta repository (org docs, process, shared CI)
├── README.md                         # org landing, product summary, repo table, docs link
├── LICENSE / NOTICE
├── CONTRIBUTING.md
├── SECURITY.md
├── CODE_OF_CONDUCT.md
├── docs/                             # bilingual construction manual (this folder)
│   ├── README.md                     # index of every document in EN + ES
│   ├── en/{00-foundations/,10-architecture/,20-repos/,30-customization/,40-standards/}
│   └── es/{00-foundations/,10-architecture/,20-repos/,30-customization/,40-standards/}
├── adr/{README.md,0000-template.md}  # ADR process/template (license, parser, render, config...)
├── rfc/{README.md,0000-template.md}  # protocol/product proposals
├── governance/{repos.md,releases.md,licensing.md,security.md}
├── templates/{repo/,crate/,plugin/,issue/,pr/}
├── .github/
│   ├── workflows/{ci.yml,ci-reusable.yml,release-reusable.yml}
│   ├── ISSUE_TEMPLATE/
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── CODEOWNERS
├── scripts/{check-docs.py,new-repo.sh,new-adr.sh}  # line limits, EN/ES parity, link checks
└── assets/{logo/,brand/}             # licensed brand assets
```

## What belongs where

- Org landing README, bilingual docs (this manual), ADR/RFC process, governance policies, repo/crate/plugin templates, reusable CI/release workflows, docs checks, brand assets.

## Contracts and boundaries

- No product code; no terminal implementation; product repos depend on this only for docs/process/CI, never as a runtime crate.
- Docs rules live in [docs/README.md](../../README.md) and are enforced by `scripts/check-docs.py` (run by `.github/workflows/ci.yml`): <=100 lines, EN/ES parity, valid relative links, updated section/group indexes, main index links only to section subindexes and no orphan docs.
- License decision is recorded via ADR-0003; governance docs must match LICENSE/NOTICE files in every repo.
- Templates enforce repo anatomy, README manual sections, license headers, CI call, and security/perf checklists.

## Construction manual

- Add a doc: create EN and ES versions in matching folders, link from the relevant section/group index, run docs checks.
- Add an ADR: copy template, number sequentially, status, consequences; update affected bilingual docs in same PR.
- Reusable CI pinned by commit SHA; repo workflows only call/pin, no duplicated logic.
- When creating a repo: use template, add to repo index/table, add CODEOWNERS, register in governance/repos.md.

## Quality gates

- Docs checks pass (line limits, links, EN/ES parity, index coverage); templates render; required checks and ADR log are current.
