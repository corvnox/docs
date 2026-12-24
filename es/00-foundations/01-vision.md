# Visión — Corvnox Terminal

**Nombre de trabajo:** Corvnox Terminal. **Org:** [corvnox](https://github.com/corvnox).
**En una línea:** una plataforma de terminal modular en Rust con un kernel mínimo confiable, chrome de UI configurable, soporte de imagen/media y una capa de consola básica que comparte el mismo núcleo.

## Por qué existe

Las terminales actuales obligan a elegir: las rápidas no son extensibles; las extensibles son pesadas o inseguras; los gráficos modernos y el control de sesiones viven en una sola terminal; la UX de consola/instalador está abandonada; la personalización termina en colores y atajos. Corvnox trata la terminal como un **sistema por capas con contratos explícitos**, no como un monolito.

## Novedad (qué la diferencia)

1. **Kernel de terminal mínimo.** `corvnox-kernel` parsea, mantiene el estado de pantalla y codifica entrada. No depende de SO, I/O, GPU, runtime async ni plugins. "Kernel" significa núcleo confiable de la terminal, no kernel de sistema operativo.
2. **Los límites entre repos son la arquitectura.** Cada capa es un repositorio con dirección de dependencias publicada y manual de construcción (ver `20-repos/`). Los adaptadores se reemplazan; los hosts quedan delgados.
3. **Extensibilidad por capacidades.** Primero packs declarativos, luego scripting confiable, después plugins WebAssembly aislados y al final helpers nativos fuera de proceso. Sin autoridad ambiental ni ABI nativa de terceros.
4. **Plano de media enchufable.** Imágenes, animación y eventual video/audio usan una abstracción de superficie con fallbacks de transporte (Kitty, Sixel, iTerm2, celdas Unicode) y cuotas explícitas.
5. **Chrome configurable por archivo.** Barra de título nativa, personalizada u oculta; pestañas como barra de título; transparencia, blur, acrylic/Mica/vibrancia según SO cuando exista; fallbacks accesibles cuando no.
6. **La consola básica es un producto.** `corvnox-app-console` usa el mismo kernel sobre KMS/DRM con renderizador software, útil en instaladores, recuperación y consolas seriales.
7. **Seguridad y velocidad por defecto.** Los protocolos modernos son opt-in, los payloads tienen límites, clipboard/enlaces/gráficos tienen políticas; los presupuestos de rendimiento se controlan en CI.

## Pilares de producto

- **Rápida:** baja latencia tecla-a-píxel, alto throughput, memoria acotada, sin bucle de frames inactivo.
- **Modular:** cada capacidad tiene dueño de crate/repo y una frontera versionada.
- **Personalizable:** config, temas, keymaps, workflows, shaders, plugins y chrome de UI.
- **Compatible:** base xterm-256color, teclado/gráficos Kitty, Sixel, imágenes iTerm2, comportamiento tmux/SSH, terminfo.
- **Segura:** la salida no confiable es entrada hostil; mínimo privilegio para plugins, IPC y agentes.

## Alcance

Dentro: terminal de escritorio (Linux, macOS, Windows), consola básica, sesión/daemon y clientes remotos, runtime de extensiones, imágenes/media, API de control/puente MCP, temas/UI.
Fuera de alcance (v1): kernel de SO, DRM/servicios de streaming, reproductor de video completo, clon de funciones de tmux, marketplace de plugins con ABI nativa, control TCP remoto por defecto, reemplazo de bootloader/Plymouth.

## Criterios de éxito

- Terminal de escritorio usable a diario, con latencia de entrada menor a un frame y sin crecimiento de memoria con scrollback grande.
- Protocolos del núcleo correctos, verificados con transcripciones golden, fuzzers y apps TUI reales.
- Terceros pueden añadir un tema, workflow o plugin aislado sin recompilar la terminal.
- El mismo núcleo renderiza en una consola KMS y en un cliente web.
- La revisión de seguridad pasa con defaults documentados; cada protocolo nuevo tiene tests y cuotas.
