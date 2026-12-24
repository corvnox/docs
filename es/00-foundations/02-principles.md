# Principios — invariantes no negociables

Estas reglas aplican a cada repositorio, PR y ADR. Romper una exige un ADR explícito aprobado por el mantenedor.

## Arquitectura

1. **Kernel confiable mínimo.** `corvnox-kernel` depende solo de `corvnox-types`, `corvnox-text` y `corvnox-vt`; la codificación de entrada vive en el repo separado `corvnox-input`. Sin SO, filesystem, red, GPU, ventanas, runtime async, runtime de plugins ni reloj. Sin `unsafe`.
2. **Dependencias en una dirección.** `types → text → vt → kernel → protocol/render/session → adapters → hosts`; `input` depende de `types` y lo componen hosts/session. El núcleo nunca importa renderer, plataforma ni apps. CI verifica `cargo tree`/bans.
3. **Snapshot de entrada, daño de salida.** Los renderizadores consumen snapshot inmutable + damage y nunca mutan ni bloquean el kernel mientras dibujan.
4. **Adaptadores detrás de traits.** PTY, ventana, GPU, clipboard, fuentes, notificaciones, media y plugins son reemplazables; los tests usan implementaciones replay/null/software.
5. **Headless primero.** Parser, pantalla, codificación de entrada, config, políticas y eventos de plugins deben poder probarse sin PTY, GPU ni ventana.

## Corrección y compatibilidad

6. **Parser streaming y acotado.** Los chunks pueden cortar en cualquier byte; OSC/DCS/APC se streamean o se limitan; sin pánicos/`unwrap` en rutas de entrada; sin inventar secuencias/modos.
7. **Las celdas son clusters de grafemas.** La política de ancho (ambiguo, CJK, emoji ZWJ/VS16, combinantes) es explícita y testeada; nunca contar bytes o `char`s para columnas.
8. **Protocolos modernos opt-in.** Teclado/gráficos Kitty, salida sincronizada (`?2026`), clustering de grafemas (`?2027`), mouse, foco y pegado con brackets se negocian; el legado sigue siendo default.
9. **La compatibilidad se construye.** Entradas terminfo, fallback `xterm-256color`, anidamiento tmux/SSH y matrices de apps reales son criterios de release.

## Seguridad y recursos

10. **Salida no confiable.** Clipboard (OSC 52/5522), enlaces (OSC 8), pegado, títulos, notificaciones, imágenes/media y llamadas a plugins tienen política; los defaults están en `40-standards/02-security-model.md`.
11. **Capacidades, no autoridad ambiental.** Clientes, plugins y decodificadores reciben permisos explícitos; nada de acceso silencioso a filesystem/red/procesos/clipboard.
12. **Acotar todo.** Parámetros, payloads, scrollback, bytes/dimensiones/frames de imagen, CPU/memoria/tiempo de plugins, colas IPC, tamaño de pegado, duración de media.
13. **`unsafe` está aislado.** Solo crates de plataforma/FFI; cada bloque tiene `// SAFETY:` y tests/sanitizers cuando sea posible.

## Producto y proceso

14. **La config es dato validado y recargado atómicamente.** Una recarga inválida conserva la última config buena. El chrome (barra de título, transparencia, acrílico, pestañas) sale de config con fallbacks por SO.
15. **Plugins versionados y aislados.** Packs declarativos → scripts confiables → capacidades WASM → helpers fuera de proceso. Sin ABI nativa de terceros.
16. **Rendimiento con control.** Cada optimización necesita medición antes/después; los presupuestos se verifican en CI; sin números no hay afirmaciones.
17. **Fuentes antes que memoria.** Afirmaciones de protocolos/versiones citan spec, código upstream o test. Marcar la incertidumbre explícitamente.
18. **Disciplina de alcance.** Entregar el camino del núcleo antes del marketplace, reproductor de video completo o clon de tmux (ver `10-architecture/05-roadmap.md`).
