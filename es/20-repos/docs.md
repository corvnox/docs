# docs (meta repositorio)


**Capa:** Meta de la organización · **Depende de:** nada · **Usado por:** todos los repos (docs/templates/CI/gobernanza).

**Layout de código:** [RFMT](../40-standards/05-code-structure.md).

## Árbol estructural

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

## Qué va en cada parte

- README de landing de org, docs bilingües (este manual), proceso ADR/RFC, políticas de gobernanza, templates de repo/crate/plugin, workflows reutilizables de CI/release, chequeos de docs, assets de marca.

## Contratos y fronteras

- Sin código de producto; sin implementación de terminal; los repos de producto dependen de este solo para docs/proceso/CI, nunca como crate de runtime.
- Las reglas de docs viven en [docs/README.md](../../README.md) y las verifica `scripts/check-docs.py` (ejecutado por `.github/workflows/ci.yml`): <=100 líneas, paridad EN/ES, enlaces relativos válidos, índices de sección/grupo actualizados, índice principal solo con subíndices de sección y sin docs huérfanos.
- La decisión de licencia se registra vía ADR-0003; los docs de gobernanza deben coincidir con LICENSE/NOTICE de cada repo.
- Los templates imponen anatomía de repo, secciones del manual en README, cabeceras de licencia, llamada a CI y checklists de seguridad/rendimiento.

## Manual de construcción

- Agregar un doc: crear versiones EN y ES en carpetas equivalentes, enlazar desde el índice de sección/grupo correspondiente, correr chequeos de docs.
- Agregar un ADR: copiar template, numerar secuencial, estado, consecuencias; actualizar docs bilingües afectadas en el mismo PR.
- CI reutilizable fijado por commit SHA; los workflows de repo solo llaman/pinnean, sin lógica duplicada.
- Al crear un repo: usar template, agregar al índice/tabla de repos, CODEOWNERS, registrar en governance/repos.md.

## Puertas de calidad

- Chequeos de docs pasan (límites de líneas, links, paridad EN/ES, cobertura de índices); templates renderizan; checks obligatorios y ADR log al día.
