# Performance — definition, budgets and gates

"Fast" is a measurable promise, not an adjective. We optimize the whole path: PTY read → parser → screen mutation → damage → render → present, plus startup, memory, images and media.

## Budgets (initial targets; tune per hardware class and release)

| Dimension | Target | Measurement |
|---|---|---|
| Startup to usable prompt | < 150 ms warm, < 300 ms cold | `hyperfine`, timestamps to OSC 133 A / first present |
| Key-to-photon latency | <= 1 frame; p95 within display refresh under load | photodiode/high-speed camera; instrumented key→present validated with presentation-time |
| Echo under load | no input starvation while `yes`/build runs | scripted typing + background load, p50/p95/p99 |
| Throughput | tens of MB/s ASCII, strong escape-heavy/UTF-8 | vtebench/termbench patterns, `cat`/`yes`, headless vs window |
| Frame time | p95 < 16.6 ms @60Hz (or < 8.3 ms @120Hz) full TUI; no drops on scroll | GPU/CPU profilers, present timing |
| Idle CPU/GPU | ~0 (blink timer only if enabled; occluded/minimized paused) | `top`, power/GPU profilers |
| Memory | bounded by scrollback + image quotas; no leaks over open/close cycles | RSS, heap profiler, soak tests |
| Startup/config reload | fast, no reload storms, invalid config keeps last good | scripted reload tests |

## How speed is achieved

1. **Compact kernel data:** interned attrs/clusters/hyperlinks; small cells; paged scrollback ring; no per-cell `String`/`Vec`; checked arithmetic.
2. **Fast parser:** table DFA, ASCII printable-run fast path, batched print, cheap integer params, SIMD UTF-8/ASCII with scalar differential tests; no per-byte allocations or locks.
3. **Damage + scrolling:** render only damaged regions; express scrolls as blit+expose; incremental render must equal full redraw; batch synchronized output (`?2026`).
4. **Shaping/glyph caches:** short-run shaping cache (Kitty 0.49-style), font fallback cache, glyph atlas with pin-current-frame eviction, built-in box/block sprites.
5. **Off-thread work:** image/media decode, font loading, font discovery, plugin calls and IPC off the UI/parser thread; bounded queues; latest-frame rendering; never block on slow work.
6. **Event-driven rendering:** render on damage/vsync, no idle 60 Hz loop; cursor blink on a low-frequency timer; pause animations when hidden/occluded.
7. **Present policy:** FIFO by default; optional low-latency/immediate mode with documented tear/latency trade-off; Wayland frame callbacks; platform-correct vsync.
8. **Startup:** lazy-load fonts/themes/plugins/media; avoid full font-cache scans; no network at startup; fast config parse/validate.
9. **Small core build:** core crates have zero heavy dependencies; adapters/features live in separate repos/crates so core tests/fuzz/bench run in milliseconds.

## Measurement rules

- Pin hardware/governor, record OS/kernel/GPU/driver/compositor/refresh/DPI/fonts/theme/config/commit/build flags/tool versions.
- Separate headless kernel benchmarks from full-window benchmarks; report both.
- Report distributions (p50/p95/p99), warmups, repetitions, noise margins; never compare across environments.
- Profile first with the tools below, change one thing, rerun.
- CI: microbench trend gates with noise margins; end-to-end benchmark + memory/startup artifacts per release; no pass/fail on noisy shared runners without thresholds.
- Release notes publish before/after numbers and method.

## Anti-patterns (reject in review)

Per-cell/per-byte allocations; full redraw every frame; one draw call/bind per cell; font discovery/shaping per cell; renderer holding kernel locks; unbounded channels; decoding images on UI thread; blocking clipboard/IME; busy-wait/60 Hz idle; keeping decoded images forever; assuming 60 Hz/vsync; unmeasured "optimizations"; hardware-specific hacks without fallback/tests.

## Evidence to track and concrete tooling

- **Upstream evidence (2026 snapshot, re-measure locally):** kitty 0.49 reported 15-35% real-world effective throughput gains from scrollback prefetch, batched ASCII writes, cheaper CSI parsing/locking and SIMD UTF-8; 2-3.5x faster SIMD graphics alpha blending; short-run HarfBuzz cache. Ghostty 1.4 reported ~16x faster Kitty graphics payload parsing with SIMD (64 MiB, x86_64 Linux), scrollback compression reducing typical physical memory 70-90%, and pausing animations when invisible. Treat these as hypotheses/benchmark targets, not guarantees.
- **Harness/tools:** `hyperfine` (startup), vtebench/termbench patterns (throughput), `ncurses-demo`/`notcurses-demo` (realistic TUI), `cat`/`yes` (raw streams), `perf`/`samply`/Tracy/puffin/RenderDoc/RGP/Nsight/PIX (CPU/GPU), `heaptrack`/`massif`/`dhat` (memory), `cargo-bloat`/`cargo llvm-lines` (binary/startup), `top`/powertop/GPU profilers (idle/power), `presentation-time`/photodiode (latency).
- Publish a per-release table: hardware/kernel/GPU/driver/compositor/refresh/DPI/fonts/theme/config/commit/build flags, test method, before/after distributions; keep the harness in-repo so results are reproducible.
