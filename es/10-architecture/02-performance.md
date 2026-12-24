# Rendimiento — definición, presupuestos y controles

"Rápida" es una promesa medible, no un adjetivo. Optimizamos todo el camino: lectura del PTY → parser → mutación de pantalla → damage → render → present, más arranque, memoria, imágenes y media.

## Presupuestos (objetivos iniciales; ajustar por hardware y release)

| Dimensión | Objetivo | Medición |
|---|---|---|
| Arranque a prompt usable | < 150 ms en caliente, < 300 ms en frío | `hyperfine`, timestamps a OSC 133 A / primer present |
| Latencia tecla-a-fotón | <= 1 frame; p95 dentro del refresh bajo carga | fotodiodo/cámara lenta; key→present instrumentado validado con presentation-time |
| Eco bajo carga | sin inanición de entrada mientras corre `yes`/build | tipeo scripteado + carga de fondo, p50/p95/p99 |
| Throughput | decenas de MB/s ASCII, fuerte en escapes/UTF-8 | patrones vtebench/termbench, `cat`/`yes`, headless vs ventana |
| Tiempo de frame | p95 < 16.6 ms @60Hz (u < 8.3 ms @120Hz) TUI completa; sin drops al scrollear | profilers GPU/CPU, present timing |
| CPU/GPU inactiva | ~0 (timer de blink si está activo; oculta/minimizada pausada) | `top`, profilers de poder/GPU |
| Memoria | acotada por scrollback + cuotas de imagen; sin leaks al abrir/cerrar | RSS, heap profiler, soak tests |
| Arranque/recarga de config | rápido, sin tormentas de reload, config inválida conserva última buena | tests de recarga scripteados |

## Cómo se logra la velocidad

1. **Datos compactos en el kernel:** attrs/clusters/hyperlinks internados; celdas chicas; scrollback en anillos por páginas; sin `String`/`Vec` por celda; aritmética chequeada.
2. **Parser rápido:** DFA por tabla, fast path de ASCII imprimible, impresión por lotes, params enteros baratos, SIMD UTF-8/ASCII con tests diferenciales contra escalar; sin allocs ni locks por byte.
3. **Damage + scroll:** renderizar solo regiones dañadas; scrolls como blit+expose; render incremental debe igualar redibujado completo; batch con salida sincronizada (`?2026`).
4. **Cachés de shaping/glifos:** caché de runs cortos (estilo Kitty 0.49), caché de fallback de fuentes, atlas de glifos con evicción que fija el frame actual, sprites propios para cajas/bloques.
5. **Trabajo fuera del hilo de UI:** decode de imagen/media, carga/descubrimiento de fuentes, llamadas a plugins e IPC fuera del hilo de UI/parser; colas acotadas; render latest-frame; nunca bloquear por trabajo lento.
6. **Render por eventos:** dibujar por damage/vsync, sin loop idle de 60 Hz; blink de cursor con timer lento; pausar animaciones si la ventana está oculta/ocluida.
7. **Política de present:** FIFO por defecto; modo baja latencia/inmediato opcional con trade-off documentado de tearing/latencia; frame callbacks de Wayland; vsync correcto por plataforma.
8. **Arranque:** carga perezosa de fuentes/temas/plugins/media; evitar escaneo completo de fontconfig; sin red al arrancar; parseo/validación rápida de config.
9. **Build chico del núcleo:** crates core sin dependencias pesadas; adaptadores/features en repos/crates separados para que tests/fuzz/bench del núcleo corran en milisegundos.

## Reglas de medición

- Fijar hardware/gobernador, registrar SO/kernel/GPU/driver/compositor/refresh/DPI/fuentes/tema/config/commit/flags/herramientas.
- Separar benchmarks headless del kernel de los de ventana completa; reportar ambos.
- Reportar distribuciones (p50/p95/p99), warmups, repeticiones, márgenes de ruido; nunca comparar entre entornos distintos.
- Perfilar primero con las herramientas de abajo, cambiar una cosa, volver a medir.
- CI: trend gates de microbench con márgenes de ruido; artefactos e2e + memoria/arranque por release; sin pass/fail en runners compartidos ruidosos sin umbrales.
- Las notas de release publican números antes/después y método.

## Anti-patrones (rechazar en review)

Allocs por celda/byte; redibujado completo cada frame; un draw call/bind por celda; descubrimiento/shaping de fuente por celda; renderer sosteniendo locks del kernel; canales sin límite; decodificar imágenes en el hilo de UI; clipboard/IME bloqueantes; busy-wait/60 Hz idle; conservar imágenes decodificadas para siempre; asumir 60 Hz/vsync; "optimizaciones" sin medir; hacks por hardware sin fallback/tests.

## Evidencia a seguir y tooling concreto

- **Evidencia upstream (snapshot 2026, re-medir local):** kitty 0.49 reportó 15-35% de mejora efectiva de throughput real por prefetch de scrollback, escritura ASCII por lotes, parseo CSI/locking más baratos y UTF-8 SIMD; alpha blending de gráficos 2-3.5x más rápido con SIMD; caché HarfBuzz de runs cortos. Ghostty 1.4 reportó ~16x más rápido el parseo de payloads Kitty graphics con SIMD (64 MiB, x86_64 Linux), compresión de scrollback reduciendo memoria física típica 70-90% y pausa de animaciones al no estar visible. Tratar como hipótesis/objetivos de benchmark, no garantías.
- **Harness/herramientas:** `hyperfine` (arranque), patrones vtebench/termbench (throughput), `ncurses-demo`/`notcurses-demo` (TUI realista), `cat`/`yes` (streams crudos), `perf`/`samply`/Tracy/puffin/RenderDoc/RGP/Nsight/PIX (CPU/GPU), `heaptrack`/`massif`/`dhat` (memoria), `cargo-bloat`/`cargo llvm-lines` (binario/arranque), `top`/powertop/profilers GPU (idle/power), `presentation-time`/fotodiodo (latencia).
- Publicar tabla por release: hardware/kernel/GPU/driver/compositor/refresh/DPI/fuentes/tema/config/commit/flags de build, método, distribuciones antes/después; mantener el harness en el repo para reproducir resultados.
