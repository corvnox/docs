# Licensing — open code vs non-commercial restriction

**Status:** decided (ADR-0003 accepted): **Option A — GPL-3.0-or-later for code and CC BY-SA 4.0 for documentation**. GPL allows commercial use; this is intentional. Not legal advice.

## GPL and commercial use

GPL-3.0-or-later is **open source** and **allows commercial use**. It forbids proprietary derivatives: if you distribute the software or a derivative, the source must be available under GPL and users keep the same freedoms. Companies can sell support, hosting or services; they cannot close the code.

- Goal "open and copyleft, commercial use allowed" → **GPL-3.0-or-later** works.
- Goal "nobody may use it commercially" → GPL does **not** satisfy that. A non-commercial license is required; it is source-available, **not OSI open source**.

## Options

| Option | Code license | Docs license | Commercial use | Open Source (OSI) |
|---|---|---|---|---|
| A — Copyleft open source | GPL-3.0-or-later | CC BY-SA 4.0 | Allowed | Yes |
| B — Source-available non-commercial | PolyForm Noncommercial 1.0.0 | CC BY-NC-SA 4.0 | Not allowed (commercial license by request) | No |
| C — Permissive plus SaaS copyleft | Apache-2.0 or MIT + AGPL-3.0 for server/daemon | CC BY-SA 4.0 | Allowed | Yes |

## Decision (ADR-0003)

**Accepted: Option A.** All Corvnox product code is licensed **GPL-3.0-or-later**; documentation and diagrams are **CC BY-SA 4.0** unless a file states otherwise. Commercial use is permitted under GPL; the project imposes no non-commercial restriction. Plugins/SDK boundaries stay permissive-compatible where practical so third parties can choose their own licenses, while the host stays GPL.

Option B remains documented only as the rejected alternative; do not mix its terms into Corvnox repositories. Do not describe GPL as non-commercial anywhere in the org docs. A different license requires a superseding ADR and legal review.

## Rules for all repositories

1. One license per layer; do not mix GPL and non-commercial code inside the same workspace.
2. SPDX headers in source files (`// SPDX-License-Identifier: GPL-3.0-or-later`) and docs (`CC-BY-SA-4.0`); dual/combined files need explicit `OR`/`AND` and a stated policy; no file without an SPDX header. Root `LICENSE` and `NOTICE`; README states the license in one line.
3. Docs and diagrams are CC BY-SA 4.0; code snippets in docs inherit GPL-3.0-or-later.
4. Dependency allowlist: MIT, Apache-2.0, BSD-2/3-Clause, ISC, MPL-2.0 where compatible. LGPL/system libraries (FFmpeg, libdrm, fontconfig/FreeType, VTE-like) only dynamic/feature-gated/out-of-process with NOTICE and build instructions. GPL/AGPL only if the whole distributed work adopts it. SSPL/BUSL/Commons-Clause/unknown licenses require an ADR and legal review.
5. Fonts, emoji fonts, icons, themes and sample media keep their own licenses in `NOTICE`/asset folders (OFL, CC0, CC BY, etc., verified per asset); never assume a repository-level license covers bundled assets.
6. Plugins: the API must be compatible with the host; authors choose their own license, distributed plugins declare SPDX in the manifest, and any registry displays it. Plugin APIs/SDKs should be permissive-compatible (e.g. Apache-2.0/MIT) so third parties can choose their license while the host keeps its chosen license.
7. Exceptions/commercial licensing (Option B) require a CLA/DCO, a clear contact and legal review; do not promise exceptions before legal review.
8. Trademark/name policy is separate from the copyright license.
9. Enforcement: `cargo-deny` license/source/advisory policy, SPDX header check, NOTICE generation and asset provenance review in CI.
