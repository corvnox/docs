# Licencias — código abierto vs restricción de uso comercial

**Estado:** decidido (ADR-0003 aceptado): **Opción A — GPL-3.0-or-later para código y CC BY-SA 4.0 para documentación**. GPL permite uso comercial; es intencional. No es asesoría legal.

## GPL y uso comercial

GPL-3.0-or-later es **código abierto** y **permite uso comercial**. Prohíbe derivados propietarios: si distribuís el software o un derivado, el código debe estar disponible bajo GPL y los usuarios conservan las mismas libertades. Las empresas pueden vender soporte, hosting o servicios; no pueden cerrar el código.

- Objetivo "abierto y copyleft, permitiendo uso comercial" → **GPL-3.0-or-later** sirve.
- Objetivo "nadie puede usarlo comercialmente" → GPL **no** cumple eso. Se necesita una licencia non-commercial; es source-available, **no open source OSI**.

## Opciones

| Opción | Licencia de código | Licencia de docs | Uso comercial | Open Source (OSI) |
|---|---|---|---|---|
| A — Copyleft open source | GPL-3.0-or-later | CC BY-SA 4.0 | Permitido | Sí |
| B — Source-available no comercial | PolyForm Noncommercial 1.0.0 | CC BY-NC-SA 4.0 | No permitido (licencia comercial a pedido) | No |
| C — Permisiva + copyleft SaaS | Apache-2.0 o MIT + AGPL-3.0 para servidor/daemon | CC BY-SA 4.0 | Permitido | Sí |

## Decisión (ADR-0003)

**Aceptado: Opción A.** Todo el código de producto de Corvnox se licencia bajo **GPL-3.0-or-later**; la documentación y diagramas bajo **CC BY-SA 4.0** salvo que un archivo indique otra cosa. El uso comercial está permitido por GPL; el proyecto no impone restricción non-commercial. Las fronteras de plugins/SDK quedan compatibles con permisivas donde sea práctico para que terceros elijan su licencia, mientras el host sigue GPL.

La Opción B queda documentada solo como alternativa rechazada; no mezclar sus términos en repositorios Corvnox. No describir GPL como no comercial en ningún documento de la org. Otra licencia requiere un ADR que la reemplace y revisión legal.

## Reglas para todos los repositorios

1. Una licencia por capa; no mezclar código GPL y non-commercial en el mismo workspace.
2. Cabeceras SPDX en fuentes (`// SPDX-License-Identifier: GPL-3.0-or-later`) y docs (`CC-BY-SA-4.0`); archivos duales/combinados necesitan `OR`/`AND` explícito y política declarada; ningún archivo queda sin cabecera SPDX. `LICENSE` y `NOTICE` en raíz; el README indica la licencia en una línea.
3. Docs y diagramas: CC BY-SA 4.0; los fragmentos de código en docs heredan GPL-3.0-or-later.
4. Allowlist de dependencias: MIT, Apache-2.0, BSD-2/3-Clause, ISC, MPL-2.0 cuando sea compatible. Librerías LGPL/de sistema (FFmpeg, libdrm, fontconfig/FreeType, tipo VTE) solo dinámicas/feature-gated/fuera de proceso con NOTICE e instrucciones de build. GPL/AGPL solo si toda la obra distribuida lo adopta. Licencias SSPL/BUSL/Commons-Clause/desconocidas requieren ADR y revisión legal.
5. Fuentes, fuentes emoji, iconos, temas y media de ejemplo conservan sus licencias propias en `NOTICE`/carpetas de assets (OFL, CC0, CC BY, etc., verificadas por asset); nunca asumir que la licencia del repo cubre assets empaquetados.
6. Plugins: la API debe ser compatible con el host; el autor elige su licencia, los plugins distribuidos declaran SPDX en el manifest y cualquier registro la muestra. Las APIs/SDK de plugins deberían ser compatibles con permisivas (p. ej. Apache-2.0/MIT) para que terceros elijan su licencia, mientras el host mantiene la elegida.
7. Excepciones/licenciamiento comercial (Opción B) requieren CLA/DCO, contacto claro y revisión legal; no prometer excepciones antes de la revisión.
8. La política de marca/nombre es separada de la licencia de copyright.
9. Cumplimiento: política `cargo-deny` de licencias/fuentes/advisories, chequeo de cabeceras SPDX, generación de NOTICE y revisión de procedencia de assets en CI.
